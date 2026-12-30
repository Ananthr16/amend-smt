"""GRPO training and evaluation of Qwen3.5-4B on AMEND-SMT tasks, on Tinker.

Runs on your own computer (it needs internet access to Tinker). Everything it writes goes to runs/<name>/.

Each step (the recipe of the Connect 4+ artifact, adapted to our tasks):
  1. take the next training tasks from the training list (a fixed, seeded order with a fixed mix of task types)
  2. for each task, sample 8 replies from the current model
  3. score every reply with the Z3 grader (reward 1 = verified correct, 0 = anything else; a reply cut off at
     the length cap scores 0)
  4. drop a task if all 8 replies got the same reward (no learning signal) and take the next task instead
     (at most 4 tasks tried for each task kept)
  5. advantage of a reply = its reward minus the average reward of its 8-reply group
  6. one policy-gradient update on the kept groups (Tinker loss "importance_sampling"), then continue
Every few steps the dev domain (airline baggage, never trained on) is measured; checkpoints are saved.

Usage (from this folder):
  .venv/bin/python train_grpo.py train --name pilot --steps 3          # tiny pilot, a few cents
  .venv/bin/python train_grpo.py train --name run1 --steps 100         # the real run
  .venv/bin/python train_grpo.py eval --name base-dev --file tasks_dev_airline_baggage.jsonl --k 8
  .venv/bin/python train_grpo.py eval --name final-dev --model-path tinker://... --file tasks_dev_airline_baggage.jsonl
  .venv/bin/python train_grpo.py train --name test --steps 2 --dry-run     # fake backend, no network, no cost
"""
import argparse, asyncio, gzip, json, math, os, random, sys, time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = "Qwen/Qwen3.5-4B"
TRAIN_DOMAINS = ["lab_safety", "library_lending", "club_membership"]
VARIANT_SUFFIX = {"main": "", "easy": "_easy", "plain": "_plain", "nochange": "_nochange"}
# Tinker prices per million tokens for Qwen3.5-4B (a snapshot; check the live pricing page). Used only for the
# running cost estimate in the log.
PRICE = {"prefill": 0.33, "sample": 1.005, "train": 0.737}


# ------------------------------------------------------------------ key
def load_key():
    if os.environ.get("TINKER_API_KEY"):
        return
    for d in (HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))):
        for name in ("tinker_key.env", ".env"):
            p = os.path.join(d, name)
            if os.path.exists(p):
                for line in open(p, encoding="utf-8"):
                    if line.strip().startswith("TINKER_API_KEY="):
                        v = line.strip().split("=", 1)[1].strip().strip('"').strip("'")
                        if v and v != "PASTE_KEY_HERE":
                            if not v.isascii():
                                sys.exit("The API key has non-English look-alike characters; copy it again.")
                            os.environ["TINKER_API_KEY"] = v
                            return
    sys.exit("No API key found (tinker_key.env).")


# ------------------------------------------------------------------ grading workers (one process per domain)
_W = {}


def _init_worker(path):
    import harness
    tasks = harness.load_tasks_file(path)
    _W["h"] = harness
    _W["prompts"] = {t["id"]: harness.build_prompt(t["id"], "A") for t in tasks}
    _W["meta"] = {t["id"]: {k: t.get(k) for k in ("domain", "kind", "variant", "tier", "split")} for t in tasks}


def _get_info():
    return _W["prompts"], _W["meta"]


def _grade(task_id, text):
    r = _W["h"].grade_output(task_id, "A", text, lenient=True)
    return {"outcome": r["outcome"], "score": r["score"]}


class Grader:
    """A few persistent processes per domain file; each loads its tasks once. Z3 runs there, not in the event loop."""

    def __init__(self, paths, workers=2):
        self.pools, self.prompts, self.meta, self.pool_of = [], {}, {}, {}
        for p in paths:
            pool = ProcessPoolExecutor(max_workers=workers, initializer=_init_worker, initargs=(p,))
            prompts, meta = pool.submit(_get_info).result()
            for tid in prompts:
                self.pool_of[tid] = pool
            self.prompts.update(prompts)
            self.meta.update(meta)
            self.pools.append(pool)

    async def grade(self, task_id, text):
        fut = self.pool_of[task_id].submit(_grade, task_id, text)
        return await asyncio.wrap_future(fut)

    def close(self):
        for p in self.pools:
            p.shutdown(wait=False, cancel_futures=True)


# ------------------------------------------------------------------ backends (real Tinker, or a fake for tests)
class RealBackend:
    def __init__(self, rank, model_path=None, base_model=None):
        import tinker
        from tml_renderers import chat, renderers
        from tml_renderers.tinker import token_spans_to_tinker_model_input
        self.tinker, self.chat, self.to_input = tinker, chat, token_spans_to_tinker_model_input
        self.base_model = base_model or MODEL
        if not self.base_model.startswith("Qwen/Qwen3.5-"):
            sys.exit("Only Qwen3.5 models are supported here (same chat format as the trained model).")
        self.renderer = renderers.Qwen35.disable_thinking()
        self.service = tinker.ServiceClient()
        self.rank, self.model_path = rank, model_path
        self.train = None
        self.sampler = None

    async def start(self, train, resume=None):
        if train:
            if resume:
                self.train = await self.service.create_training_client_from_state(resume)
            else:
                self.train = await self.service.create_lora_training_client(base_model=MODEL, rank=self.rank)
            self.sampler = await self.train.save_weights_and_get_sampling_client(name="start")
        elif self.model_path:
            self.sampler = await self.service.create_sampling_client(model_path=self.model_path)
        else:
            self.sampler = await self.service.create_sampling_client(base_model=self.base_model)

    def prompt(self, text):
        msgs = self.chat.OpenAIMessage.from_openai_chat_dicts([{"role": "user", "content": text}])
        spans, parser = self.renderer.render_for_completion(msgs)
        return self.to_input(spans), parser

    def params(self, max_tokens, temperature):
        return self.tinker.types.SamplingParams(max_tokens=max_tokens, temperature=temperature, stop=self.renderer.stop())

    async def sample(self, prompt, n, params):
        res = await self.sampler.sample(prompt=prompt, num_samples=n, sampling_params=params)
        return [(list(s.tokens), list(s.logprobs), str(s.stop_reason)) for s in res.sequences]

    def text(self, parser, tokens):
        try:
            parsed = parser.parse_tokens(tokens)
            return "".join(m.content.text for m in parsed.messages if isinstance(m.content, self.chat.Text)).strip()
        except Exception:
            return self.renderer.tokenizer.decode(tokens)

    def datum(self, prompt, tokens, logprobs, adv):
        import numpy as np
        t = self.tinker
        ob = prompt.length - 1
        full = prompt.append(t.EncodedTextChunk(tokens=tokens[:-1]))
        tgt = np.array([0] * ob + tokens, dtype=np.int64)
        lp = np.array([0.0] * ob + logprobs, dtype=np.float32)
        ad = np.array([0.0] * ob + [adv] * (full.length - ob), dtype=np.float32)
        return t.Datum(model_input=full, loss_fn_inputs={
            "target_tokens": t.TensorData.from_numpy(tgt), "logprobs": t.TensorData.from_numpy(lp),
            "advantages": t.TensorData.from_numpy(ad)})

    async def update(self, datums, lr):
        fb = self.train.forward_backward(datums, "importance_sampling")
        op = self.train.optim_step(adam_params=self.tinker.AdamParams(learning_rate=lr))
        fb_res, _ = await fb, await op
        return getattr(fb_res, "metrics", None)

    async def new_sampler(self, name):
        self.sampler = await self.train.save_weights_and_get_sampling_client(name=name)

    async def save(self, name):
        state = await self.train.save_state(name)
        samp = await self.train.save_weights_for_sampler(name)
        return {"state": state.path, "sampler": samp.path}


class FakeBackend:
    """No network: replies are the reference answer or the old rules at random, to test everything else."""

    def __init__(self, grader, rng):
        self.g, self.rng, self.n_updates = grader, rng, 0
        self.truth = {}

    async def start(self, train, resume=None):
        pass

    def prompt(self, text):
        import tinker
        return tinker.types.ModelInput.from_ints(list(range(100, 100 + len(text) // 4))), text

    def params(self, max_tokens, temperature):
        return (max_tokens, temperature)

    async def sample(self, prompt, n, params):
        text = prompt  # unused
        out = []
        for _ in range(n):
            toks = [self.rng.randrange(1000, 2000) for _ in range(self.rng.randrange(80, 200))]
            lps = [-self.rng.random() for _ in toks]
            out.append((toks, lps, "StopReason.LENGTH" if self.rng.random() < 0.03 else "stop"))
        return out

    def text(self, parser, tokens):
        return self.truth["current"] if self.rng.random() < 0.4 else self.truth["wrong"]

    def datum(self, prompt, tokens, logprobs, adv):
        return RealBackend.datum(self, prompt, tokens, logprobs, adv)

    async def update(self, datums, lr):
        self.n_updates += 1
        return {"fake": True, "n_datums": len(datums)}

    async def new_sampler(self, name):
        pass

    async def save(self, name):
        return {"state": f"fake://{name}", "sampler": f"fake://{name}"}


# FakeBackend needs tinker types for datum(); give it the same attributes RealBackend.datum uses
def _attach_fake_types(b):
    import tinker
    b.tinker = tinker


# ------------------------------------------------------------------ task lists
def load_train_records(run_dir):
    """Merge each training domain's four files into one (so one grader process can hold the whole domain)."""
    merged, records = [], []
    for dom in TRAIN_DOMAINS:
        recs = []
        for var, suf in VARIANT_SUFFIX.items():
            recs += [json.loads(l) for l in open(os.path.join(HERE, f"tasks_train_{dom}{suf}.jsonl"), encoding="utf-8") if l.strip()]
        path = os.path.join(run_dir, f"merged_train_{dom}.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        merged.append(path)
        records += recs
    return merged, records


class Streams:
    """One shuffled stream per task type, domains interleaved; each stream wraps around if it runs out."""

    def __init__(self, records, mix, seed, focus_kind=None):
        self.mix, self.pos, self.order, self.wraps = mix, {}, {}, {}
        rng = random.Random(seed)
        for var in mix:
            by_dom = {}
            for r in records:
                # "focus" is a pseudo task type: every training task of one kind, whatever its variant
                if (r["kind"] == focus_kind) if var == "focus" else (r["variant"] == var):
                    by_dom.setdefault(r["domain"], []).append(r["id"])
            for ids in by_dom.values():
                rng.shuffle(ids)
            order = []
            for i in range(max(len(v) for v in by_dom.values())):
                for d in sorted(by_dom):
                    if i < len(by_dom[d]):
                        order.append(by_dom[d][i])
            self.order[var], self.pos[var], self.wraps[var] = order, 0, 0

    def next(self, var):
        o = self.order[var]
        if self.pos[var] >= len(o):
            self.pos[var], self.wraps[var] = 0, self.wraps[var] + 1
        tid = o[self.pos[var]]
        self.pos[var] += 1
        return tid


# ------------------------------------------------------------------ rollouts
async def rollout(be, grader, task_id, group_size, params, prompt_cache):
    if task_id not in prompt_cache:
        prompt_cache[task_id] = be.prompt(grader.prompts[task_id])
    prompt, parser = prompt_cache[task_id]
    seqs = await be.sample(prompt, group_size, params)
    results = []
    for tokens, logprobs, stop in seqs:
        if isinstance(be, FakeBackend):
            be.truth["current"], be.truth["wrong"] = FAKE_TRUTH[task_id]
        text = be.text(parser, tokens)
        truncated = "length" in str(stop).lower()
        g = await grader.grade(task_id, text)
        reward = 0.0 if truncated else float(g["score"] == 1)
        results.append({"tokens": tokens, "logprobs": logprobs, "text": text, "truncated": truncated,
                        "reward": reward, "outcome": g["outcome"]})
    return prompt, results


FAKE_TRUTH = {}


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


# ------------------------------------------------------------------ evaluation
async def evaluate(be, grader, task_ids, k, temperature, max_tokens, cache):
    """Pass rate per task (k replies each) and the overall mean with a 95% interval across tasks."""
    params = be.params(max_tokens, temperature)
    out = await asyncio.gather(*[rollout(be, grader, t, k, params, cache) for t in task_ids])
    per = {t: mean(r["reward"] for r in res) for t, (_, res) in zip(task_ids, out)}
    m = mean(per.values())
    sd = math.sqrt(sum((v - m) ** 2 for v in per.values()) / max(1, len(per) - 1))
    return {"mean": m, "ci95": 1.96 * sd / math.sqrt(len(per)), "n_tasks": len(per), "k": k,
            "truncated": mean(float(r["truncated"]) for _, res in out for r in res), "per_task": per,
            "tokens": sum(len(r["tokens"]) for _, res in out for r in res),
            "prompt_tokens": sum(p.length for p, _ in out),
            "replies": {t: [{"reward": r["reward"], "truncated": r["truncated"], "outcome": r["outcome"],
                             "n_tokens": len(r["tokens"]), "text": r["text"]} for r in res] for t, (_, res) in zip(task_ids, out)}}


# ------------------------------------------------------------------ train
async def train(a):
    run_dir = os.path.join(HERE, "runs", a.name)
    os.makedirs(run_dir, exist_ok=True)
    json.dump(vars(a), open(os.path.join(run_dir, "config.json"), "w"), indent=1)
    merged, records = load_train_records(run_dir)
    paths = merged + [os.path.join(HERE, a.dev_file)]
    grader = Grader(paths, a.grader_workers)
    dev_ids = [t for t, m in grader.meta.items() if m["split"] == "dev"]
    rng = random.Random(a.seed)
    if a.dry_run:
        import harness, check
        be = FakeBackend(grader, rng)
        _attach_fake_types(be)
        # reference answers for the fake sampler: look them up from the files
        for p in paths:
            for l in open(p, encoding="utf-8"):
                r = json.loads(l)
                FAKE_TRUTH[r["id"]] = ("<rules>\n" + "\n".join(r["new"]) + "\n</rules>", "<rules>\n" + "\n".join(r["old"]) + "\n</rules>")
    else:
        load_key()
        be = RealBackend(a.rank)
    await be.start(True, resume=a.resume)

    mix = {k: int(v) for k, v in (x.split("=") for x in a.mix.split(","))}
    assert sum(mix.values()) == a.groups, f"mix {mix} must add up to --groups {a.groups}"
    assert ("focus" in mix) == bool(a.focus_kind), "use --focus-kind together with focus=N in --mix"
    streams = Streams(records, mix, a.seed + a.start_step, a.focus_kind)
    cache, dev_cache = {}, {}
    steps_f = open(os.path.join(run_dir, "steps.jsonl"), "a", encoding="utf-8")
    dev_f = open(os.path.join(run_dir, "dev.jsonl"), "a", encoding="utf-8")
    cost = 0.0

    async def dev_eval(step):
        t0 = time.time()
        r = await evaluate(be, grader, dev_ids, a.dev_k, a.eval_temperature, a.max_tokens, dev_cache)
        c = r["prompt_tokens"] * PRICE["prefill"] / 1e6 + r["tokens"] * PRICE["sample"] / 1e6
        row = {"step": step, "dev_mean": r["mean"], "dev_ci95": r["ci95"], "dev_k": a.dev_k, "dev_truncated": r["truncated"],
               "est_cost": c, "seconds": time.time() - t0}
        dev_f.write(json.dumps(row) + "\n"); dev_f.flush()
        print(f"   dev (airline baggage, {len(dev_ids)} tasks x {a.dev_k}): {r['mean']:.3f} +/- {r['ci95']:.3f}")
        return c

    cost += await dev_eval(0)
    params = be.params(a.max_tokens, a.temperature)
    for step in range(a.start_step + 1, a.steps + 1):
        t0 = time.time()
        kept, tried, rollouts = [], 0, []
        # each task type has its own number of slots; a dropped task is replaced from the same stream
        need = dict(mix)
        attempts = {v: 0 for v in mix}
        while any(need.values()):
            batch = []
            for v, n in need.items():
                for _ in range(n):
                    if attempts[v] >= a.max_tries * mix[v]:
                        need[v] = 0
                        break
                    batch.append((v, streams.next(v)))
                    attempts[v] += 1
            if not batch:
                break
            res = await asyncio.gather(*[rollout(be, grader, t, a.focus_group_size if v == "focus" else a.group_size, params, cache)
                                         for v, t in batch])
            for (v, t), (prompt, rs) in zip(batch, res):
                tried += 1
                rollouts.append((t, rs))
                rewards = [r["reward"] for r in rs]
                if max(rewards) == min(rewards):
                    continue                                    # no learning signal: drop, replace next round
                if need[v] > 0:
                    need[v] -= 1
                    kept.append((v, t, prompt, rs))
        datums, train_tokens = [], 0
        for v, t, prompt, rs in kept:
            m = mean(r["reward"] for r in rs)
            for r in rs:
                datums.append(be.datum(prompt, r["tokens"], r["logprobs"], r["reward"] - m))
                train_tokens += datums[-1].model_input.length
        metrics = None
        if datums:
            metrics = await be.update(datums, a.lr)
        await be.new_sampler(f"step-{step}")
        all_r = [r["reward"] for _, rs in rollouts for r in rs]
        kept_r = [r["reward"] for _, _, _, rs in kept for r in rs]
        pt = sum(be_len(cache, t) for t, rs in rollouts)
        st = sum(len(r["tokens"]) for _, rs in rollouts for r in rs)
        c = pt * PRICE["prefill"] / 1e6 + st * PRICE["sample"] / 1e6 + train_tokens * PRICE["train"] / 1e6
        cost += c
        by_var = {}
        for v, t, prompt, rs in kept:
            by_var.setdefault(v, []).append(mean(r["reward"] for r in rs))
        row = {"step": step, "groups_tried": tried, "groups_kept": len(kept), "reward_all_tried": mean(all_r),
               "reward_kept": mean(kept_r), "truncated": mean(float(r["truncated"]) for _, rs in rollouts for r in rs),
               "kept_by_type": {v: len(x) for v, x in by_var.items()}, "est_cost_step": c, "est_cost_total": cost,
               "stream_wraps": dict(streams.wraps), "seconds": time.time() - t0,
               "metrics": str(metrics)[:300] if metrics is not None else None}
        steps_f.write(json.dumps(row) + "\n"); steps_f.flush()
        with gzip.open(os.path.join(run_dir, f"rollouts_step{step:03d}.jsonl.gz"), "wt", encoding="utf-8") as f:
            for t, rs in rollouts:
                for r in rs:
                    f.write(json.dumps({"task": t, "reward": r["reward"], "truncated": r["truncated"],
                                        "outcome": r["outcome"], "text": r["text"]}, ensure_ascii=False) + "\n")
        print(f"step {step}: kept {len(kept)}/{tried} groups, reward(all tried) {mean(all_r):.3f}, "
              f"truncated {row['truncated']:.3f}, est cost so far ${cost:.2f}, {row['seconds']:.0f}s")
        if a.dev_every and step % a.dev_every == 0:
            cost += await dev_eval(step)
        if a.save_every and step % a.save_every == 0:
            ck = await be.save(f"step-{step}")
            json.dump({"step": step, **ck}, open(os.path.join(run_dir, f"checkpoint_step{step:03d}.json"), "w"))
            print("   saved checkpoint:", ck["sampler"])
        if cost > a.max_cost:
            print(f"Stopping: estimated cost ${cost:.2f} passed --max-cost {a.max_cost}")
            break
    ck = await be.save("final")
    json.dump({"step": step, **ck}, open(os.path.join(run_dir, "checkpoint_final.json"), "w"))
    if a.dev_every and step % a.dev_every:
        await dev_eval(step)
    print("final checkpoint:", ck["sampler"])
    grader.close()


def be_len(cache, t):
    return cache[t][0].length


# ------------------------------------------------------------------ eval command
async def eval_cmd(a):
    run_dir = os.path.join(HERE, "runs", a.name)
    os.makedirs(run_dir, exist_ok=True)
    grader = Grader([os.path.join(HERE, a.file)], a.grader_workers)
    ids = list(grader.prompts)
    if a.dry_run:
        be = FakeBackend(grader, random.Random(a.seed))
        _attach_fake_types(be)
        for l in open(os.path.join(HERE, a.file), encoding="utf-8"):
            r = json.loads(l)
            FAKE_TRUTH[r["id"]] = ("<rules>\n" + "\n".join(r["new"]) + "\n</rules>", "<rules>\n" + "\n".join(r["old"]) + "\n</rules>")
    else:
        load_key()
        be = RealBackend(a.rank, model_path=a.model_path, base_model=a.base_model)
    if a.limit:
        ids = ids[:a.limit]
    await be.start(False)
    r = await evaluate(be, grader, ids, a.k, a.temperature, a.max_tokens, {})
    pf = a.price_prefill if a.price_prefill is not None else PRICE["prefill"]
    sm = a.price_sample if a.price_sample is not None else PRICE["sample"]
    c = r["prompt_tokens"] * pf / 1e6 + r["tokens"] * sm / 1e6
    kinds = {}
    for t, v in r["per_task"].items():
        kinds.setdefault(grader.meta[t]["kind"], []).append(v)
    out = {"file": a.file, "model": a.model_path or a.base_model or MODEL, "k": a.k, "temperature": a.temperature,
           "mean": r["mean"], "ci95": r["ci95"], "n_tasks": r["n_tasks"], "truncated": r["truncated"],
           "est_cost": c, "by_kind": {k: mean(v) for k, v in sorted(kinds.items())}, "per_task": r["per_task"]}
    json.dump(out, open(os.path.join(run_dir, "eval.json"), "w"), indent=1)
    if a.save_replies:
        with gzip.open(os.path.join(run_dir, "replies.jsonl.gz"), "wt", encoding="utf-8") as f:
            for t, rs in r["replies"].items():
                for x in rs:
                    f.write(json.dumps({"task": t, "kind": grader.meta[t]["kind"], **x}, ensure_ascii=False) + "\n")
    print(f"{a.file}: {r['mean']:.3f} +/- {r['ci95']:.3f} over {r['n_tasks']} tasks x {a.k} replies "
          f"(truncated {r['truncated']:.3f}); est cost ${c:.2f}; saved runs/{a.name}/eval.json")
    grader.close()


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("train")
    t.add_argument("--name", required=True)
    t.add_argument("--steps", type=int, default=100)
    t.add_argument("--groups", type=int, default=16, help="kept groups per step")
    t.add_argument("--group-size", type=int, default=8)
    t.add_argument("--max-tries", type=int, default=4, help="tasks tried per kept group, at most")
    t.add_argument("--mix", default="main=5,easy=7,plain=3,nochange=1", help="kept groups per step by task type")
    t.add_argument("--focus-kind", default=None, help="task kind for the extra 'focus' type in --mix, e.g. replace_exception")
    t.add_argument("--focus-group-size", type=int, default=24, help="replies per group for the focus type (bigger, so a rare success shows up)")
    t.add_argument("--lr", type=float, default=1e-5)
    t.add_argument("--rank", type=int, default=32)
    t.add_argument("--temperature", type=float, default=1.0)
    t.add_argument("--max-tokens", type=int, default=1024)
    t.add_argument("--dev-file", default="tasks_dev_airline_baggage.jsonl")
    t.add_argument("--dev-every", type=int, default=10)
    t.add_argument("--dev-k", type=int, default=4)
    t.add_argument("--eval-temperature", type=float, default=0.7)
    t.add_argument("--save-every", type=int, default=10)
    t.add_argument("--max-cost", type=float, default=40.0, help="stop when the estimated cost passes this (dollars)")
    t.add_argument("--resume", default=None, help="tinker:// path of a saved state to continue from")
    t.add_argument("--start-step", type=int, default=0, help="step number the saved state was taken at (used with --resume)")
    t.add_argument("--seed", type=int, default=20261226)
    t.add_argument("--grader-workers", type=int, default=2, help="Z3 grading processes per domain")
    t.add_argument("--dry-run", action="store_true")
    e = sub.add_parser("eval")
    e.add_argument("--name", required=True)
    e.add_argument("--file", required=True)
    e.add_argument("--k", type=int, default=8)
    e.add_argument("--temperature", type=float, default=0.7)
    e.add_argument("--max-tokens", type=int, default=1024)
    e.add_argument("--model-path", default=None, help="tinker:// sampler path; default is the base model")
    e.add_argument("--rank", type=int, default=32)
    e.add_argument("--seed", type=int, default=1)
    e.add_argument("--grader-workers", type=int, default=4)
    e.add_argument("--save-replies", action="store_true", help="also write every reply to replies.jsonl.gz (for failure analysis)")
    e.add_argument("--base-model", default=None, help="another Qwen3.5 model to evaluate untrained, e.g. Qwen/Qwen3.5-27B")
    e.add_argument("--limit", type=int, default=0, help="only the first N tasks (a cheap trial run)")
    e.add_argument("--price-prefill", type=float, default=None, help="dollars per million prompt tokens, for the cost estimate")
    e.add_argument("--price-sample", type=float, default=None, help="dollars per million sampled tokens, for the cost estimate")
    e.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    asyncio.run(train(a) if a.cmd == "train" else eval_cmd(a))


if __name__ == "__main__":
    main()
