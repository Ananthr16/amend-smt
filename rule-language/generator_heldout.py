"""Tasks for the held-out domains. FOR EVALUATION ONLY: never train on, filter by or tune to these files.

Run:  python generator_heldout.py                              both domains, all four files each
      python generator_heldout.py --domain building_access --part main
Writes, for domain D:
  tasks_heldout_D.jsonl             150 tasks, 10 of each of the 15 kinds
  tasks_heldout_D_easy.jsonl         30 easy ones (generator_easy.py's rules)
  tasks_heldout_D_nochange.jsonl     20 where the rules already say it (generator_nochange.py's rules)
  tasks_heldout_D_plain.jsonl        15 added rules with no announcement (generator_plain.py's rules)
and a _report.md next to each.

The logic of every task (the rules, the reference answer, the scope, the wrong answers) comes from the
same code as lab safety, and so do all the gates. One gate, wrong_partial, is stricter here: see
partial_answers(). Only the facts and the English are new: each draft gets its sentence from the
domain's own patterns (see sentence()). No model is involved anywhere.
"""
import argparse, collections, json, os, random, re

import check, harness
import generator as g
import generator_easy as easy
import generator_nochange as nc
from generator import Draft, Sampler, cap, conj, disj, neg_atom, text, tree, when
from heldout_wording import HeldoutEnglish

HERE = os.path.dirname(os.path.abspath(__file__))
DOMAINS = ("building_access", "expense_policy")
SEEDS = {"building_access": {"main": 20270101, "easy": 20270102, "nochange": 20270103, "plain": 20270104},
         "expense_policy": {"main": 20270201, "easy": 20270202, "nochange": 20270203, "plain": 20270204}}
PARTS = ("main", "easy", "nochange", "plain")
PER_KIND = 10
EASY = {k: 3 if i < 8 else 2 for i, k in enumerate(easy.KINDS)}                     # 30 in all
NOCHANGE_FORMS = ("restated", "narrower", "one_of", "weaker")                       # 6, 5, 5 and 4 tasks
NOCHANGE = [(form, 3 + i % 4) for i, form in enumerate(f for f, n in zip(NOCHANGE_FORMS, (6, 5, 5, 4)) for _ in range(n))]


# ================================================================ the English
def atom(c):
    """Shared tree node -> atom (the reverse of generator.tree)."""
    return (c[1][1], "==", False) if c[0] == "not" else c[1:]


def without(scope, parts):
    """The atoms of an 'and' scope that aren't in parts."""
    return tuple(atom(c) for c in scope[1] if c not in parts)


def parts_of(c):
    return [] if c is None else c[1] if c[0] == "and" else [c]


def sentence(sampler, draft, easy_task=False):
    """The amendment for a draft, in the domain's words. Same facts as the draft's own (lab-safety
    style) sentence, which is thrown away. Returns text, or finish()'s dict when "may now" is an option."""
    dom, en, kind, spec = sampler.d, sampler.en, draft.kind, draft.spec
    group = lambda h: dom.hazards[h]
    r = draft.core[0] if draft.core else draft.added[0]
    v = {"ref": en.ref(r)}

    def write(name):
        source = dom.easy_patterns if easy_task and name in dom.easy_patterns else dom.patterns
        options = source[name]
        if easy_task:                                                   # easy tasks are one sentence
            options = [o for o in options if ". " not in o] or options
        caps = {cap(k): cap(x) for k, x in v.items() if x and not k[0].isupper()}
        return en.pick(*options).format(**{**v, **caps})

    if kind == "change_number":
        a, b = spec["from"], spec["to"]
        return en.pick(*dom.topics[r.topic].changed).format(ref=v["ref"], Ref=cap(v["ref"]), a=a, b=b)
    if kind == "add_rule":
        v.update(must=en.must(r), sit=en.situation(r) if r.subj or r.ctx else "", unless="")
        if r.exc and (not v["sit"] or sampler.rng.random() < 0.5):
            v["sit"] = en.both([x for x in (v["sit"], en.clause(neg_atom(r.exc[0][0]))) if x])
        elif r.exc:
            v["unless"] = ", unless " + en.case(r.exc[0])
    elif kind == "add_exception":
        v["sit"] = en.case(draft.edit[0].exc[-1])
    elif kind in ("remove_exception", "hazard_overrides_exemption", "exception_to_exception"):
        e = r.exc[0][0]
        v.update(noun=en.noun((e,)), case=en.clause(e))
        if kind == "exception_to_exception":
            v["sit"] = en.case(without(draft.scope, parts_of(r.base()) + [tree(e)]), also=bool(r.subj) and not easy_task)
            v["both"] = en.both([v["case"], v["sit"]])
        elif kind == "hazard_overrides_exemption":
            strict = spec["overrides"]
            lax = next(h for h in r.subj if h != strict)
            v.update(strict=group(strict)[1], lax=group(lax)[1], lax_is=group(lax)[0],
                     lax_only=dom.not_also.format(all=group(lax)[1], other=group(strict)[0], others=group(strict)[1]), strict_all=dom.either_way.format(all=group(strict)[1], other=group(lax)[0], others=group(lax)[1]))
    elif kind in ("change_exception_number", "replace_exception"):
        v.update(noun=en.noun(r.exc[0]), noun2=en.noun(draft.edit[0].exc[0]))
    elif kind == "linked_rule_exception":
        v.update(sit=en.case(draft.edit[0].exc[-1]), ref2=en.ref(draft.core[1]))
    elif kind == "overlap_relaxation":
        freed, kept = spec["freed"], spec["kept"]
        v.update(sit=en.case(draft.everywhere[0][1][0].exc[0]), freed=group(freed)[1], kept_is=group(kept)[0],
                 freed_only=dom.not_also.format(all=group(freed)[1], other=group(kept)[0], others=group(kept)[1]),
                 kept_all=dom.either_way.format(all=group(kept)[1], other=group(freed)[0], others=group(freed)[1]))
    elif kind == "cross_cutting_extension":
        v.update(x=group(spec["from"])[1], y=group(spec["to"])[1])
    elif kind == "two_coordinated_changes":
        name = dom.topics[r.topic].name
        v.update({k: en.amount(r.topic, spec[n]) for k, n in (("A", "from"), ("B", "to"), ("C", "special"))},
                 max=v["ref"] if name.endswith(("limit", "deadline", "cap", "allowance")) else f"the maximum in {v['ref']}",
                 sit=en.case(draft.added[0].ctx[len(r.ctx):]))
        return write("tighten_except" if spec["special"] == spec["from"] else "loosen_and_tighten")
    elif kind == "shared_exemption":
        v.update(ref2=en.ref(draft.core[1]), sit=en.case(draft.edit[0].exc[-1]))
    elif kind == "priority_swap":
        x, y = spec["old_winner"], spec["new_winner"]
        v.update(x_is=group(x)[0], y_is=group(y)[0], ref_x=f"the {spec['name']} for {en.chems((x,), r.ctx)}",
                 ref_y=f"the {spec['name']} for {en.chems((y,), r.ctx)}")
    s = write(kind)
    if isinstance(draft.english, dict) and "may" in draft.english:
        v["may"] = dom.topics[r.topic].may.format(chems=en.chems(r.subj))
        return {**draft.english, "rule": s, "may": write("may" if kind == "add_exception" else "linked_may")}
    return s


def plain_sentence(en, r, shape):
    dom, n = en.d, r.then[2]
    if shape in ("must_first", "case_first"):
        must, sit = en.must(r), en.situation(r)
        s = dom.unchanged_patterns[shape == "case_first"].format(must=must, Must=cap(must), sit=sit)[:-1]
    else:
        c = en.chems(r.subj, () if shape == "leading" else r.ctx)
        s = dom.plain[shape][r.topic].format(C=cap(c), c=c, who=c, n=n)
        if shape == "leading":
            word = dom.unchanged_patterns[1].split(" {sit}")[0]
            s = f"{word} {en.both([en.clause(a) for a in r.ctx])}, {s}"
    return s + (", unless " + en.case(r.exc[0]) if r.exc else "") + "."


# ================================================================ drafts
def samplers(dom, rng, english=HeldoutEnglish):
    out = Sampler(dom, rng), easy.EasySampler(dom, rng)
    for s in out:
        s.en = english(dom, rng)
    return out


def plain_draft(sampler, shape, topic, exemptions):
    """generator_plain.build() for a domain's own shapes and slots."""
    rng, t = sampler.rng, sampler.d.topics[topic]
    one = len(t.subjects) == 1 or shape in ("must_first", "case_first", "person")
    r = sampler.rule(topic, size=1 if one else rng.choice((1, 1, 2)),
                     n_ctx=rng.choice((1, 1, 2)) if shape == "leading" else rng.choice((0, 1, 1)), n_exc=exemptions)
    if r is None:
        return None
    c = r.cond()
    wide = [("the new rule applied to everything", {}, [when(r, None)])]
    if c[0] == "and":
        wide += [(f"the new rule without its condition '{text(p)}'", {}, [when(r, conj(c[1][:i] + c[1][i + 1:]))])
                 for i, p in enumerate(c[1])]
    return Draft("add_rule", [], {}, [r], c, plain_sentence(sampler.en, r, shape), {"shape": shape}, wide, [])


def nochange_task(sampler, form, size):
    """generator_nochange.build() for a domain's own categories and 'weaker requirement' pair."""
    dom, rng, en = sampler.d, sampler.rng, sampler.en
    _, strong, weak = dom.weaker
    if form == "restated":
        src = sampler.rule(sampler.topic(lambda t: t.subjects), size=1, n_ctx=rng.choice((0, 1)), n_exc=rng.choice((0, 1)))
    elif form == "narrower":
        src = sampler.rule(sampler.topic(lambda t: t.subjects), size=1, n_ctx=0, n_exc=0)
    elif form == "one_of":
        src = sampler.rule(sampler.topic(lambda t: len(t.subjects) > 1), size=2, n_ctx=rng.choice((0, 0, 1)), n_exc=0)
    else:
        src = sampler.rule(strong, size=1, n_ctx=rng.choice((0, 0, 1)), n_exc=0)
    if src is None or not src.subj:
        return None
    subj, facts, must, then = src.subj, list(src.ctx) + [neg_atom(e[0]) for e in src.exc], en.must(src), src.then
    if form == "narrower":
        facts.append(rng.choice(dom.topics[src.topic].ctx))
    elif form == "one_of":
        subj = (rng.choice(src.subj),)
    elif form == "weaker":
        then, must = dom.topics[weak].then, dom.topics[weak].must
    sit = en.both([en.subject_clause(subj)] + [en.clause(a) for a in facts])
    cond = conj([disj([tree((h, "==", True)) for h in subj])] + [tree(a) for a in facts])
    fillers, tries = [], 0
    while len(fillers) < size - 1:
        tries += 1
        if tries > 60:
            return None
        r = sampler.filler()
        if r is None or g.subjects_clash(dom, r, [src] + fillers) or (r.cond() is None and r.then[2] is False) \
                or (form == "weaker" and r.topic == weak):
            continue
        fillers.append(r)
    rules = [src] + fillers
    rng.shuffle(rules)
    old, statement = g.lines(rules), g.line("N1", cond, tree(then))
    source = f"R{next(i for i, r in enumerate(rules) if r is src) + 1}"
    name = {"one_of": dom.one_of, "weaker": dom.weaker[0]}.get(form, form)
    return {"kind": "no_change", "old": old, "new": list(old), "scope": text(cond), "statement": statement,
            "amendment": en.pick(*dom.unchanged_patterns).format(must=must, Must=cap(must), sit=sit),
            "spec": {"form": name, "covered_by": source, "statement": statement.split(": ", 1)[1]}}


# ================================================================ candidates, one function per file
class Everything:
    """Stands in for the random generator in g.split_scope(), so it returns every split, not two of them."""
    sample = staticmethod(lambda facts, n: list(facts))


def partial_answers(task):
    """The change made only when F is true, and only when F is false, for every true/false fact F that the
    edit doesn't involve. generator.py tries two random ones; here a task must hold up against all of them."""
    out = []
    for label, ls in g.split_scope(g.parse(task["old"]), g.parse(task["new"]), check.A.parse_condition(task["scope"], check.FACTS), Everything):
        f = label.rsplit(" ", 1)[1]
        turned = [re.sub(rf"^(rule [NP]\d+: if )(not )?{f} then", lambda m: f"{m[1]}{'' if m[2] else 'not '}{f} then", l) for l in ls]
        out += [(label, ls), (label.replace("when ", "when not "), turned)]
    return out


def strict_partial(task, fails, graded):
    """The strict wrong_partial gate: run every one of partial_answers() and note a failure in fails."""
    trees = g.parse(task["old"]), g.parse(task["new"]), check.A.parse_condition(task["scope"], check.FACTS)
    for label, ls in partial_answers(task):
        got = check.grade_answer(*trees, "\n".join(ls), "A", lenient=False)["outcome"]
        graded[got] += 1
        if got != "fail":
            fails.setdefault("wrong_partial", f"{label}: {got}")


def make(job):
    domain, seed, part, slot, i = job
    return candidate(g.load_domain(domain, "heldout_eval"), random.Random(f"{seed}/{domain}/{part}/{slot}/{i}"), part, slot)


def candidate(dom, rng, part, slot, english=HeldoutEnglish):
    """Build one task and run its gates. Shared with generator_newdomains.py. Returns None if the draw didn't work out."""
    task = build(dom, rng, part, slot, english)
    return task and judge(dom, rng, part, task)


def build(dom, rng, part, slot, english=HeldoutEnglish, sizes=(3, 8)):
    """One task that has not been through the gates, or None. sizes: fewest and most rules in a main task."""
    normal, simple = samplers(dom, rng, english)
    if part == "nochange":
        return nochange_task(normal, *slot)
    sampler = normal
    if part == "plain":
        shape, topic, size, exemptions = slot
        draft, sizes = plain_draft(sampler, shape, topic, exemptions), (size, size)
    else:
        if part == "easy":
            sampler, sizes = simple, (3, 4)
        draft = getattr(sampler, slot)()
        if draft:
            draft.english = sentence(sampler, draft, part == "easy")
    task = draft and g.finish(sampler, draft, sizes=sizes)
    if task and part == "easy":
        n = len(easy.overlapping(dom, g.parse(task["old"]), g.parse(task["new"])))
        if n != (0 if slot == "two_coordinated_changes" else 1):
            return None
    return task or None


def judge(dom, rng, part, task):
    """Run the gates on a task: (task, {gate: why it failed}, answers graded, slowest solver call)."""
    check.SLOWEST["ms"] = 0.0
    fails, task["examples_ok"], graded = (nc if part == "nochange" else g).run_gates(dom, task, rng)
    if part != "nochange":
        strict_partial(task, fails, graded)
    return task, fails, graded, check.SLOWEST["ms"]


def path(domain, part, ending=".jsonl", folder=HERE):
    return os.path.join(folder, f"tasks_heldout_{domain}" + ("" if part == "main" else f"_{part}") + ending)


def seen_edits(domain, part, folder=HERE):
    """Edits a new task may not repeat: the domain's worked examples and its files made before this one."""
    g.load_domain(domain, "heldout_eval")
    seen = {g.task_signature(harness.SOURCES_A[e]): e for e in harness.EXAMPLE_IDS}
    for p in {"main": (), "easy": ("main",), "plain": ("main", "easy")}[part]:
        with open(path(domain, p, folder=folder), encoding="utf-8") as f:
            for l in f:
                seen[g.task_signature(json.loads(l))] = f"a task in the {p} file"
    return seen


def generate(domain, part, folder=HERE, workers=None, log=lambda s: None):
    dom, seed = g.load_domain(domain, "heldout_eval"), SEEDS[domain][part]
    if part == "main":
        wanted = {k: PER_KIND for k in g.KIND_TYPE}
    elif part == "easy":
        wanted = EASY
    else:
        wanted = dict(collections.Counter(NOCHANGE if part == "nochange" else dom.plain_slots))
    nochange = part == "nochange"
    gates = nc.GATES if nochange else g.GATES
    kept, stats = g.collect(make, wanted, {} if nochange else seen_edits(domain, part, folder),
                            nc.signature if nochange else g.task_signature, gates, (domain, seed, part), workers, log)
    stats["row"] = row = (lambda s: {"one_of": dom.one_of, "weaker": dom.weaker[0]}.get(s[0], s[0])) if part in ("nochange", "plain") \
        else (lambda s: s)
    for name in ("first", "any"):                                       # slots -> the report's rows
        by = collections.defaultdict(collections.Counter)
        for slot, c in stats[name].items():
            by[row(slot)].update(c)
        stats[name] = by
    tried = collections.Counter()
    for slot, n in stats["tried"].items():
        tried[row(slot)] += n
    stats["tried"] = tried
    random.Random(f"{seed}/{part}/order").shuffle(kept)
    stats["examples"] = g.spread_examples(kept)
    out = []
    for i, t in enumerate(kept, 1):
        kind = t["kind"]
        typ = "no_change" if nochange else g.KIND_TYPE[kind]
        tier = "easy" if part == "easy" else "hard" if typ in g.HARD_TYPES or kind in g.HARD_KINDS else "basic"
        out.append({"id": f"{dom.prefix}{ {'main': '', 'easy': 'E', 'nochange': 'N', 'plain': 'P'}[part]}{i:03d}",
                    "domain": domain, "split": dom.split, "seed": seed, "type": typ, "kind": kind, "tier": tier,
                    **({"expect_change": "no"} if nochange else {}), "family": "other" if nochange else g.FAMILY[typ],
                    "example": t["example"], "amendment": t["amendment"], "scope": t["scope"],
                    "old": t["old"], "new": t["new"], "spec": t["spec"]})
    return out, stats


def report(domain, part, tasks, stats):
    titles = {"main": "Held-out tasks", "easy": "Held-out easy tasks", "nochange": "Held-out no-change tasks",
              "plain": "Held-out plainly worded add_rule tasks"}
    kinds = [("no_change" if part == "nochange" else "add_rule" if part == "plain" else g.KIND_TYPE[k], k) for k in stats["tried"]]
    field = {"nochange": "form", "plain": "shape"}.get(part)
    rows = [{**t, "kind": t["spec"][field]} if field else t for t in tasks]
    body = g.report_text(rows, stats, domain, SEEDS[domain][part], title=f"{titles[part]}: {domain}", kinds=kinds,
                         gates=nc.GATES if part == "nochange" else g.GATES)
    note = ("**Held out: for evaluation only.** Don't train on this file, and don't use it to filter or tune anything. "
            "Its tasks were chosen by the gates alone, which use a solver; no model has seen them.\n\n")
    head, rest = body.split("\n\n", 1)
    return f"{head}\n\n{note}{rest}\n"


def main():
    ap = argparse.ArgumentParser(description="Make the held-out evaluation tasks.")
    ap.add_argument("--domain", choices=DOMAINS)
    ap.add_argument("--part", choices=PARTS)
    ap.add_argument("--out-dir", default=HERE)
    a = ap.parse_args()
    for domain in [a.domain] if a.domain else DOMAINS:
        for part in [a.part] if a.part else PARTS:                       # in this order: later files avoid earlier edits
            tasks, stats = generate(domain, part, a.out_dir, log=lambda s: print(f"  {s}", flush=True))
            with open(path(domain, part, folder=a.out_dir), "w", encoding="utf-8") as f:
                f.writelines(json.dumps(t) + "\n" for t in tasks)
            with open(path(domain, part, "_report.md", a.out_dir), "w", encoding="utf-8") as f:
                f.write(report(domain, part, tasks, stats))
            print(f"wrote {len(tasks)} tasks to {os.path.basename(path(domain, part))}", flush=True)


if __name__ == "__main__":
    main()
