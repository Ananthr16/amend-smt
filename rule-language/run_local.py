"""Run every prompt through a local model served by Ollama, save raw outputs, grade them.

Run (on your own machine, with Ollama running):
  python run_local.py qwen3.5:4b
  python run_local.py qwen3.5:4b --k 8 --temperature 0.7 --max-tokens 4096 --think off
Options:
  --k N              samples per prompt (default 8)
  --temperature T    sampling temperature (default 0.7)
  --max-tokens N     cap on generated tokens per sample (default 4096; thinking models need room)
  --think on|off     ask a thinking model to think or not; leave out to use the model's default
  --tasks T1,H2      only these tasks (default all 11)
  --tasks-file FILE  run the tasks in a generator.py .jsonl file instead of the 11 hand-written ones
  --per-kind N       with --tasks-file: only the first N tasks of each kind of change
  --notations A,B    default both
  --host URL         default http://localhost:11434
  --out FILE         default results/<model>_k<K>_t<T>_think-<on|off|default>_p<prompt fingerprint>.json
                     (with --tasks-file, the task file's name is part of it too)
  --timeout SEC      per request (default 600)
Every sample is saved as soon as it arrives, so an interrupted run can be resumed
by running the same command again: samples already in the file are skipped.
Each sample records a fingerprint (hash) of the exact prompt it was given. Samples made
with different prompts are never reused, and their file is never changed: the run
starts fresh in a new file and says so.
At the end it prints the report and saves it as <out>_report.md.
Standard library only.
"""
import argparse, json, os, re, sys, time, urllib.error, urllib.request
import harness

HERE = os.path.dirname(os.path.abspath(__file__))


def ask_ollama(host, model, prompt, temperature, max_tokens, think, seed, timeout):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False,
            "options": {"temperature": temperature, "num_predict": max_tokens, "seed": seed}}
    if think is not None:
        body["think"] = think
    req = urllib.request.Request(host.rstrip("/") + "/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode())
    msg = data.get("message", {})
    return msg.get("content", ""), msg.get("thinking", ""), data.get("eval_count"), data.get("done_reason")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run the AMEND-SMT baseline on a local Ollama model.")
    ap.add_argument("model")
    ap.add_argument("--k", type=int, default=8)
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--think", choices=["on", "off"])
    ap.add_argument("--tasks", help="default: all")
    ap.add_argument("--tasks-file")
    ap.add_argument("--per-kind", type=int)
    ap.add_argument("--notations", default="A,B")
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--out")
    ap.add_argument("--timeout", type=float, default=600)
    a = ap.parse_args(argv)

    if a.tasks_file:
        harness.load_tasks_file(a.tasks_file)
    tasks = [t.strip() for t in a.tasks.split(",") if t.strip()] if a.tasks else list(harness.TASK_IDS)
    if a.per_kind:
        by_kind = {}
        for t in tasks:
            by_kind.setdefault(harness.TASKS_A[t]["kind"], []).append(t)
        chosen = {t for ts in by_kind.values() for t in ts[:a.per_kind]}
        tasks = [t for t in tasks if t in chosen]
    notations = [n.strip() for n in a.notations.split(",") if n.strip()]
    bad = [t for t in tasks if t not in harness.TASK_IDS] + [n for n in notations if n not in harness.NOTATIONS]
    if bad:
        sys.exit(f"unknown task or notation: {bad}")
    think = None if a.think is None else a.think == "on"
    safe = re.sub(r"[^\w.-]+", "_", a.model)
    # The thinking setting and a fingerprint of the current prompts are part of the default
    # name, so a run never "resumes" a file made with other settings or other prompts.
    pset = harness.prompt_set_hash()
    stem = f"{safe}_k{a.k}_t{a.temperature}_think-{a.think or 'default'}"
    if a.tasks_file:
        stem += "_" + os.path.splitext(os.path.basename(a.tasks_file))[0]
    out = a.out or os.path.join(HERE, "results", f"{stem}_p{pset}.json")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    legacy = os.path.join(HERE, "results", stem + ".json")
    if not a.out and os.path.exists(legacy):
        print(f"Note: {os.path.basename(legacy)} was made with the v1 prompts. It is kept as it is "
              f"and not reused; this run writes to {os.path.basename(out)}.")

    current = {(t, n): harness.prompt_hash(t, n) for t in harness.TASK_IDS for n in harness.NOTATIONS}
    fresh = {"model": a.model, "prompt_version": harness.PROMPT_VERSION, "prompt_set_hash": pset,
             "prompt_hashes": {f"{t}_{n}": h for (t, n), h in current.items()},
             "settings": {"k": a.k, "temperature": a.temperature, "max_tokens": a.max_tokens,
                          "think": a.think, "host": a.host}, "samples": []}
    if os.path.exists(out):
        data = json.load(open(out))
        if data.get("model") != a.model:
            sys.exit(f"{out} holds results for {data.get('model')}, not {a.model}; pass --out")
        same = [s for s in data["samples"] if s.get("prompt_hash") == current.get((s["task"], s["notation"]))]
        if len(same) < len(data["samples"]):
            # Some samples were made with other prompts: never reuse them, never touch this file.
            base, ext = os.path.splitext(out)
            new_out, i = f"{base}_p{pset}{ext}", 2
            while os.path.exists(new_out):
                new_out, i = f"{base}_p{pset}-{i}{ext}", i + 1
            print(f"Prompts changed since {os.path.basename(out)} was made "
                  f"({len(data['samples']) - len(same)} of its samples used other prompts). "
                  f"That file is left as it is. Starting fresh in {os.path.basename(new_out)}"
                  + (f", keeping the {len(same)} samples whose prompts still match." if same else "."))
            out = new_out
            data = dict(fresh, samples=same)
    else:
        data = fresh
    done = {(s["task"], s["notation"], s["sample"]) for s in data["samples"] if "output" in s}
    data["samples"] = [s for s in data["samples"] if "output" in s]      # retry earlier failures

    jobs = [(t, n, i) for t in tasks for n in notations for i in range(a.k) if (t, n, i) not in done]
    print(f"{len(jobs)} samples to run ({len(done)} already in {out})")
    for j, (t, n, i) in enumerate(jobs, 1):
        rec = {"task": t, "notation": n, "sample": i, "seed": 1000 * i + 1,
               "prompt_version": harness.PROMPT_VERSION, "prompt_hash": current[(t, n)],
               "example": harness.example_task_for(t)}
        t0 = time.time()
        try:
            content, thinking, tokens, done_reason = ask_ollama(
                a.host, a.model, harness.build_prompt(t, n), a.temperature, a.max_tokens, think, rec["seed"], a.timeout)
            rec.update(output=content, thinking=thinking, tokens=tokens, done_reason=done_reason)
            g = harness.grade_output(t, n, content)["outcome"]
            if done_reason == "length":
                g += " (CUT OFF at --max-tokens" + (", still thinking)" if thinking and not content.strip() else ")")
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            rec["error"] = f"{type(e).__name__}: {e}"
            g = "request failed"
        rec["seconds"] = round(time.time() - t0, 1)
        data["samples"].append(rec)
        with open(out + ".tmp", "w") as f:
            json.dump(data, f, indent=1)
        os.replace(out + ".tmp", out)
        print(f"[{j}/{len(jobs)}] {t} {n} sample {i}: {g} ({rec['seconds']}s)")
        if "error" in rec and j == 1:
            sys.exit(f"First request failed ({rec['error']}). Is Ollama running at {a.host} "
                     f"and is '{a.model}' pulled (ollama pull {a.model})?")

    failed = sum("error" in s for s in data["samples"])
    cut = sum(s.get("done_reason") == "length" for s in data["samples"])
    records = [{"model": a.model, "task": s["task"], "notation": s["notation"], "output": s["output"],
                "example": s.get("example")}
               for s in data["samples"] if "output" in s and s["task"] in tasks and s["notation"] in notations]
    text = harness.report(records)
    print("\n" + text)
    if failed:
        print(f"\n{failed} requests failed and are not in the report; run the same command again to retry them.")
    if cut:
        print(f"\n{cut} replies were cut off at --max-tokens {a.max_tokens} and count as parse errors. "
              f"Raise --max-tokens (or use --think off) and rerun with a new --out.")
    rep = os.path.splitext(out)[0] + "_report.md"
    with open(rep, "w") as f:
        f.write(text)
    print(f"\nraw outputs: {out}\nreport: {rep}")


if __name__ == "__main__":
    main()
