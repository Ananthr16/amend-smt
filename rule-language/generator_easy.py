"""Easier variants of the kinds the 4B model rarely or never got right.

Run:  python generator_easy.py        writes tasks_generated_lab_safety_easy.jsonl and its _report.md

The logic of each kind, the wrong answers and every gate are generator.py's, unchanged. What is easier:
  - 3 or 4 rules in all, and at most 3 facts per rule (4 where the kind itself needs two hazards
    and an exemption)
  - a scope with at most 2 conditions
  - one short sentence that says what now applies when, instead of naming an exemption to work out
  - exactly 1 other rule overlaps the changed rules (see overlapping()); none for
    two_coordinated_changes, so its two changes stand on their own
No task repeats an edit of the 300 tasks in tasks_generated_lab_safety.jsonl, or of a hand-written one.
"""
import json, os, random, sys
from dataclasses import replace
import check
import generator as g
from generator import Draft, Rule, Sampler, cap, conj, disj, neg, tree, when

HERE = os.path.dirname(os.path.abspath(__file__))
ORIGINAL = os.path.join(HERE, "tasks_generated_lab_safety.jsonl")
SEED = 20261225
PER_KIND = 9
KINDS = ("overlap_relaxation", "hazard_overrides_exemption", "remove_exception", "two_coordinated_changes",
         "cross_cutting_extension",                                              # 0% in the 4B run
         "priority_swap", "shared_exemption", "exception_to_exception", "replace_exception", "delete_rule",
         "linked_rule_exception")                                                # 3% to 25%


class EasySampler(Sampler):
    def plain(self, ok=lambda t: True, n_exc=0, size=1, subj=None, topic=None):
        """A rule with no conditions besides its hazards and (if n_exc) one exemption."""
        return self.rule(topic or self.topic(ok), subj=subj, size=size, n_ctx=0, n_exc=n_exc)

    def filler(self):
        t = self.topic(lambda t: t.need_subject or self.rng.random() < 0.8)
        if self.d.topics[t].subjects and self.rng.random() < 0.8:
            extra = self.rng.choice(("none", "ctx", "exc"))
            return self.rule(t, size=1, n_ctx=int(extra == "ctx"), n_exc=int(extra == "exc"))
        return self.rule(t, subj=(), n_ctx=0, n_exc=0) if not self.d.topics[t].need_subject else None

    def overlap_relaxation(self):
        r = self.plain(lambda t: len(t.subjects) > 1, size=2)
        e = r and self.new_exemption(r)
        if not e:
            return None
        freed, kept = self.rng.sample(r.subj, 2)
        F_, K_, E_ = tree((freed, "==", True)), tree((kept, "==", True)), tree(e[0])
        new = when(r, disj([K_, conj([F_, neg(E_)])]))
        case, ref, word = self.en.case(e), self.en.ref(r), self.d.hazards[kept][0]
        s = self.en.pick(f"{cap(ref)} no longer applies when {case}, unless the chemical is {word}.",
                         f"When {case}, {ref} now applies only if the chemical is {word}.")
        return Draft("overlap_relaxation", [r], {0: new}, [], conj([E_, neg(K_)]), s, {"freed": freed, "kept": kept},
                     [("both hazards exempted", {0: replace(r, exc=(e,))}, []),
                      ("chemicals with both hazards exempted too",
                       {0: when(r, conj([r.subject(), neg(conj([F_, E_]))]))}, [])], [])

    def hazard_overrides_exemption(self):
        r = self.plain(lambda t: len(t.subjects) > 1, n_exc=1, size=2)
        if r is None:
            return None
        e = r.exc[0][0]
        strict, lax = self.rng.sample(r.subj, 2)
        S_, L_, E_ = tree((strict, "==", True)), tree((lax, "==", True)), tree(e)
        new = when(r, disj([S_, conj([L_, neg(E_)])]))
        s = self.en.pick(f"{cap(self.en.ref(r))} now also applies to {self.d.hazards[strict][1]} when {self.en.clause(e)}.",
                         f"For {self.d.hazards[strict][1]}, {self.en.ref(r)} now applies even when {self.en.clause(e)}.")
        return Draft("hazard_overrides_exemption", [r], {0: new}, [], conj([S_, E_]), s, {"overrides": strict},
                     [("the exemption removed altogether", {0: replace(r, exc=())}, [])],
                     [("only chemicals with both hazards lose the exemption",
                       {0: when(r, conj([r.subject(), disj([conj([S_, L_]), neg(E_)])]))}, [])])

    def remove_exception(self):
        r = self.plain(lambda t: t.exc and t.subjects, n_exc=1)
        if r is None:
            return None
        e = r.exc[0][0]
        s = self.en.pick(f"{cap(self.en.ref(r))} now also applies when {self.en.clause(e)}.",
                         f"{cap(self.en.ref(r))} now applies even when {self.en.clause(e)}.")
        return Draft("remove_exception", [r], {0: replace(r, exc=())}, [], conj([r.base(), tree(e)]), s, {},
                     [("the rule applied to all work", {0: when(r, None)}, [])], [])

    def two_coordinated_changes(self):
        r = self.plain(lambda t: len(t.ladder) > 2)
        x = r and self.extra_atoms(r)
        if not x:
            return None
        t, a, f, X = self.d.topics[r.topic], r.then[2], r.then[0], tree(x[0])
        case, unit = self.en.case(x), t.unit
        Ref = cap(self.en.ref(r)) if unit == "mL" else f"The maximum in {self.en.ref(r)}"
        downs, ups = [n for n in t.ladder if n < a], [n for n in t.ladder if n > a]
        num = lambda n: replace(r, then=(f, "<=", n))
        if self.rng.random() < 0.6:
            if not ups or not downs:
                return None
            b, c = self.rng.choice(ups), self.rng.choice(downs)
            general, special = num(b), replace(num(c), ctx=x)
            s = f"{Ref} is now {b} {unit} instead of {a} {unit}, but only {c} {unit} when {case}."
            return Draft("two_coordinated_changes", [r], {0: general}, [special], conj([r.base(), ("cmp", f, ">", c)]), s,
                         {"from": a, "to": b, "special": c},
                         [("the special-case number applied to everyone", {0: num(c)}, []),
                          ("the general rule dropped", {0: None}, [special])],
                         [("only the general number changed", {0: general}, []),
                          ("only the special case added", {}, [special])])
        if not downs:
            return None
        b = self.rng.choice(downs)
        general = when(num(b), conj([r.base(), neg(X)]))
        s = f"{Ref} is now {b} {unit} instead of {a} {unit}, but stays at {a} {unit} when {case}."
        return Draft("two_coordinated_changes", [r], {0: general}, [replace(r, ctx=x)],
                     conj([r.base(), ("cmp", f, ">", b)]), s, {"from": a, "to": b, "special": a},
                     [("the lower number applied to everyone", {0: num(b)}, [])],
                     [("the special case left with no limit", {0: general}, [])])

    def cross_cutting_extension(self):
        hz = list(self.d.hazards)
        x, y = self.rng.sample(hz, 2)
        topics = [k for k, t in self.d.topics.items() if x in t.subjects and y in t.subjects]
        core = [self.plain(topic=k, subj=(x,), n_exc=self.rng.choice((0, 0, 1))) for k in self.rng.sample(topics, 2)]
        if None in core:
            return None
        grow = {i: replace(r, subj=tuple(h for h in hz if h in (x, y))) for i, r in enumerate(core)}
        X, Y = self.d.hazards[x][1], self.d.hazards[y][1]
        s = self.en.pick(f"Every rule for {X} now also applies to {Y}.", f"{cap(Y)} must now follow every rule for {X}.")
        return Draft("cross_cutting_extension", core, grow, [], tree((y, "==", True)), s, {"from": x, "to": y},
                     [("the rules applied to every chemical", {i: replace(r, subj=()) for i, r in enumerate(core)}, [])],
                     [(f"only rule {i + 1} of 2 extended", {i: grow[i]}, []) for i in (0, 1)])

    def priority_swap(self):
        k = self.rng.choice(sorted(self.d.swap))
        name, thens = self.d.swap[k]
        a, b = self.rng.sample(list(self.d.hazards), 2)
        if thens is None:
            t = self.d.topics[k]
            thens = [(t.then[0], "<=", v) for v in self.rng.sample(t.ladder, 2)]
        else:
            thens = self.rng.sample(thens, 2)
        topic = "goggles" if k == "eye" else k
        P, Q = Rule(topic, thens[0], (a,)), Rule(topic, thens[1], (b,))
        less = lambda r, h: when(r, conj([r.base(), ("not", tree((h, "==", True)))]))
        X, Y = self.d.hazards[a], self.d.hazards[b]
        s = f"When a chemical is both {X[0]} and {Y[0]}, the {name} for {Y[1]} now applies instead of the one for {X[1]}."
        return Draft("priority_swap", [P, less(Q, a)], {0: less(P, b), 1: Q}, [],
                     conj([tree((a, "==", True)), tree((b, "==", True))]), s,
                     {"old_winner": a, "new_winner": b, "name": name, "topic": topic},
                     [("the losing rule dropped altogether", {0: None, 1: Q}, [])],
                     [("the new winner extended but the old winner not cut back", {1: Q}, []),
                      ("the old winner cut back but the new winner not extended", {0: less(P, b)}, [])])

    def shared_exemption(self):
        k = self.topic(lambda t: len(t.subjects) > 1)
        h = self.rng.sample(self.d.topics[k].subjects, 2)
        core = [self.plain(topic=k, subj=(x,)) for x in h]
        e = self.new_exemption(core[0])
        if e is None:
            return None
        n = [replace(r, exc=(e,)) for r in core]
        case, refs = self.en.case(e), [self.en.ref(r) for r in core]
        s = self.en.pick(f"{cap(refs[0])} and {refs[1]} no longer apply when {case}.",
                         f"When {case}, {refs[0]} and {refs[1]} no longer apply.")
        return Draft("shared_exemption", core, {0: n[0], 1: n[1]}, [], tree(e[0]), s, {},
                     [("both rules dropped altogether", {0: None, 1: None}, [])],
                     [("only the first rule exempted", {0: n[0]}, []), ("only the second rule exempted", {1: n[1]}, [])])

    def exception_to_exception(self):
        r = self.plain(lambda t: not t.need_subject and t.subjects, n_exc=1, subj=())
        x = r and self.extra_atoms(r)
        if not x:
            return None
        e, X = r.exc[0][0], tree(x[0])
        keep = neg(tree(e))
        sit = self.en.both([self.en.clause(e), self.en.clause(x[0])])
        s = f"{cap(self.en.ref(r))} now also applies when {sit}."
        return Draft("exception_to_exception", [r], {0: when(r, disj([keep, X]))}, [], conj([tree(e), X]), s, {},
                     [("the exemption removed altogether", {0: replace(r, exc=())}, [])],
                     [("the exemption kept only for the excluded case", {0: when(r, disj([keep, neg(X)]))}, [])])

    def replace_exception(self):
        r = self.plain(lambda t: not t.need_subject and t.subjects, n_exc=1, subj=())
        e2 = r and self.new_exemption(r)
        if not e2:
            return None
        e = r.exc[0]
        s = f"{cap(self.en.ref(r))} now exempts {self.en.noun(e2)} instead of {self.en.noun(e)}."
        return Draft("replace_exception", [r], {0: replace(r, exc=(e2,))}, [], disj([tree(e[0]), tree(e2[0])]), s, {},
                     [("the rule dropped altogether", {0: None}, [])],
                     [("the new exemption added but the old one kept", {0: replace(r, exc=(e, e2))}, []),
                      ("the old exemption removed but the new one not added", {0: replace(r, exc=())}, [])])

    def delete_rule(self):
        r = self.plain(lambda t: t.subjects)
        if r is None:
            return None
        s = self.en.pick(f"{cap(self.en.ref(r))} is deleted.", f"{cap(self.en.ref(r))} is removed from this policy.")
        return Draft("delete_rule", [r], {0: None}, [], conj([r.base(), neg(tree(r.then))]), s, {}, [], [], fresh_only=True)

    def linked_rule_exception(self):
        t1, t2, atom = self.rng.choice(self.d.linked)
        r1 = self.plain(topic=t1)
        other = g.neg_atom(atom)
        kw = dict(exc=((other,),)) if other in self.d.topics[t2].exc else dict(ctx=(atom,), exc=())
        r2 = self.rule(t2, subj=r1.subj, n_ctx=0, **kw)
        e = r2 and self.new_exemption(r1, ban=(r2.then[0],))
        if not e:
            return None
        new = replace(r1, exc=(e,))
        s = f"{cap(self.en.ref(r1))} no longer applies when {self.en.case(e)}, but {self.en.ref(r2)} still applies."
        return Draft("linked_rule_exception", [r1, r2], {0: new}, [], conj([r1.base(), tree(e[0])]), s, {"linked_rule": 1},
                     [("the rule dropped altogether", {0: None}, []),
                      ("the linked rule exempted too", {0: new, 1: replace(r2, exc=r2.exc + (e,))}, [])], [])


def overlapping(dom, old, new):
    """Unchanged rules that overlap the changed ones: they name one of the same hazards, or
    mention (as a condition or a requirement) the fact a changed rule sets."""
    o, n = {check.canon_rule(r): r for r in old}, {check.canon_rule(r): r for r in new}
    changed = [r for k, r in o.items() if k not in n] + [r for k, r in n.items() if k not in o]
    touched = set().union(*[g.facts_in(r[2]) | {f for f in g.facts_in(r[1]) if f in dom.hazards} for r in changed])
    return [r for k, r in o.items() if k in n and (g.facts_in(r[1]) | g.facts_in(r[2])) & touched]


def candidate(job):
    domain, purpose, seed, kind, i = job
    dom = g.load_domain(domain, purpose)
    rng = random.Random(f"{seed}/{domain}/easy/{kind}/{i}")
    sampler = EasySampler(dom, rng)
    draft = getattr(sampler, kind)()
    task = draft and g.finish(sampler, draft, sizes=(3, 4))
    if not task:
        return None
    n = len(overlapping(dom, g.parse(task["old"]), g.parse(task["new"])))
    if n != (0 if kind == "two_coordinated_changes" else 1):
        return None
    check.SLOWEST["ms"] = 0.0
    fails, task["examples_ok"], graded = g.run_gates(dom, task, rng)
    return task, fails, graded, check.SLOWEST["ms"]


def seen_edits():
    seen = g.handwritten_signatures()
    for l in open(ORIGINAL, encoding="utf-8"):
        t = json.loads(l)
        seen[g.task_signature(t)] = "one of the original 300 tasks"
    return seen


def generate(per_kind=PER_KIND, seed=SEED, workers=None, log=lambda s: None):
    kept, stats = g.collect(candidate, {k: per_kind for k in KINDS}, seen_edits(), g.task_signature, g.GATES,
                            ("lab_safety", "train", seed), workers, log)
    random.Random(f"{seed}/easy/order").shuffle(kept)
    stats["examples"] = g.spread_examples(kept)
    return [{"id": f"EZ{i:03d}", "domain": "lab_safety", "split": "train", "seed": seed, "type": g.KIND_TYPE[t["kind"]],
             "kind": t["kind"], "tier": "easy", "family": g.FAMILY[g.KIND_TYPE[t["kind"]]], "example": t["example"],
             "amendment": t["amendment"], "scope": t["scope"], "old": t["old"], "new": t["new"], "spec": t["spec"]}
            for i, t in enumerate(kept, 1)], stats


def main():
    out_dir = sys.argv[sys.argv.index("--out-dir") + 1] if "--out-dir" in sys.argv else HERE
    tasks, stats = generate(log=lambda s: print(s, flush=True))
    stem = os.path.join(out_dir, "tasks_generated_lab_safety_easy")
    with open(stem + ".jsonl", "w") as f:
        f.writelines(json.dumps(t) + "\n" for t in tasks)
    with open(stem + "_report.md", "w") as f:
        f.write(g.report_text(tasks, stats, "lab_safety", SEED, title="Easy variants: lab_safety",
                              kinds=[(g.KIND_TYPE[k], k) for k in KINDS]))
    print(f"wrote {len(tasks)} tasks to {stem}.jsonl")


if __name__ == "__main__":
    main()
