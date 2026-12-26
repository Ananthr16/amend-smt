"""How many different tasks can the generator make for a domain before it repeats itself?

Run:  python measure_capacity.py --out DIR draws                gate-free draws: how many different edits exist
      python measure_capacity.py --out DIR build                build about 1,000 tasks through every gate
      python measure_capacity.py --out DIR exhaust              push the small kinds through the gates until they dry up
      python measure_capacity.py --out DIR report               write capacity_report.md from the results in DIR
      add --domain D and --seed S to do one piece at a time

Two tasks count as the same edit when only numbers, rule IDs, rule order or untouched rules differ
(generator.task_signature: the duplicate gate). Two sentences count as the same text when only their
numbers differ. The tasks built here are counted and thrown away; no task file is written.
"""
import argparse, collections, json, multiprocessing, os, re, time

import generator as g
import generator_heldout as held
import generator_newdomains as new
import generator_nochange as nc

HERE = os.path.dirname(os.path.abspath(__file__))
DOMAINS = ("lab_safety",) + new.DOMAINS
SEEDS = (31001, 31002, 31003)
KINDS = tuple(g.KIND_TYPE)
FORMS = held.NOCHANGE_FORMS
LAB_FORMS = dict(zip(FORMS, nc.FORMS))                        # lab safety calls the last two one_hazard and weaker_eye
DRAWS, PER_KIND, MAX_DRAWS, TRIES = 20000, 67, 6000, 12      # 67 x 15 kinds = 1,005 tasks
PER_FORM = 25                                                # plus 100 no-change tasks, about 10% of the mix
SMALL = ("priority_swap", "weaker")                          # the smallest kind and the smallest no-change form
GATED = g.run_gates, nc.run_gates, held.partial_answers


def make(job, gates):
    """One candidate, exactly as the domain's own generator draws it. The gates come last, so leaving them out
    doesn't change the task."""
    domain, seed, kind, i = job
    g.run_gates, nc.run_gates, held.partial_answers = GATED if gates else (lambda *a: ({}, [], {}), lambda *a: ({}, [], {}), lambda t: [])
    slot = (kind, 3 + i % 4) if kind in FORMS else kind
    if domain == "lab_safety":
        if kind in FORMS:
            return nc.candidate((domain, "train", seed, (LAB_FORMS[kind], slot[1]), i))
        return g.candidate((domain, "train", seed, kind, i))
    return new.make((domain, seed, "nochange" if kind in FORMS else "main", slot, i))


def plain_text(task):
    return re.sub(r"\d+", "#", task["amendment"])


def drawn(job):
    got = make(job, gates=False)
    if not got:
        return None
    return repr((nc.signature if job[2] in FORMS else g.task_signature)(got[0])), plain_text(got[0])


def passes(job):
    return not make(job, gates=True)[1]


def draws(pool, domain, seed):
    """{kind: how the number of different edits and texts grows with the number of draws}"""
    out = {}
    for kind in KINDS + FORMS:
        edits, texts, n, half, recent = set(), set(), 0, None, collections.deque(maxlen=200)
        for got in pool.imap(drawn, ((domain, seed, kind, i) for i in range(DRAWS)), chunksize=200):
            if got:
                n += 1
                recent.append(got[0] in edits)
                edits.add(got[0])
                texts.add(got[1])
                if half is None and len(recent) == 200 and sum(recent) > 100:
                    half = len(edits)                        # different edits found when over half of the last 200 draws were repeats
        out[kind] = {"draws": n, "edits": len(edits), "texts": len(texts), "half": half}
    return out


def build(pool, domain, seed, wanted):
    """Tasks through every gate, until each kind has enough. A repeat is spotted before the gates are run, which saves
    time and keeps the same tasks. After TRIES failures an edit is given up."""
    out = {}
    for kind, want in wanted.items():
        kept, failed, i, c = {}, collections.Counter(), 0, collections.Counter()
        while len(kept) < want and i < MAX_DRAWS:
            jobs = [(domain, seed, kind, i + j) for j in range(min(400, max(24, 2 * (want - len(kept)))))]
            i += len(jobs)
            todo = [(j, *got) for j, got in zip(jobs, pool.map(drawn, jobs, chunksize=4)) if got]
            while todo and len(kept) < want:
                now, later = {}, []
                for x in todo:
                    if x[1] in kept:
                        c["repeat"] += 1
                    elif failed[x[1]] >= TRIES:
                        c["given up"] += 1
                    elif x[1] in now:
                        later.append(x)
                    else:
                        now[x[1]] = x
                for x, ok in zip(now.values(), pool.map(passes, [x[0] for x in now.values()], chunksize=1)):
                    if ok and len(kept) < want:
                        kept[x[1]] = x[2]
                    elif not ok:
                        c["failed a gate"] += 1
                        failed[x[1]] += 1
                todo = later
        out[kind] = {"kept": len(kept), "repeats": c["repeat"], "failed": c["failed a gate"], "given_up": c["given up"],
                     "draws": i, "impossible": sum(n >= TRIES for s, n in failed.items() if s not in kept), "texts": len(set(kept.values()))}
    return out


def report(folder):
    def load(what, d):
        return [json.load(open(os.path.join(folder, f"{what}_{d}_{s}.json"), encoding="utf-8")) for s in SEEDS]

    def span(ns):
        return f"{min(ns):,}" if min(ns) == max(ns) else f"{min(ns):,} to {max(ns):,}"

    draw, made, dry = ({d: load(w, d) for d in DOMAINS} for w in ("draws", "build", "exhaust"))
    head = ["| Kind | " + " | ".join(DOMAINS) + " |", "|---|" + "---|" * len(DOMAINS)]
    table = lambda kinds, cell: head + [f"| {k} | " + " | ".join(cell(d, k) for d in DOMAINS) + " |" for k in kinds] + [""]
    out = ["# How many different tasks can each domain give?", "",
           f"Measured by measure_capacity.py with seeds {', '.join(map(str, SEEDS))}. Each cell gives the range over the three seeds. The tasks were counted and "
           "thrown away. No model was involved.", "",
           "Two tasks are the **same edit** when only numbers, rule IDs, rule order or untouched rules differ. That is the duplicate gate. "
           "Two amendments are the **same text** when only their numbers differ. The gate does not look at the text, so it is counted separately.", "",
           "The gates are each domain's own. For lab_safety, wrong_partial tries two random facts; for the other three it tries every unrelated true/false fact.", "",
           f"## 1. Building a balanced set of {PER_KIND * len(KINDS):,} tasks through every gate", "",
           f"{PER_KIND} tasks of each of the {len(KINDS)} kinds, plus {PER_FORM} of each no-change form. A kind stops early after {MAX_DRAWS:,} draws.", "",
           "| Domain | Tasks built (15 kinds) | Repeats rejected | Failed another gate | Same text as another task | No-change tasks built |", "|---|---|---|---|---|---|"]
    for d in DOMAINS:
        tot = lambda r, key, kinds=KINDS: sum(r[k][key] for k in kinds)
        rate = [100 * tot(r, "repeats") / (tot(r, "repeats") + tot(r, "failed") + tot(r, "kept")) for r in made[d]]
        out.append(f"| {d} | {span([tot(r, 'kept') for r in made[d]])} | {span([tot(r, 'repeats') for r in made[d]])} ({span([round(x) for x in rate])}% of candidates) | "
                   f"{span([tot(r, 'failed') for r in made[d]])} | {span([tot(r, 'kept') - tot(r, 'texts') for r in made[d]])} | {span([tot(r, 'kept', FORMS) for r in made[d]])} |")
    out += ["", "Tasks built per kind:", ""] + table(KINDS + FORMS, lambda d, k: span([r[k]["kept"] for r in made[d]]))

    def repeats(d, k):
        rate = [round(100 * r[k]["repeats"] / max(1, r[k]["repeats"] + r[k]["failed"] + r[k]["kept"])) for r in made[d]]
        return span(rate) + "%"
    out += ["Share of candidates rejected as repeats while building them:", ""] + table(KINDS + FORMS, repeats)
    out += ["Tasks whose amendment has the same text as another task's, numbers aside:", ""] \
        + table(KINDS + FORMS, lambda d, k: span([r[k]["kept"] - r[k]["texts"] for r in made[d]]))
    out += ["## 2. Where repeats take over", "",
            f"{DRAWS:,} draws per kind and seed, without the other gates. Each cell is the number of different edits found by the time more than half of the last 200 draws "
            "were repeats. \"Not reached\" means that repeats never took over.", ""] \
        + table(KINDS + FORMS, lambda d, k: "not reached" if None in [r[k]["half"] for r in draw[d]] else span([r[k]["half"] for r in draw[d]]))
    out += [f"## 3. Different edits seen in {DRAWS:,} draws", "", "An upper bound on the tasks a kind can give, before the other gates. Where all three seeds give one number, that is all there is.", ""] \
        + table(KINDS + FORMS, lambda d, k: span([r[k]["edits"] for r in draw[d]]))
    out += [f"## 4. Different amendment texts seen in {DRAWS:,} draws, numbers aside", ""] + table(KINDS + FORMS, lambda d, k: span([r[k]["texts"] for r in draw[d]]))
    out += ["## 5. The smallest kinds, pushed until they run dry", "",
            f"Tasks that pass every gate in {MAX_DRAWS:,} draws. An edit is given up after {TRIES} failures.", ""] + table(SMALL, lambda d, k: span([r[k]["kept"] for r in dry[d]]))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Measure how many different tasks each domain can give.")
    ap.add_argument("what", choices=("draws", "build", "exhaust", "report"))
    ap.add_argument("--out", required=True, help="folder for the raw results")
    ap.add_argument("--domain", choices=DOMAINS)
    ap.add_argument("--seed", type=int, choices=SEEDS)
    a = ap.parse_args()
    if a.what == "report":
        with open(os.path.join(HERE, "capacity_report.md"), "w", encoding="utf-8") as f:
            f.write(report(a.out))
        return
    with multiprocessing.Pool() as pool:
        for domain in [a.domain] if a.domain else DOMAINS:
            for seed in [a.seed] if a.seed else SEEDS:
                start = time.time()
                got = draws(pool, domain, seed) if a.what == "draws" else build(pool, domain, seed, {k: 10 ** 6 for k in SMALL}
                      if a.what == "exhaust" else {**dict.fromkeys(KINDS, PER_KIND), **dict.fromkeys(FORMS, PER_FORM)})
                with open(os.path.join(a.out, f"{a.what}_{domain}_{seed}.json"), "w", encoding="utf-8") as f:
                    json.dump(got, f, indent=1)
                print(f"{a.what} {domain} {seed}: {time.time() - start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
