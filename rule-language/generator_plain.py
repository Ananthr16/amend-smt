"""add_rule tasks worded as a plain requirement, with no "New rule:" or "From now on" in front.

Run:  python generator_plain.py       writes tasks_generated_lab_safety_plain.jsonl and its _report.md

Why: every add_rule task in the 300 opens with an announcement and no no-change task does, so a model
could learn "no announcement means change nothing". These tasks break that link. 6 of the 15 use the
exact two sentence shapes of the no-change tasks (must_when, when_must; one hazard, no "unless"), so
only the rules can tell the two apart; the other 9 use four other shapes.

The logic, the wrong answers and every gate are generator.py's add_rule, unchanged.
"""
import collections, json, os, random, sys
import check
import generator as g
import generator_easy as easy
from generator import Draft, Sampler, cap, conj, text, when

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261227
# One slot per task: (sentence shape, topic, number of rules, number of exemptions)
SLOTS = (("subject", "goggles", 3, 0), ("subject", "test", 4, 0), ("subject", "limit", 5, 1),
         ("required", "approval", 6, 0), ("required", "hood", 3, 1),
         ("person", "not_alone", 4, 1), ("person", "training", 5, 0),
         ("leading", "daytime", 6, 0), ("leading", "limit", 3, 1),
         ("must_when", "hood", 4, 0), ("must_when", "daytime", 5, 0), ("must_when", "approval", 6, 0),
         ("when_must", "goggles", 3, 0), ("when_must", "not_alone", 4, 0), ("when_must", "unopened", 5, 0))
SHAPES = tuple(dict.fromkeys(s[0] for s in SLOTS))

# {C}/{c}: the chemicals with their conditions ("toxic chemicals handled after hours").
# {who}: the same after a verb ("handling toxic chemicals after hours"). {n}: the number.
SUBJECT = {
    "goggles": "{C} need splash goggles",
    "test": "{C} must have had their last peroxide test at most {n} months ago",
    "limit": "{C} are limited to {n} mL",
    "daytime": "{C} must not be handled after hours",
}
REQUIRED = {
    "approval": "Advance approval from the supervisor is required for {c}",
    "hood": "A fume hood is required for {c}",
}
PERSON = {
    "not_alone": "Nobody may handle {who} while working alone",
    "training": "Anyone handling {who} must have had their last safety training at most {n} months ago",
}


def sentence(en, r, shape):
    dom, n = en.d, r.then[2]
    situation = en.situation(r)
    if shape == "must_when":
        s = f"{cap(en.must(r))} when {situation}"
    elif shape == "when_must":
        s = f"When {situation}, {en.must(r)}"
    elif shape == "leading":
        s = f"When {en.both([en.clause(a) for a in r.ctx])}, " + SUBJECT[r.topic].format(C=en.chems(r.subj), n=n)
    elif shape == "person":
        s = PERSON[r.topic].format(who=en.chems(r.subj, r.ctx).replace(" handled", ""), n=n)
    else:
        c = en.chems(r.subj, r.ctx)
        s = (SUBJECT if shape == "subject" else REQUIRED)[r.topic].format(C=cap(c), c=c, n=n)
    if r.exc:
        s += ", unless " + en.case(r.exc[0])
    return s + "."


def build(sampler, shape, topic, exemptions):
    rng = sampler.rng
    one = topic == "test" or shape in ("must_when", "when_must")
    r = sampler.rule(topic, size=1 if one else rng.choice((1, 1, 2)),
                     n_ctx=rng.choice((1, 1, 2)) if shape == "leading" else rng.choice((0, 1, 1)), n_exc=exemptions)
    if r is None or not r.subj:
        return None
    c = r.cond()
    wide = [("the new rule applied to all work", {}, [when(r, None)])]
    if c[0] == "and":                                   # leave out each condition in turn
        wide += [(f"the new rule without its condition '{text(p)}'", {}, [when(r, conj(c[1][:i] + c[1][i + 1:]))])
                 for i, p in enumerate(c[1])]
    return Draft("add_rule", [], {}, [r], c, sentence(sampler.en, r, shape), {"shape": shape}, wide, [])


def candidate(job):
    domain, purpose, seed, (shape, topic, size, exemptions), i = job
    dom = g.load_domain(domain, purpose)
    rng = random.Random(f"{seed}/{domain}/plain/{shape}/{topic}/{size}/{i}")
    sampler = Sampler(dom, rng)
    draft = build(sampler, shape, topic, exemptions)
    task = draft and g.finish(sampler, draft, sizes=(size, size))
    if not task:
        return None
    check.SLOWEST["ms"] = 0.0
    fails, task["examples_ok"], graded = g.run_gates(dom, task, rng)
    return task, fails, graded, check.SLOWEST["ms"]


def seen_edits():
    seen = easy.seen_edits()
    with open(os.path.join(HERE, "tasks_generated_lab_safety_easy.jsonl"), encoding="utf-8") as f:
        for l in f:
            seen[g.task_signature(json.loads(l))] = "an easy task"
    return seen


def generate(seed=SEED, workers=None, log=lambda s: None):
    kept, stats = g.collect(candidate, {slot: 1 for slot in SLOTS}, seen_edits(), g.task_signature, g.GATES,
                            ("lab_safety", "train", seed), workers, log)
    for name in ("first", "any"):                       # report by sentence shape, not by slot
        by = {s: collections.Counter() for s in SHAPES}
        for slot, c in stats[name].items():
            by[slot[0]].update(c)
        stats[name] = by
    tried = collections.Counter()
    for slot, n in stats["tried"].items():
        tried[slot[0]] += n
    stats["tried"] = tried
    random.Random(f"{seed}/plain/order").shuffle(kept)
    stats["examples"] = g.spread_examples(kept)
    return [{"id": f"PL{i:03d}", "domain": "lab_safety", "split": "train", "seed": seed, "type": "add_rule",
             "kind": "add_rule", "tier": "basic", "family": g.FAMILY["add_rule"], "example": t["example"],
             "amendment": t["amendment"], "scope": t["scope"], "old": t["old"], "new": t["new"], "spec": t["spec"]}
            for i, t in enumerate(kept, 1)], stats


def main():
    out_dir = sys.argv[sys.argv.index("--out-dir") + 1] if "--out-dir" in sys.argv else HERE
    tasks, stats = generate(log=lambda s: print(s, flush=True))
    stem = os.path.join(out_dir, "tasks_generated_lab_safety_plain")
    with open(stem + ".jsonl", "w") as f:
        f.writelines(json.dumps(t) + "\n" for t in tasks)
    with open(stem + "_report.md", "w") as f:
        f.write(g.report_text([{**t, "kind": t["spec"]["shape"]} for t in tasks], stats, "lab_safety", SEED,
                              title="Plainly worded add_rule tasks: lab_safety", kinds=[("add_rule", s) for s in SHAPES]))
    print(f"wrote {len(tasks)} tasks to {stem}.jsonl")


if __name__ == "__main__":
    main()
