"""Tasks where the right answer is to leave the rules alone (like the hand-written T8).

Run:  python generator_nochange.py    writes tasks_generated_lab_safety_nochange.jsonl and its _report.md

The amendment is a plain "X must be done when Y" that the current rules already require. Forms:
  restated    one rule, said again in full
  narrower    one rule, said for a smaller case ("... when the chemical is toxic and the work is done after hours")
  one_hazard  a rule for two hazards, said for one of them
  weaker_eye  "eye protection must be worn" where a rule already asks for splash goggles (T8's form)
Left out on purpose, because they have a second reading: a different number ("at most 24 months"
where the rule says 12 could mean "change it to 24"), permissions, and anything with "now" or "only".

generator.py's scope and partial-scope gates can't apply (nothing changes), so these tasks have
their own gate list, GATES below. Everything is checked with the unchanged grader.
"""
import collections, json, os, random, re, sys
import z3
import check, harness
import generator as g
from generator import Sampler, cap, conj, disj, neg_atom, parse, rule_line, text, tree

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261226
FORMS = {"restated": (3, 3, 2, 2), "narrower": (2, 2, 2, 2), "one_hazard": (2, 2, 2, 2), "weaker_eye": (1, 1, 1, 1)}
SIZES = (3, 4, 5, 6)                                    # how many of each form have 3, 4, 5 and 6 rules
GATES = ("reference", "implied", "statement", "no_dead_end", "wrong_added_rule", "wrong_deleted_rule",
         "wrong_number", "wrong_condition", "wrong_replaced_rule", "right_rewrites", "right_formats",
         "worked_example", "duplicate")
EYE = ("eye_protection", "!=", "none")


def build(dom, rng, form, size):
    """One candidate: a source rule, a statement it already covers, and unrelated rules around it."""
    sampler = Sampler(dom, rng)
    en = sampler.en
    if form == "restated":
        src = sampler.rule(sampler.topic(lambda t: t.subjects), size=1, n_ctx=rng.choice((0, 1)), n_exc=rng.choice((0, 1)))
    elif form == "narrower":
        src = sampler.rule(sampler.topic(lambda t: t.subjects), size=1, n_ctx=0, n_exc=0)
    elif form == "one_hazard":
        src = sampler.rule(sampler.topic(lambda t: len(t.subjects) > 1), size=2, n_ctx=rng.choice((0, 0, 1)), n_exc=0)
    else:
        src = sampler.rule("goggles", size=1, n_ctx=rng.choice((0, 0, 1)), n_exc=0)
    if src is None or not src.subj:
        return None
    subj, facts, must = src.subj, list(src.ctx) + [neg_atom(e[0]) for e in src.exc], en.must(src)
    then = src.then
    if form == "narrower":
        extra = [a for a in dom.topics[src.topic].ctx if a[0] not in {f for f, _, _ in src.ctx}]
        facts.append(rng.choice(extra))
    elif form == "one_hazard":
        subj = (rng.choice(src.subj),)
    elif form == "weaker_eye":
        then, must = EYE, dom.topics["any_eye"].must
    when = en.both([en.subject_clause(subj)] + [en.clause(a) for a in facts])
    cond = conj([disj([tree((h, "==", True)) for h in subj])] + [tree(a) for a in facts])
    fillers, tries = [], 0
    while len(fillers) < size - 1:
        tries += 1
        if tries > 60:
            return None
        r = sampler.filler()
        if r is None or g.subjects_clash(dom, r, [src] + fillers) or (r.cond() is None and r.then[2] is False):
            continue
        if form == "weaker_eye" and r.topic == "any_eye":
            continue                                    # exactly one rule should cover the statement
        fillers.append(r)
    rules = [src] + fillers
    rng.shuffle(rules)
    old = g.lines(rules)
    source = f"R{next(i for i, r in enumerate(rules) if r is src) + 1}"
    statement = g.line("N1", cond, tree(then))
    return {"kind": "no_change", "old": old, "new": list(old), "scope": text(cond), "statement": statement,
            "amendment": en.pick(f"{cap(must)} when {when}.", f"When {when}, {must}."),
            "spec": {"form": form, "covered_by": source, "statement": statement.split(": ", 1)[1]}}


def shorter(cond):
    """Every way to take one part out of a condition: (what was taken out, what is left)."""
    if cond is None:
        return []
    if cond[0] not in ("and", "or"):
        return [(text(cond), None)]
    out = []
    for i, part in enumerate(cond[1]):
        rest = cond[1][:i] + cond[1][i + 1:]
        out.append((text(part), rest[0] if len(rest) == 1 else (cond[0], rest)))
        if part[0] in ("and", "or"):
            out += [(what, (cond[0], cond[1][:i] + [left] + cond[1][i + 1:])) for what, left in shorter(part)]
    return out


def wrong_answers(dom, task, rng):
    """{gate: [(label, answer)]}: answers that change the rules and must fail."""
    old, ls = parse(task["old"]), task["old"]
    nid, cond, then = parse([task["statement"]])[0]
    out = collections.defaultdict(list)
    bools = [f for f, s in check.FACTS.items() if s["type"] == "bool"]
    same_then = lambda t: [g.facts_in(r[1]) & set(dom.hazards) for r in old if g.facts_in(r[2]) == {t}]

    # added rules: the statement for a hazard no such rule covers, with a tighter number, and unrelated rules
    covered = same_then(next(iter(g.facts_in(then))))
    for h in [h for h in dom.hazards if not any(not c or h in c for c in covered)]:
        named = next(f for f in g.facts_in(cond) if f in dom.hazards)
        out["wrong_added_rule"].append((f"a rule added for {h} too", ls + [task["statement"].replace(named, h)]))
    if g.nudge(then, -1, 0)[1]:
        out["wrong_added_rule"].append(("the statement added with a number 1 lower", ls + [g.line(nid, cond, g.nudge(then, 0, -1)[0])]))
    free = [(k, h) for k, t in dom.topics.items() for h in t.subjects
            if not any(not c or h in c for c in same_then(t.then[0]))]
    for k, h in rng.sample(free, min(2, len(free))):
        t = dom.topics[k]
        need = t.then if t.then[2] is not None else (t.then[0], "<=", rng.choice(t.ladder))
        out["wrong_added_rule"].append(("an unrelated rule added", ls + [g.line("N2", tree((h, "==", True)), tree(need))]))

    for i, r in enumerate(old):
        out["wrong_deleted_rule"].append((f"{r[0]} deleted", ls[:i] + ls[i + 1:]))
        for what, left in shorter(r[1]):
            out["wrong_condition"].append((f"'{what}' taken out of {r[0]}", ls[:i] + [g.line(r[0], left, r[2])] + ls[i + 1:]))
        for f in bools:                                 # every unused fact, on every rule
            if f not in g.facts_in(r[1]) | g.facts_in(r[2]):
                out["wrong_condition"].append((f"'{f}' added to {r[0]}",
                                               ls[:i] + [g.line(r[0], conj([r[1], tree((f, "==", True))]), r[2])] + ls[i + 1:]))
    out["wrong_number"] = g.off_by_one([], old)
    if task["spec"]["form"] != "restated":
        i = int(task["spec"]["covered_by"][1:]) - 1
        out["wrong_replaced_rule"].append((f"{old[i][0]} replaced by the statement", ls[:i] + [task["statement"]] + ls[i + 1:]))
    return out


def run_gates(dom, task, rng):
    """Every gate except `duplicate`. Returns ({gate: reason}, allowed worked examples, answers graded)."""
    old, new = parse(task["old"]), parse(task["new"])
    scope = check.A.parse_condition(task["scope"], check.FACTS)
    statement = parse([task["statement"]])
    fails, graded = {}, collections.Counter()

    def grade(ls, lenient=False):
        out = check.grade_answer(old, new, scope, "\n".join(ls), "A", lenient=lenient)["outcome"]
        graded[out] += 1
        return out

    if task["new"] != task["old"]:
        fails["reference"] = "the reference answer is not the old rules exactly"
    elif (out := grade(task["new"])) != "pass":
        fails["reference"] = out
    po, ps, sc = check.S.policy(old), check.S.policy(statement), check.S.cond(scope)
    if not check.always(z3.Implies(po, ps)):
        fails["implied"] = "the old rules do not already require this"
    possible = lambda f: check.holds_everywhere(z3.Not(f))[0] == "counterexample"
    if not possible(z3.Not(ps)):
        fails["statement"] = "the statement is true whatever the rules say"
    elif not possible(z3.And(sc, po)):
        fails["statement"] = "the case it describes can't happen under the rules"
    elif not possible(z3.Not(sc)):
        fails["statement"] = "the case it describes is everything"
    dead = g.hazard_mixes_ok(dom, [], old)
    if dead:
        fails["no_dead_end"] = f"no way to comply when {dead[0]}"

    wrong = wrong_answers(dom, task, rng)
    for gate in GATES:
        if not gate.startswith("wrong_") or (gate == "wrong_replaced_rule" and task["spec"]["form"] == "restated"):
            continue
        if not wrong[gate]:
            fails[gate] = "nothing to test"             # for example, no number anywhere in the rules
        for label, ls in wrong[gate]:
            got = grade(ls) if ls else "fail"
            if got != "fail":
                fails.setdefault(gate, f"{label}: {got}")
    right = g.rewrites(old, new, rng) + [("the statement added as a rule of its own", task["old"] + [task["statement"]])]
    for label, ls in right:
        got = grade(ls)
        if got != "pass":
            fails.setdefault("right_rewrites", f"{label}: {got}")
    for name in g.FORMATS:
        ls = g.format_variant(name, task["new"])
        got = grade(ls, lenient=True), grade(ls, lenient=False)
        if got != ("pass", "parse_error"):
            fails.setdefault("right_formats", f"{name}: lenient {got[0]}, strict {got[1]}")
    examples = g.allowed_examples(old, new, "other")
    if not examples:
        fails["worked_example"] = "every worked example overlaps with the task"
    return fails, examples, graded


def signature(task):
    """No rule changes, so two of these tasks are the same if statement and covering rule match, ignoring numbers."""
    src = task["old"][int(task["spec"]["covered_by"][1:]) - 1]
    return tuple(re.sub(r"\d+", "N", check.canon_rule(parse([l])[0])) for l in ("rule N1: " + task["spec"]["statement"], src))


T8 = {"old": harness.TASKS_A["T8"]["old"],
      "spec": {"covered_by": "R3", "statement": "if is_corrosive then eye_protection != none"}}


def candidate(job):
    domain, purpose, seed, (form, size), i = job
    dom = g.load_domain(domain, purpose)
    rng = random.Random(f"{seed}/{domain}/no_change/{form}/{size}/{i}")
    task = build(dom, rng, form, size)
    if not task:
        return None
    check.SLOWEST["ms"] = 0.0
    fails, task["examples_ok"], graded = run_gates(dom, task, rng)
    return task, fails, graded, check.SLOWEST["ms"]


def generate(seed=SEED, workers=None, log=lambda s: None):
    wanted = {(form, size): n for form, counts in FORMS.items() for size, n in zip(SIZES, counts)}
    kept, stats = g.collect(candidate, wanted, {signature(T8): "T8"}, signature, GATES, ("lab_safety", "train", seed), workers, log)
    for name in ("first", "any"):                       # report by form, not by form and size
        by = {f: collections.Counter() for f in FORMS}
        for (form, _), c in stats[name].items():
            by[form].update(c)
        stats[name] = by
    tried = collections.Counter()
    for (form, _), n in stats["tried"].items():
        tried[form] += n
    stats["tried"] = tried
    random.Random(f"{seed}/no_change/order").shuffle(kept)
    stats["examples"] = g.spread_examples(kept)
    return [{"id": f"NC{i:03d}", "domain": "lab_safety", "split": "train", "seed": seed, "type": "no_change",
             "kind": "no_change", "tier": "basic", "expect_change": "no", "family": "other", "example": t["example"],
             "amendment": t["amendment"], "scope": t["scope"], "old": t["old"], "new": t["new"], "spec": t["spec"]}
            for i, t in enumerate(kept, 1)], stats


def main():
    out_dir = sys.argv[sys.argv.index("--out-dir") + 1] if "--out-dir" in sys.argv else HERE
    tasks, stats = generate(log=lambda s: print(s, flush=True))
    stem = os.path.join(out_dir, "tasks_generated_lab_safety_nochange")
    with open(stem + ".jsonl", "w") as f:
        f.writelines(json.dumps(t) + "\n" for t in tasks)
    with open(stem + "_report.md", "w") as f:
        f.write(g.report_text([{**t, "kind": t["spec"]["form"]} for t in tasks], stats, "lab_safety", SEED,
                              title="No-change tasks: lab_safety", kinds=[("no_change", k) for k in FORMS], gates=GATES))
    print(f"wrote {len(tasks)} tasks to {stem}.jsonl")


if __name__ == "__main__":
    main()
