"""Task generator: old rules + a plain-English amendment + scope + reference answer.

Run:
  python generator.py                          300 lab-safety tasks, seed 20261224
  python generator.py --count 50 --seed 7 --out-dir /tmp/x
Writes, for domain D:
  tasks_generated_D.jsonl        one task per line
  tasks_generated_D_report.md    counts, rejections per gate, 5 random tasks

How a task is made. A builder samples a structured spec (which rule, which condition,
what new behaviour). The new rules, the scope formula, the English sentence and the
deliberately wrong answers are all computed from that one spec, so the reference answer
is right by construction. Then the gates below try to prove the task unfair; a task is
kept only if every gate passes. All grading goes through check.grade_answer(), unchanged.

Gates (see run_gates):
  reference           the reference answer passes in strict mode
  scope               the scope is possible, is not everything, and the rules change inside it
  no_dead_end         every mix of hazards that could comply before still can afterwards
  wrong_unchanged     (a) the old rules, returned as they are, must fail
  wrong_everywhere    (b) the change applied without its scope condition must fail
  wrong_partial       (c) the change applied to only part of the scope must fail
  wrong_off_by_one    (d) any number in a changed rule moved by 1 must fail
  right_rewrites      reordered / split / merged / double-negated / contrapositive answers must pass
  right_formats       the six lenient format variants must pass (and fail to parse in strict mode)
  worked_example      at least one prompt example (E1 to E3) is allowed for the task
  duplicate           no kept task, hand-written task or example has the same edit (numbers ignored)

Same seed, same output (unless a solver call hits the 5 s timeout, which the report would show).
"""
import argparse, collections, importlib, json, multiprocessing, os, random, re, sys
from dataclasses import dataclass, replace
import z3
import check, harness
import notation_a as A

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SEED = 20261224
DOMAINS = {"lab_safety": "domain_lab_safety",          # name -> module holding DOMAIN
           "library_lending": "domain_library_lending", "club_membership": "domain_club_membership",      # train
           "airline_baggage": "domain_airline_baggage",                                                   # dev
           "building_access": "domain_building_access", "expense_policy": "domain_expense_policy"}        # held out
PURPOSES = {"train": "train", "dev": "dev", "heldout_eval": "heldout"}       # what a domain is loaded for -> the split it must be in

# type -> {kind: share of the 300-task target}
MIX = {
    "change_number": {"change_number": 30},
    "add_rule": {"add_rule": 45},
    "delete_rule": {"delete_rule": 45},
    "add_exception": {"add_exception": 45},
    "change_exception": {"change_exception_number": 13, "remove_exception": 14,
                         "exception_to_exception": 16, "replace_exception": 12},
    "interaction": {"linked_rule_exception": 10, "overlap_relaxation": 12, "cross_cutting_extension": 8,
                    "two_coordinated_changes": 12, "shared_exemption": 8},
    "precedence": {"priority_swap": 18, "hazard_overrides_exemption": 12},
}
KIND_TYPE = {k: t for t, ks in MIX.items() for k in ks}
# Families decide which worked example a prompt may show (harness.example_problems).
FAMILY = {"change_number": "number", "add_rule": "rule_set", "delete_rule": "rule_set",
          "add_exception": "exception", "change_exception": "exception",
          "interaction": "other", "precedence": "other"}
HARD_TYPES = {"interaction", "precedence"}
HARD_KINDS = {"exception_to_exception", "replace_exception"}


def load_domain(name, purpose):
    """The only way to get a domain. Dev and held-out domains can't be loaded for training."""
    if purpose not in PURPOSES:
        raise ValueError(f"unknown purpose {purpose!r}")
    if name not in DOMAINS:
        raise ValueError(f"unknown domain {name!r}; known: {sorted(DOMAINS)}")
    dom = importlib.import_module(DOMAINS[name]).DOMAIN
    if dom.split != PURPOSES[purpose]:
        raise ValueError(f"domain {name!r} is in the {dom.split!r} split and can't be used for {purpose!r}")
    harness.use_domain(dom)                                    # point the grader and the prompts at its facts
    return dom


# ================================================================ conditions and text
NEG = {"==": "!=", "!=": "==", "<": ">=", ">=": "<", "<=": ">", ">": "<="}


def neg_atom(a):
    f, op, v = a
    return (f, "==", not v) if isinstance(v, bool) else (f, NEG[op], v)


def tree(a):
    """Atom -> shared tree node. False is written as `not fact`, like the hand-written tasks."""
    f, op, v = a
    return ("not", ("cmp", f, "==", True)) if v is False else ("cmp", f, op, v)


def conj(parts):
    parts = [p for p in parts if p is not None]
    flat = [q for p in parts for q in (p[1] if p[0] == "and" else [p])]
    return None if not flat else flat[0] if len(flat) == 1 else ("and", flat)


def disj(parts):
    flat = [q for p in parts for q in (p[1] if p[0] == "or" else [p])]
    return flat[0] if len(flat) == 1 else ("or", flat)


def neg(c):
    if c[0] == "not":
        return c[1]
    if c[0] == "cmp" and not isinstance(c[3], bool):
        return ("cmp", c[1], NEG[c[2]], c[3])
    return ("not", c)


def text(c, top=True):
    """Shared tree -> Notation A text."""
    if c[0] == "cmp":
        _, f, op, v = c
        if isinstance(v, bool):
            return f if (op == "==") == v else f"not {f}"
        return f"{f} {op} {v}"
    if c[0] == "not":
        inner = c[1]
        return "not " + (text(inner) if inner[0] == "cmp" and isinstance(inner[3], bool) else f"({text(inner)})")
    s = f" {c[0]} ".join(text(x, False) for x in c[1])
    return s if top else f"({s})"


def line(rid, cond, then):
    return f"rule {rid}: {text(then)}" if cond is None else f"rule {rid}: if {text(cond)} then {text(then)}"


# ================================================================ rules
@dataclass(frozen=True)
class Rule:
    """if (any subject) and (all ctx) and not (any exemption) then <topic's requirement>.
    exc is a tuple of exemptions; each exemption is a tuple of atoms that must all hold."""
    topic: str
    then: tuple                 # atom with its number filled in
    subj: tuple = ()
    ctx: tuple = ()
    exc: tuple = ()
    ctx_first: bool = False
    cond_tree: tuple = None     # set when an edited condition no longer has the simple shape

    def subject(self):
        return disj([tree((h, "==", True)) for h in self.subj]) if self.subj else None

    def base(self):
        """The condition without exemptions."""
        s, c = self.subject(), [tree(a) for a in self.ctx]
        return conj(c + [s] if self.ctx_first else [s] + c)

    def cond(self):
        if self.cond_tree is not None:
            return self.cond_tree
        return conj([self.base()] + [neg(conj([tree(a) for a in e])) for e in self.exc])

    def facts(self):
        return {a[0] for a in (self.then,) + self.ctx + tuple(x for e in self.exc for x in e)} | set(self.subj)


def when(rule, cond):
    """The same rule with another condition (None = always)."""
    return RawRule(cond, tree(rule.then))


@dataclass(frozen=True)
class RawRule:
    c: tuple
    t: tuple

    def cond(self):
        return self.c


def then_tree(r):
    return r.t if isinstance(r, RawRule) else tree(r.then)


def lines(rules, ids=None):
    """Rule lines. Rules keep their ID when others are added or deleted (ids: rule position -> ID)."""
    ids = ids or [f"R{i + 1}" for i in range(len(rules))]
    return [line(i, r.cond(), then_tree(r)) for i, r in zip(ids, rules)]


# ================================================================ English
class English:
    def __init__(self, dom, rng):
        self.d, self.rng = dom, rng

    def _look(self, table, atom):
        f, op, v = atom
        if atom in table:
            return table[atom], None
        return table[(f, op, None)], v

    def clause(self, atom, also=False):
        if atom[0] in self.d.hazards:
            word = self.d.hazards[atom[0]][0]
            return f"the chemical is {'also ' if also else ''}{word}"
        opts, n = self._look(self.d.clauses, atom)
        return self.rng.choice(opts).format(n=n)

    def noun(self, atoms):
        s, n = self._look(self.d.nouns, atoms[0])
        return s.format(n=n)

    def subject_clause(self, subj):
        if set(subj) == set(self.d.hazards):
            return "the chemical is " + self.d.all_hazards[0]
        words = [self.d.hazards[h][0] for h in subj]
        return "the chemical is " + (words[0] if len(words) == 1 else " or ".join(words) + " (or both)")

    def chems(self, subj, ctx=()):
        """'toxic chemicals in opened containers': the chemicals, and the rule's other conditions."""
        tail = self.d.ctx_tail(ctx, bool(subj))
        if not subj:
            return "work" + tail if ctx else ""
        if set(subj) == set(self.d.hazards):
            return self.d.all_hazards[1] + tail
        ws = [self.d.hazards[h] for h in subj]
        if len(ws) == 1:
            return ws[0][1] + tail
        if any(w[0].startswith("a ") for w in ws):
            return f"chemicals{tail} that are " + " or ".join(w[0] for w in ws)
        return " or ".join(w[0] for w in ws) + " chemicals" + tail

    def both(self, items):
        return items[0] if len(items) == 1 else " and ".join(items) if len(items) == 2 \
            else ", ".join(items[:-1]) + ", and " + items[-1]

    def situation(self, r):
        """A rule's hazards and ctx: 'the chemical is toxic and the work is done after hours'."""
        return self.both(([self.subject_clause(r.subj)] if r.subj else []) + [self.clause(a) for a in r.ctx])

    def case(self, atoms, also=False):
        """One or two conditions that must hold together, ready to follow 'when'."""
        if len(atoms) == 1:
            return self.clause(atoms[0], also)
        if all(a[0] in self.d.hazards for a in atoms):
            return "the chemical is both " + " and ".join(self.d.hazards[a[0]][0] for a in atoms)
        return "both " + " and ".join(self.clause(a) for a in atoms)

    def ref(self, r):
        """Name an existing rule by topic, chemicals and other conditions, so the name fits
        exactly one rule: 'the fume-hood rule for toxic chemicals after hours'."""
        t, what = self.d.topics[r.topic], self.chems(r.subj, r.ctx)
        return f"the {t.name}" + (f" {t.prep} {what}" if what else "")

    def must(self, r):
        return self.d.topics[r.topic].must.format(n=r.then[2])

    def pick(self, *opts):
        return self.rng.choice(opts)


def cap(s):
    return s[0].upper() + s[1:]


# ================================================================ what a builder returns
@dataclass
class Draft:
    kind: str
    core: list                  # old rules the amendment is about
    edit: dict                  # core position -> new rule, or None to delete it
    added: list                 # rules the amendment adds
    scope: tuple                # tree
    english: str
    spec: dict                  # readable record of what was sampled
    everywhere: list            # [(label, edit, added)]: wrong answers that ignore the scope
    partial: list               # [(label, edit, added)]: wrong answers that do half the job
    fresh_only: bool = False    # the everywhere answers also need another rule deleted (delete_rule)


class Sampler:
    def __init__(self, dom, rng):
        self.d, self.rng = dom, rng
        self.en = English(dom, rng)

    def number(self, ladder, not_=()):
        return self.rng.choice([n for n in ladder if n not in not_])

    def fill(self, atom, not_=()):
        f, op, v = atom
        return (f, op, self.number(self.d.ladders[f], not_)) if v is None else atom

    def subject(self, topic, size=None):
        t = self.d.topics[topic]
        pool = list(t.subjects)
        if not pool or (size and size > len(pool)):
            return None
        if size is None:
            if not t.need_subject and self.rng.random() < 0.35:
                return tuple(t.subjects) if self.rng.random() < 0.6 else ()
            size = min(len(pool), 1 if self.rng.random() < 0.7 else 2)
        chosen = set(self.rng.sample(pool, size))
        return tuple(h for h in t.subjects if h in chosen)

    def rule(self, topic, subj=None, n_ctx=None, n_exc=None, ban=(), ctx=(), exc=None, size=None):
        """Sample a rule. ban: facts it must not mention. Returns None if impossible."""
        t = self.d.topics[topic]
        subj = self.subject(topic, size) if subj is None else subj
        if subj is None:
            return None
        used = {t.then[0]} | set(ban) | {a[0] for a in ctx}
        pool = [a for a in t.ctx if a[0] not in used]
        k = self.rng.choice((0, 0, 1, 1, 2)) if n_ctx is None else n_ctx
        ctx = tuple(ctx) + tuple(self.rng.sample(pool, min(k, len(pool))))
        used |= {a[0] for a in ctx}
        if exc is None:
            k = self.rng.choice((0, 0, 1)) if n_exc is None else n_exc
            pool = [a for a in t.exc if a[0] not in used]
            if k > len(pool):
                return None
            exc = tuple((self.fill(a),) for a in self.rng.sample(pool, k))
        f, op, v = t.then
        then = (f, op, self.number(t.ladder) if v is None else v)
        return Rule(topic, then, subj, ctx, exc, self.rng.random() < 0.4)

    def filler(self):
        """A rule the amendment has nothing to do with."""
        return self.rule(self.topic(lambda t: t.need_subject or self.rng.random() < 0.8))

    def topic(self, ok=lambda t: True):
        return self.rng.choice([k for k, t in self.d.topics.items() if ok(t)])

    def new_exemption(self, r, ban=(), size=1):
        t = self.d.topics[r.topic]
        pool = [a for a in t.exc if a[0] not in r.facts() | set(ban)]
        if len(pool) < size:
            return None
        return tuple(self.fill(a) for a in self.rng.sample(pool, size))

    def extra_atoms(self, r, size=1):
        """Further conditions the rule doesn't mention yet (a hazard or a ctx atom)."""
        t = self.d.topics[r.topic]
        ctxs = {a for x in self.d.topics.values() for a in x.ctx} if not t.ctx else set(t.ctx)
        pool = sorted(ctxs) + [(h, "==", True) for h in self.d.hazards]
        pool = [a for a in pool if a[0] not in r.facts() and a[0] != t.then[0]]
        if len(pool) < size:
            return None
        return tuple(self.rng.sample(pool, size))

    # ------------------------------------------------------------ the kinds of amendment
    def change_number(self):
        r = self.rule(self.topic(lambda t: t.ladder))
        if r is None:
            return None
        t, a = self.d.topics[r.topic], r.then[2]
        b = self.number(t.ladder, (a,))
        if r.cond() is None and b < a:
            return None              # tightening a rule with no condition: nothing to over-apply
        f = r.then[0]
        new = replace(r, then=(f, "<=", b))
        zone = [("cmp", f, ">", b)] if b < a else [("cmp", f, ">", a), ("cmp", f, "<=", b)]
        wide = [("the rule dropped altogether", {0: None}, [])] if b > a else \
               [("the new number applied to all work", {0: when(new, None)}, [])]
        words = self.en.pick(*t.changed)
        ref = self.en.ref(r)
        s = words.format(ref=ref, Ref=cap(ref), a=a, b=b, raised="raised" if b > a else "lowered")
        return Draft("change_number", [r], {0: new}, [], conj([r.cond()] + zone), s,
                     {"from": a, "to": b}, wide, [])

    def add_rule(self):
        r = self.rule(self.topic())
        if r is None or r.cond() is None:
            return None
        en = self.en
        sit, must = en.situation(r) if r.subj or r.ctx else "", en.must(r)
        if r.exc:
            e = r.exc[0]
            if not sit:
                sit = en.case((neg_atom(e[0]),))
            elif self.rng.random() < 0.5:
                sit = sit + ", unless " + en.case(e)
            else:
                base = [en.subject_clause(r.subj)] if r.subj else []
                sit = en.both(base + [en.clause(a) for a in r.ctx] + [en.clause(neg_atom(e[0]))])
        s = en.pick(f"New rule: {must} when {sit}.", f"A new rule is added: {must} when {sit}.",
                    f"From now on, {must} when {sit}.")
        wide = [("the new rule applied to all work", {}, [when(r, None)])]
        c = r.cond()
        if c[0] == "and":
            i = self.rng.randrange(len(c[1]))
            wide.append((f"the new rule without its condition '{text(c[1][i])}'", {},
                         [when(r, conj(c[1][:i] + c[1][i + 1:]))]))
        return Draft("add_rule", [], {}, [r], r.cond(), s, {}, wide, [])

    def delete_rule(self):
        r = self.rule(self.topic())
        if r is None:
            return None
        ref = self.en.ref(r)
        s = self.en.pick(f"{cap(ref)} is withdrawn.", f"{cap(ref)} no longer applies and is removed from this policy.",
                         f"{cap(ref)} is deleted. All other rules stay as they are.",
                         f"This policy no longer includes {ref}.")
        zone = conj([r.cond(), neg(tree(r.then))])
        return Draft("delete_rule", [r], {0: None}, [], zone, s, {}, [], [], fresh_only=True)

    def add_exception(self):
        r = self.rule(self.topic())
        if r is None:
            return None
        e = self.new_exemption(r, size=self.rng.choice((1, 1, 1, 2)))
        if e is None:
            return None
        new = replace(r, exc=r.exc + (e,))
        sit = self.en.case(e)
        zone = conj([r.base()] + [tree(a) for a in e])
        may = self.d.topics[r.topic].may
        # "may now ..." is used only where nothing else in the policy still forbids it (see finish()).
        rule_style = self.en.pick(f"{cap(self.en.ref(r))} no longer applies when {sit}.",
                                  f"{cap(self.en.ref(r))} now has an exception: it does not apply when {sit}.")
        s = {"rule": rule_style, "zone": conj([r.subject()] + [tree(a) for a in e]), "topic": r.topic}
        if may and r.subj:
            s["may"] = may.format(chems=self.en.chems(r.subj)) + f" when {sit}."
        wide = [("the rule dropped altogether", {0: None}, [])]
        if len(e) == 2:
            wide.append(("the exception given for only one of its two conditions",
                         {0: replace(r, exc=r.exc + ((e[0],),))}, []))
        return Draft("add_exception", [r], {0: new}, [], zone, s, {}, wide, [])

    def _with_exception(self, atom_ok=lambda a: True, **kw):
        r = self.rule(self.topic(lambda t: t.exc), n_exc=1, **kw)
        if r is None or r.base() is None or not atom_ok(r.exc[0][0]):
            return None
        return r

    def remove_exception(self):
        r = self._with_exception()
        if r is None:
            return None
        e = r.exc[0][0]
        noun, ref = self.en.noun((e,)), self.en.ref(r)
        s = self.en.pick(f"The exemption for {noun} is removed from {ref}.",
                         f"{cap(ref)} no longer exempts {noun}.",
                         f"{cap(ref)} now applies even when {self.en.clause(e)}. That exemption is withdrawn.")
        return Draft("remove_exception", [r], {0: replace(r, exc=())}, [], conj([r.base(), tree(e)]), s, {},
                     [("the rule applied to all work", {0: when(r, None)}, [])], [])

    def change_exception_number(self):
        r = self._with_exception(lambda a: a[2] not in (True, False) and not isinstance(a[2], str))
        if r is None:
            return None
        f, op, a = r.exc[0][0]
        b = self.number(self.d.ladders[f], (a,))
        new = replace(r, exc=(((f, op, b),),))
        lo, hi = min(a, b), max(a, b)
        old_noun, new_noun, ref = self.en.noun(((f, op, a),)), self.en.noun(((f, op, b),)), self.en.ref(r)
        s = self.en.pick(f"The exemption in {ref} now covers {new_noun}, instead of {old_noun}.",
                         f"{cap(ref)} now exempts {new_noun}. Until now it exempted {old_noun}.")
        wide = [("the rule dropped altogether", {0: None}, [])] if b > a else \
               [("the exemption removed altogether", {0: replace(r, exc=())}, [])]
        return Draft("change_exception_number", [r], {0: new}, [],
                     conj([r.base(), ("cmp", f, ">", lo), ("cmp", f, "<=", hi)]), s, {"from": a, "to": b}, wide, [])

    def exception_to_exception(self):
        r = self._with_exception()
        x = r and self.extra_atoms(r, size=self.rng.choice((1, 1, 1, 2)))
        if not x:
            return None
        e = r.exc[0][0]
        keep = neg(tree(e))                                     # the exemption's condition, as the rule shows it
        new = when(r, conj([r.base(), disj([keep, conj([tree(a) for a in x])])]))
        sit, noun, ref = self.en.case(x, also=True), self.en.noun((e,)), self.en.ref(r)
        s = self.en.pick(f"In {ref}, the exemption for {noun} no longer applies when {sit}.",
                         f"{cap(ref)} still exempts {noun}, except when {sit}.")
        wide = [("the exemption removed altogether", {0: replace(r, exc=())}, [])]
        half = [("the exemption kept only for the excluded case", {0: when(r, conj(
            [r.base(), disj([keep, neg(conj([tree(a) for a in x]))])]))}, [])]
        return Draft("exception_to_exception", [r], {0: new}, [], conj([r.base(), tree(e)] + [tree(a) for a in x]),
                     s, {}, wide, half)

    def replace_exception(self):
        r = self._with_exception()
        e2 = r and self.new_exemption(r)
        if not e2:
            return None
        e = r.exc[0]
        ref = self.en.ref(r)
        s = self.en.pick(f"In {ref}, the exemption for {self.en.noun(e)} is replaced by an exemption for {self.en.noun(e2)}.",
                         f"{cap(ref)} no longer exempts {self.en.noun(e)}. It now exempts {self.en.noun(e2)} instead.")
        return Draft("replace_exception", [r], {0: replace(r, exc=(e2,))}, [],
                     conj([r.base(), disj([tree(e[0]), tree(e2[0])])]), s, {},
                     [("the rule dropped altogether", {0: None}, [])],
                     [("the new exemption added but the old one kept", {0: replace(r, exc=(e, e2))}, []),
                      ("the old exemption removed but the new one not added", {0: replace(r, exc=())}, [])])

    def linked_rule_exception(self):
        """Ease one rule; a second rule that comes into play in just that case must stay as it is."""
        t1, t2, atom = self.rng.choice(self.d.linked)
        r1 = self.rule(t1, size=1, n_exc=0)
        if r1 is None:
            return None
        s2 = self.rng.choice([r1.subj, tuple(h for h in self.d.topics[t2].subjects)])
        kw = dict(exc=((neg_atom(atom),),)) if neg_atom(atom) in self.d.topics[t2].exc else dict(ctx=(atom,), exc=())
        r2 = self.rule(t2, subj=s2, n_ctx=0, **kw)
        if r2 is None:
            return None
        e = self.new_exemption(r1, ban=(r2.then[0],))
        if e is None:
            return None
        new = replace(r1, exc=(e,))
        sit = self.en.case(e)
        still = f"{cap(self.en.ref(r2))} still applies."
        may = self.d.topics[t1].may.format(chems=self.en.chems(r1.subj))
        s = {"rule": f"{cap(self.en.ref(r1))} no longer applies when {sit}. {still}",
             "may": f"{may} when {sit}. {still}", "zone": conj([r1.subject()] + [tree(a) for a in e]), "topic": t1}
        return Draft("linked_rule_exception", [r1, r2], {0: new}, [], conj([r1.base()] + [tree(a) for a in e]), s,
                     {"linked_rule": 1},
                     [("the rule dropped altogether", {0: None}, []),
                      ("the linked rule exempted too", {0: new, 1: replace(r2, exc=r2.exc + (e,))}, [])], [])

    def overlap_relaxation(self):
        """Exempt one of a rule's two hazards; a chemical with both must stay covered."""
        r = self.rule(self.topic(lambda t: len(t.subjects) > 1), size=2, n_exc=0)
        e = r and self.new_exemption(r)
        if not e:
            return None
        freed, kept = self.rng.sample(r.subj, 2)
        F_, K_ = tree((freed, "==", True)), tree((kept, "==", True))
        ctx = [tree(a) for a in r.ctx]
        new = when(r, conj(ctx + [disj([K_, conj([F_, neg(tree(e[0]))])])]))
        plural = {h: self.d.hazards[h][1] for h in r.subj}
        sit, ref = self.en.case(e), self.en.ref(r)
        s = self.en.pick(f"{cap(ref)} no longer applies to {plural[freed]} when {sit}. It still applies to all "
                         f"{plural[kept]}, including those that are also {self.d.hazards[freed][0]}.".replace(
                             "also a peroxide former", "also peroxide formers"),
                         f"When {sit}, {ref} now applies only to {plural[kept]}, whether or not they are also "
                         f"{self.d.hazards[freed][0]}.".replace("also a peroxide former", "also peroxide formers"))
        scope = conj(ctx + [F_, neg(K_), tree(e[0])])
        return Draft("overlap_relaxation", [r], {0: new}, [], scope, s, {"freed": freed, "kept": kept},
                     [("both hazards exempted", {0: replace(r, exc=(e,))}, []),
                      ("chemicals with both hazards exempted too", {0: when(r, conj(
                          ctx + [r.subject(), neg(conj([F_, tree(e[0])]))]))}, [])], [])

    def cross_cutting_extension(self):
        """Everything that covers hazard X now also covers hazard Y."""
        hz = list(self.d.hazards)
        x, y = self.rng.sample(hz, 2)
        topics = self.rng.sample([k for k, t in self.d.topics.items() if x in t.subjects and y in t.subjects],
                                 self.rng.choice((2, 2, 3)))
        core = []
        for k in topics:
            other = [h for h in hz if h not in (x, y)]
            subj = (x,) if self.rng.random() < 0.7 else (x, self.rng.choice(other))
            r = self.rule(k, subj=tuple(h for h in hz if h in subj))
            if r is None:
                return None
            core.append(r)
        grow = lambda r: replace(r, subj=tuple(h for h in hz if h in r.subj or h == y))
        X, Y = self.d.hazards[x], self.d.hazards[y]
        s = self.en.pick(f"Every rule that currently applies to {X[1]} now also applies to {Y[1]}, whether or not they are "
                         f"{X[0]}. Nothing else changes.".replace("they are a peroxide former", "they are also peroxide formers"),
                         f"From now on, {Y[1]} must follow every rule that currently covers {X[1]}, on the same terms. "
                         f"Nothing else changes.")
        edit = {i: grow(r) for i, r in enumerate(core)}
        return Draft("cross_cutting_extension", core, edit, [], tree((y, "==", True)), s, {"from": x, "to": y},
                     [("the rules applied to every chemical", {i: replace(r, subj=()) for i, r in enumerate(core)}, [])],
                     [(f"only rule {i + 1} of {len(core)} extended", {i: edit[i]}, []) for i in range(len(core))])

    def two_coordinated_changes(self):
        """One sentence, two edits: a new general number plus a different number for a special case."""
        r = self.rule(self.topic(lambda t: len(t.ladder) > 2), n_exc=0)
        x = r and self.extra_atoms(r, size=self.rng.choice((1, 2)))
        if not x:
            return None
        t, a, f = self.d.topics[r.topic], r.then[2], r.then[0]
        X = conj([tree(q) for q in x])
        case, ref = self.en.case(x), self.en.ref(r)
        unit, what = t.unit, "limit" if t.unit == "mL" else "maximum"
        Ref = cap(ref) if t.unit == "mL" else f"The maximum in {ref}"
        zone = lambda lo, hi=None: [("cmp", f, ">", lo)] + ([("cmp", f, "<=", hi)] if hi else [])
        if self.rng.random() < 0.6:                              # looser in general, stricter in the special case
            ups = [n for n in t.ladder if n > a]
            downs = [n for n in t.ladder if n < a]
            if not ups or not downs:
                return None
            b, c = self.rng.choice(ups), self.rng.choice(downs)
            general, special = replace(r, then=(f, "<=", b)), replace(r, ctx=r.ctx + x, then=(f, "<=", c))
            s = self.en.pick(f"{Ref} is raised from {a} to {b} {unit}, but when {case}, the {what} is now only {c} {unit}.",
                             f"{Ref} is now {b} {unit} instead of {a} {unit}, except that it is {c} {unit} when {case}.")
            scope = conj([r.cond(), disj([conj(zone(a, b)), conj([X] + zone(c))])])
            wide = [("the special-case number applied to everyone", {0: replace(r, then=(f, "<=", c))}, []),
                    ("the general rule dropped", {0: None}, [special])]
            half = [("only the general number changed", {0: general}, []), ("only the special case added", {}, [special])]
            return Draft("two_coordinated_changes", [r], {0: general}, [special], scope, s,
                         {"from": a, "to": b, "special": c}, wide, half)
        downs = [n for n in t.ladder if n < a]                    # stricter in general, unchanged in the special case
        if not downs:
            return None
        b = self.rng.choice(downs)
        general = when(replace(r, then=(f, "<=", b)), conj([r.cond(), neg(X)]))
        old_case = replace(r, ctx=r.ctx + x)
        s = self.en.pick(f"{Ref} is lowered from {a} to {b} {unit}, but when {case}, it stays at {a} {unit}.",
                         f"{Ref} is now {b} {unit} instead of {a} {unit}, except that it is still {a} {unit} when {case}.")
        return Draft("two_coordinated_changes", [r], {0: general}, [old_case],
                     conj([r.cond(), neg(X)] + zone(b)), s, {"from": a, "to": b, "special": a},
                     [("the lower number applied to everyone", {0: replace(r, then=(f, "<=", b))}, [])],
                     [("the special case left with no limit", {0: general}, [])])

    def shared_exemption(self):
        """One exemption that has to go into two rules."""
        k = self.topic(lambda t: len(t.subjects) > 1)
        h = self.rng.sample(self.d.topics[k].subjects, 2)
        r1, r2 = self.rule(k, subj=(h[0],)), self.rule(k, subj=(h[1],))
        if r1 is None or r2 is None:
            return None
        e = self.new_exemption(r1, ban=r2.facts())
        if e is None:
            return None
        t = self.d.topics[k]
        n1, n2 = self.en.chems(r1.subj, r1.ctx), self.en.chems(r2.subj, r2.ctx)
        name = t.name
        plural = re.sub(r"^rule ", "rules ", name) if name.startswith("rule ") else name + "s"
        sit = self.en.case(e)
        s = self.en.pick(f"The two {plural} ({t.prep} {n1} and {t.prep} {n2}) no longer apply when {sit}.",
                         f"When {sit}, neither {self.en.ref(r1)} nor {self.en.ref(r2)} applies any more.")
        n = [replace(r, exc=r.exc + (e,)) for r in (r1, r2)]
        scope = conj([disj([r1.base(), r2.base()])] + [tree(a) for a in e])
        return Draft("shared_exemption", [r1, r2], {0: n[0], 1: n[1]}, [], scope, s, {},
                     [("both rules dropped altogether", {0: None, 1: None}, [])],
                     [("only the first rule exempted", {0: n[0]}, []), ("only the second rule exempted", {1: n[1]}, [])])

    def priority_swap(self):
        """Two rules disagree where both hazards are present; the other one now wins."""
        k = self.rng.choice(sorted(self.d.swap))
        name, thens = self.d.swap[k]
        a, b = self.rng.sample(list(self.d.hazards), 2)
        if thens is None:
            t = self.d.topics[k]
            v1, v2 = self.rng.sample(t.ladder, 2)
            thens = [(t.then[0], "<=", v) for v in (v1, v2)]
            pool = t.ctx
        else:
            thens = self.rng.sample(thens, 2)
            pool = self.d.topics["goggles" if k == "eye" else k].ctx
        ctx = tuple(self.rng.sample(pool, self.rng.choice((0, 0, 1))))
        cf = self.rng.random() < 0.4
        topic = "goggles" if k == "eye" else k
        P = Rule(topic, thens[0], (a,), ctx, (), cf)
        Q = Rule(topic, thens[1], (b,), ctx, (), cf)
        less = lambda r, h: when(r, conj([r.base(), ("not", tree((h, "==", True)))]))
        X, Y = self.d.hazards[a], self.d.hazards[b]
        s = self.en.pick(
            f"When a chemical is both {X[0]} and {Y[0]}, the {name} for {Y[1]} now takes priority over the {name} for {X[1]}, "
            f"instead of the other way round.",
            f"For chemicals that are both {X[0]} and {Y[0]}, the {name} for {Y[1]} now applies instead of the one for {X[1]}.".replace(
                "both a peroxide former", "both peroxide formers").replace("and a peroxide former", "and peroxide formers"))
        scope = conj([tree((a, "==", True)), tree((b, "==", True))] + [tree(c) for c in ctx])
        d = Draft("priority_swap", [P, less(Q, a)], {0: less(P, b), 1: Q}, [], scope, s,
                  {"old_winner": a, "new_winner": b, "name": name},
                  [(f"the losing rule dropped altogether", {0: None, 1: Q}, [])],
                  [("the new winner extended but the old winner not cut back", {1: Q}, []),
                   ("the old winner cut back but the new winner not extended", {0: less(P, b)}, [])])
        d.spec["topic"] = topic
        return d

    def hazard_overrides_exemption(self):
        """A rule for two hazards has an exemption; one hazard now overrides it."""
        r = self.rule(self.topic(lambda t: len(t.subjects) > 1), size=2, n_exc=1)
        if r is None:
            return None
        e = r.exc[0][0]
        strict, lax = self.rng.sample(r.subj, 2)
        S_, L_, ctx = tree((strict, "==", True)), tree((lax, "==", True)), [tree(a) for a in r.ctx]
        new = when(r, conj(ctx + [disj([S_, conj([L_, neg(tree(e))])])]))
        ref, noun = self.en.ref(r), self.en.noun((e,))
        sp, lp = self.d.hazards[strict][1], self.d.hazards[lax]
        s = self.en.pick(
            f"In {ref}, the exemption for {noun} no longer applies to {sp}, even if they are also {lp[0]}. "
            f"It still applies to other {lp[1]}.".replace("also a peroxide former", "also peroxide formers"),
            f"{cap(ref)} now takes priority over its exemption for {noun} whenever the chemical is "
            f"{self.d.hazards[strict][0]}. In all other cases the exemption still comes first.")
        return Draft("hazard_overrides_exemption", [r], {0: new}, [], conj(ctx + [S_, tree(e)]), s,
                     {"overrides": strict},
                     [("the exemption removed altogether", {0: replace(r, exc=())}, [])],
                     [("only chemicals with both hazards lose the exemption",
                       {0: when(r, conj(ctx + [r.subject(), disj([conj([S_, L_]), neg(tree(e))])]))}, [])])


# ================================================================ a complete task
def subjects_clash(dom, r, others):
    """Two rules of the same topic must be tellable apart by name, so their hazards must be
    listed and must not overlap. (A chemical can still have both hazards.)"""
    for o in others:
        if isinstance(o, Rule) and isinstance(r, Rule) and o.topic == r.topic:
            if not o.subj or not r.subj or set(o.subj) & set(r.subj):
                return True
    return False


def permission_is_clean(dom, topic, zone, others):
    """May the English say "X may now ..."? Only if, in the situations the sentence describes,
    no OTHER rule holds with the old requirement but breaks without it. Otherwise the
    sentence would have two readings, and the rule is named instead."""
    t = dom.topics[topic]
    good, bad = tree(t.then), tree(t.broken)
    v = check.S.vars[t.then[0]]
    others_f = check.S.policy([("x", r.cond(), then_tree(r)) for r in others])
    v2 = z3.Const("other_value", v.sort())
    without = z3.substitute(z3.And(z3.Not(others_f), check.S.cond(bad)), (v, v2))
    return check.always(z3.Not(z3.And(check.S.cond(zone), others_f, check.S.cond(good), without)))


def finish(sampler, draft, sizes=(4, 8)):
    """Surround the draft's rules with unrelated ones (sizes: fewest and most in total) and write everything out."""
    dom, rng = sampler.d, sampler.rng
    core, total = list(draft.core), rng.randint(*sizes)
    # The special case in two_coordinated_changes shares its hazards with the rule it belongs to.
    named = core + (list(draft.added) if draft.kind != "two_coordinated_changes" else [])
    for i, r in enumerate(named):
        if subjects_clash(dom, r, named[:i]):
            return None
    if draft.kind == "priority_swap":                          # no third rule may join the contest
        named.append(Rule(draft.spec["topic"], (None, None, None)))
    fillers, tries = [], 0
    hazard_x = draft.spec.get("from") if draft.kind == "cross_cutting_extension" else None
    while len(core) + len(fillers) < total:
        tries += 1
        if tries > 60:
            return None
        r = sampler.filler()
        if r is None or subjects_clash(dom, r, named + fillers):
            continue
        if hazard_x and hazard_x in r.subj and draft.spec["to"] not in r.subj:
            continue                                           # "every rule that applies to X" must be exactly the core
        if r.cond() is None and r.then[2] is False:
            continue
        fillers.append(r)
    order = [("core", i) for i in range(len(core))] + [("fill", i) for i in range(len(fillers))]
    rng.shuffle(order)
    old = [core[i] if k == "core" else fillers[i] for k, i in order]
    pos = {i: order.index(("core", i)) for i in range(len(core))}

    def apply(edit, added, also_delete=None):
        out, ids = [], []
        for p, r in enumerate(old):
            hit = next((i for i in edit if pos[i] == p), None)
            r = r if hit is None else edit[hit]
            if r is not None and p != also_delete:
                out.append(r)
                ids.append(f"R{p + 1}")
        for j, r in enumerate(added):
            out.append(r)
            ids.append(f"R{len(old) + 1 + j}")
        return lines(out, ids)

    s = draft.english
    if isinstance(s, dict):
        target = pos[0]
        others = [r for p, r in enumerate(old) if p != target]
        use_may = "may" in s and rng.random() < 0.7 and permission_is_clean(dom, s["topic"], s["zone"], others)
        draft.spec["wording"] = "permission" if use_may else "names the rule"
        s = cap(s["may"] if use_may else s["rule"])
    wide = [(label, apply(e, a)) for label, e, a in draft.everywhere]
    if draft.fresh_only:
        for p in rng.sample([p for p in range(len(old)) if p != pos[0]], 2):
            wide.append((f"rule R{p + 1} deleted as well", apply({0: None}, [], also_delete=p)))
    return {
        "kind": draft.kind, "amendment": s, "scope": text(draft.scope), "old": lines(old),
        "new": apply(draft.edit, draft.added), "spec": draft.spec,
        "wrong_everywhere": wide, "wrong_partial": [(label, apply(e, a)) for label, e, a in draft.partial],
    }


# ================================================================ gates
def parse(rule_lines):
    return A.parse_rules("\n".join(rule_lines), check.FACTS)


def mask(rule):
    """Canonical rule text with every number replaced by N."""
    return re.sub(r"\d+", "N", check.canon_rule(rule))


def edit_signature(old, new):
    """What the amendment changes, ignoring IDs, order, numbers and untouched rules.
    Two tasks with the same signature count as near-duplicates."""
    o, n = {check.canon_rule(r): r for r in old}, {check.canon_rule(r): r for r in new}
    return (tuple(sorted(mask(r) for k, r in o.items() if k not in n)),
            tuple(sorted(mask(r) for k, r in n.items() if k not in o)))


def facts_in(c, out=None):
    out = set() if out is None else out
    if c is None:
        return out
    if c[0] == "cmp":
        out.add(c[1])
    else:
        for x in (c[1] if c[0] in ("and", "or") else [c[1]]):
            facts_in(x, out)
    return out


def as_condition(r):
    _, cond, then = r
    return then if cond is None else disj([neg(cond), then])


def rule_line(r):
    return line(*r)


def nudge(c, k, delta):
    """Copy of condition c with its k-th whole number moved by delta. Returns (copy, numbers seen)."""
    if c is None:
        return None, 0
    if c[0] == "cmp":
        if type(c[3]) is not int:
            return c, 0
        return (("cmp", c[1], c[2], c[3] + delta) if k == 0 else c), 1
    if c[0] == "not":
        x, n = nudge(c[1], k, delta)
        return ("not", x), n
    parts, seen = [], 0
    for x in c[1]:
        y, n = nudge(x, k - seen, delta)
        parts.append(y)
        seen += n
    return (c[0], parts), seen


def off_by_one(old, new):
    """Every whole number in a changed or added rule, moved by +1 and by -1."""
    before = {check.canon_rule(r) for r in old}
    out = []
    for i, (rid, cond, then) in enumerate(new):
        if check.canon_rule((rid, cond, then)) in before:
            continue
        for part in ("if", "then"):
            total = nudge(cond if part == "if" else then, -1, 0)[1]
            for k in range(total):
                for d in (1, -1):
                    c = nudge(cond, k, d)[0] if part == "if" else cond
                    t = nudge(then, k, d)[0] if part == "then" else then
                    ls = [rule_line(r) for r in new]
                    ls[i] = line(rid, c, t)
                    out.append((f"{rid}, number {k + 1} in the '{part}' part, {d:+d}", ls))
    return out


def split_scope(old, new, scope, rng):
    """(c) The change applied only when some fact the edit never mentions is true: any edit can
    be written this way, because `if E then (new rule)` and `if not E then (old rule)` are legal rules."""
    okeys, nkeys = {check.canon_rule(r) for r in old}, {check.canon_rule(r) for r in new}
    same = [r for r in new if check.canon_rule(r) in okeys]
    gone = [r for r in old if check.canon_rule(r) not in nkeys]
    came = [r for r in new if check.canon_rule(r) not in okeys]
    used = facts_in(scope)
    for r in gone + came:
        used |= facts_in(r[1]) | facts_in(r[2])
    free = sorted(f for f, s in check.FACTS.items() if s["type"] == "bool" and f not in used)
    out = []
    for f in rng.sample(free, min(2, len(free))):
        E = ("cmp", f, "==", True)
        ls = [rule_line(r) for r in same]
        ls += [line(f"N{i}", E, as_condition(r)) for i, r in enumerate(came)]
        ls += [line(f"P{i}", ("not", E), as_condition(r)) for i, r in enumerate(gone)]
        out.append((f"the change made only when {f}", ls))
    return out


def rewrites(old, new, rng):
    """Differently written answers that mean the same as the reference."""
    before = {check.canon_rule(r) for r in old}
    changed = [i for i, r in enumerate(new) if check.canon_rule(r) not in before] or [rng.randrange(len(new))]
    i = rng.choice(changed)
    rid, cond, then = new[i]
    rest = [rule_line(r) for j, r in enumerate(new) if j != i]
    out = []
    order = list(range(len(new)))
    rng.shuffle(order)
    out.append(("reordered and renumbered", [line(f"X{n}", new[j][1], new[j][2]) for n, j in enumerate(order)]))
    f = rng.choice([f for f, s in check.FACTS.items() if s["type"] == "bool"])
    E = ("cmp", f, "==", True)
    out.append((f"one rule split in two by {f}", rest + [line("S1", conj([cond, E]), then), line("S2", conj([cond, ("not", E)]), then)]))
    ors = [x for x in ([cond] if cond and cond[0] == "or" else (cond[1] if cond and cond[0] == "and" else [])) if x[0] == "or"]
    if ors:
        others = [x for x in cond[1] if x is not ors[0]] if cond[0] == "and" else []
        out.append(("one rule split in two at its 'or'",
                    rest + [line(f"S{n}", conj([x] + others), then) for n, x in enumerate(ors[0][1])]))
    if len(new) > 1:
        j = rng.choice([j for j in range(len(new)) if j != i])
        both = conj([as_condition(new[i]), as_condition(new[j])])
        out.append(("two rules merged into one", [rule_line(r) for n, r in enumerate(new) if n not in (i, j)] + [line("M", None, both)]))
    nn = lambda c: ("not", ("not", c))
    out.append(("double negation", rest + [line(rid, nn(cond) if cond else None, nn(then))]))
    if cond:
        out.append(("contrapositive", rest + [line(rid, ("not", then), ("not", cond))]))
        out.append(("written as 'or' with no 'if'", rest + [line(rid, None, disj([("not", cond), then]))]))
    return out


FORMATS = ("True/False", "quoted option", "trailing period", "&& and ||", "uppercase AND/OR/NOT", "code fence")


def format_variant(name, new_lines):
    """The reference in one of the six lenient formats. Three of them need a word the task may
    not contain, so an always-true rule is added to carry it; that never changes the meaning."""
    bools, enum, option = ("in_fume_hood", "working_alone", "after_hours"), "eye_protection", "none"
    if enum not in check.FACTS:                                # another domain is in use: take its own facts
        bools = [f for f, s in check.FACTS.items() if s["type"] == "bool"][-3:]
        enum, option = next((f, s["values"][0]) for f, s in check.FACTS.items() if s["type"] == "enum")
    carrier = f"rule Z9: ({bools[0]} or not {bools[0]}) and ({enum} == {option} or {enum} != {option})"
    ls = list(new_lines) + [carrier]
    body = lambda l, f: l.split(": ", 1)[0] + ": " + f(l.split(": ", 1)[1])
    if name == "True/False":
        ls = [body(l, lambda s: re.sub(rf"\b({'|'.join(bools)})\b", r"\1 == True", s)) for l in ls]
    elif name == "quoted option":
        ls = [re.sub(rf"({enum} [!=]= )(\w+)", r'\1"\2"', l) for l in ls]
    elif name == "trailing period":
        ls = [l + "." for l in ls]
    elif name == "&& and ||":
        ls = [body(l, lambda s: s.replace(" and ", " && ").replace(" or ", " || ")) for l in ls]
    elif name == "uppercase AND/OR/NOT":
        ls = [body(l, lambda s: re.sub(r"\b(and|or|not)\b", lambda m: m.group().upper(), s)) for l in ls]
    elif name == "code fence":
        ls = ["```"] + ls + ["```"]
    return ls


GATES = ("reference", "scope", "no_dead_end", "wrong_unchanged", "wrong_everywhere", "wrong_partial",
         "wrong_off_by_one", "right_rewrites", "right_formats", "worked_example", "duplicate")


def hazard_mixes_ok(dom, old, new):
    """Hazard mixes that could comply under the old rules but no longer can."""
    bad = []
    hz = list(dom.hazards)
    for m in range(2 ** len(hz)):
        mix = z3.And([check.S.vars[h] == bool(m >> i & 1) for i, h in enumerate(hz)])
        can = [check.holds_everywhere(z3.Not(z3.And(mix, check.S.policy(p))))[0] for p in (old, new)]
        if can[0] == "counterexample" and can[1] != "counterexample":
            bad.append([h for i, h in enumerate(hz) if m >> i & 1])
    return bad


def allowed_examples(old, new, fam):
    """harness.example_problems() applied to a task that isn't in a file yet."""
    tid = "_candidate_"
    harness.SOURCES_A[tid] = {"old": [rule_line(r) for r in old], "new": [rule_line(r) for r in new], "family": fam}
    for w in ("old", "new"):
        harness._RULESETS.pop((tid, w), None)
    try:
        return [e for e in harness.EXAMPLE_IDS if not harness.example_problems(tid, e)]
    finally:
        del harness.SOURCES_A[tid]


def run_gates(dom, task, rng):
    """Run every gate except `duplicate` (which needs the kept tasks; see generate()), with no
    early stop. Returns ({gate: reason it failed}, allowed examples, answers graded)."""
    old, new = parse(task["old"]), parse(task["new"])
    scope = A.parse_condition(task["scope"], check.FACTS)
    fails, graded = {}, collections.Counter()

    def grade(ls, lenient=False):
        out = check.grade_answer(old, new, scope, "\n".join(ls), "A", lenient=lenient)["outcome"]
        graded[out] += 1
        return out

    out = grade(task["new"])
    if out != "pass":
        fails["reference"] = out
    sc, po, pn = check.S.cond(scope), check.S.policy(old), check.S.policy(new)
    possible = lambda f: check.holds_everywhere(z3.Not(f))[0] == "counterexample"
    if not possible(sc):
        fails["scope"] = "scope is impossible"
    elif not possible(z3.Not(sc)):
        fails["scope"] = "scope is everything"
    elif not possible(z3.And(sc, po != pn)):
        fails["scope"] = "nothing changes inside the scope"
    dead = hazard_mixes_ok(dom, old, new)
    if dead:
        fails["no_dead_end"] = f"no way to comply when {dead[0]}"

    def must_fail(gate, answers):
        for label, ls in answers:
            got = grade(ls) if ls else "fail"
            if got != "fail":
                fails.setdefault(gate, f"{label}: {got}")

    must_fail("wrong_unchanged", [("old rules", task["old"])])
    must_fail("wrong_everywhere", task["wrong_everywhere"])
    must_fail("wrong_partial", task["wrong_partial"] + split_scope(old, new, scope, rng))
    must_fail("wrong_off_by_one", off_by_one(old, new))
    for label, ls in rewrites(old, new, rng):
        got = grade(ls)
        if got != "pass":
            fails.setdefault("right_rewrites", f"{label}: {got}")
    for name in FORMATS:
        ls = format_variant(name, task["new"])
        got = grade(ls, lenient=True), grade(ls, lenient=False)
        if got != ("pass", "parse_error"):
            fails.setdefault("right_formats", f"{name}: lenient {got[0]}, strict {got[1]}")
    examples = allowed_examples(old, new, FAMILY[KIND_TYPE[task["kind"]]])
    if not examples:
        fails["worked_example"] = "every worked example overlaps with the task"
    return fails, examples, graded


def handwritten_signatures():
    out = {}
    for tid, t in harness.SOURCES_A.items():
        if tid in harness.HANDWRITTEN_IDS or tid in harness.EXAMPLE_IDS:
            out[edit_signature(parse(t["old"]), parse(t["new"]))] = tid
    return out


# ================================================================ the run
def targets(count):
    """Scale the 300-task mix to `count` tasks (largest remainders get the leftovers)."""
    flat = [(k, n) for ks in MIX.values() for k, n in ks.items()]
    whole = sum(n for _, n in flat)
    exact = {k: count * n / whole for k, n in flat}
    got = {k: int(x) for k, x in exact.items()}
    for k in sorted(exact, key=lambda k: -(exact[k] - got[k]))[:count - sum(got.values())]:
        got[k] += 1
    return got


def candidate_strict(job):
    """candidate() with the wrong_partial gate the other domains use: every unrelated true/false fact, not two random ones."""
    from generator_heldout import strict_partial              # that module imports this one
    got = candidate(job)
    if got:
        strict_partial(got[0], got[1], got[2])
        got = got[:3] + (check.SLOWEST["ms"],)
    return got


def candidate(job):
    """Build and check one candidate. Its random numbers depend only on the job, so the result is
    the same however many processes share the work. Returns None if the draw didn't work out."""
    domain, purpose, seed, kind, i = job
    dom = load_domain(domain, purpose)
    rng = random.Random(f"{seed}/{domain}/{kind}/{i}")
    sampler = Sampler(dom, rng)
    draft = getattr(sampler, kind)()
    task = draft and finish(sampler, draft)
    if not task:
        return None
    check.SLOWEST["ms"] = 0.0
    fails, examples, graded = run_gates(dom, task, rng)
    task["examples_ok"] = examples
    return task, fails, graded, check.SLOWEST["ms"]


def collect(make, wanted, seen, signature, gates, args, workers=None, log=lambda s: None):
    """Keep drawing candidates until every kind has its number of tasks.
    make(job) builds and checks one candidate; job = args + (kind, i). seen: signature -> who has it."""
    kept, first, anyfail, reasons, tried = [], {}, {}, {}, collections.Counter()
    answers, slowest = collections.Counter(), 0.0
    with multiprocessing.Pool(workers) as pool:
        for kind, want in wanted.items():
            first[kind], anyfail[kind], have, i = collections.Counter(), collections.Counter(), 0, 0
            while have < want:
                if i > 400 * want + 2000:
                    raise RuntimeError(f"only {have} of {want} {kind} tasks found; the domain is too small for this many")
                batch = max(16, 3 * (want - have))
                jobs = [args + (kind, i + j) for j in range(batch)]
                i += batch
                for got in pool.map(make, jobs, chunksize=2):
                    if got is None or have == want:
                        continue
                    task, fails, graded, ms = got
                    tried[kind] += 1
                    answers.update(graded)
                    slowest = max(slowest, ms)
                    sig = signature(task)
                    if sig in seen:
                        fails["duplicate"] = f"same edit as {seen[sig]}"
                    for g in fails:
                        anyfail[kind][g] += 1
                    if fails:
                        g = next(g for g in gates if g in fails)
                        first[kind][g] += 1
                        why = re.sub(r"\bR?\d+\b", "#", fails[g])
                        reasons.setdefault(g, collections.Counter())[why] += 1
                        continue
                    seen[sig] = "another generated task"
                    kept.append(task)
                    have += 1
            log(f"{kind}: kept {have} of {tried[kind]} candidates")
    return kept, {"tried": tried, "first": first, "any": anyfail, "reasons": reasons, "answers": answers,
                  "slowest_ms": slowest}


def spread_examples(kept):
    """Give each task one of its allowed worked examples, as evenly as possible. Returns the counts."""
    used = collections.Counter()
    for t in kept:
        t["example"] = min(t["examples_ok"], key=lambda e: (used[e], e))
        used[t["example"]] += 1
    return used


def task_signature(task):
    return edit_signature(parse(task["old"]), parse(task["new"]))


def generate(domain="lab_safety", count=300, seed=DEFAULT_SEED, purpose="train", log=lambda s: None, workers=None, strict=False):
    dom = load_domain(domain, purpose)
    if hasattr(dom, "patterns"):                               # this script's sentences are about chemicals
        raise ValueError(f"tasks for {domain!r} are made by generator_newdomains.py or generator_heldout.py, which use its own wording")
    kept, stats = collect(candidate_strict if strict else candidate, targets(count), handwritten_signatures(), task_signature, GATES,
                          (domain, purpose, seed), workers, log)
    random.Random(f"{seed}/{domain}/order").shuffle(kept)
    stats["examples"], out = spread_examples(kept), []
    for i, t in enumerate(kept, 1):
        typ = KIND_TYPE[t["kind"]]
        out.append({"id": f"G{i:03d}", "domain": domain, "split": dom.split, "seed": seed, "type": typ, "kind": t["kind"],
                    "tier": "hard" if typ in HARD_TYPES or t["kind"] in HARD_KINDS else "basic",
                    "family": FAMILY[typ], "example": t["example"], "amendment": t["amendment"], "scope": t["scope"],
                    "old": t["old"], "new": t["new"], "spec": t["spec"]})
    return out, stats


def report_text(tasks, stats, domain, seed, title=None, kinds=None, gates=GATES):
    """kinds: [(type, kind)] in table order."""
    kinds = kinds or [(typ, k) for typ, ks in MIX.items() for k in ks]
    out = [f"# {title or 'Generated tasks: ' + domain}", "",
           f"{len(tasks)} tasks, seed {seed}. {sum(stats['tried'].values())} candidates were built to get them. "
           f"Gate runs graded {sum(stats['answers'].values())} answers, with "
           f"{stats['answers']['could_not_verify']} solver timeouts.", "",
           "## Tasks per type", "", "| Type | Kind | Tasks | Candidates | Kept |", "|---|---|---|---|---|"]
    by = collections.Counter(t["kind"] for t in tasks)
    for typ, k in kinds:
        if by[k]:
            out.append(f"| {typ} | {k} | {by[k]} | {stats['tried'][k]} | {100 * by[k] / stats['tried'][k]:.0f}% |")
    size = collections.Counter(len(t["old"]) for t in tasks)
    out += ["", "Rules per task: " + ", ".join(f"{n} rules: {size[n]}" for n in sorted(size)) + ".",
            "Worked example in the prompt: " + ", ".join(f"{e}: {n}" for e, n in sorted(stats["examples"].items())) + ".", "",
            "## Rejections per gate", "",
            "Every gate runs on every candidate. \"Any\" counts all candidates a gate would reject; \"first\" counts each "
            "rejected candidate once, under the first gate it failed (in this order).", "",
            "| Gate | Any | First | Most common reason |", "|---|---|---|---|"]
    tot = lambda which, g: sum(c[g] for c in stats[which].values())
    for g in gates:
        why = stats["reasons"].get(g)
        out.append(f"| {g} | {tot('any', g)} | {tot('first', g)} | {why.most_common(1)[0][0] if why else ''} |")
    gs = [g for g in gates if tot("any", g)]
    out += ["", "By kind (\"any\" counts):", "", "| Kind | " + " | ".join(gs) + " |", "|---" * (len(gs) + 1) + "|"]
    out += [f"| {k} | " + " | ".join(str(stats["any"][k][g]) for g in gs) + " |" for k in stats["tried"]]
    out += ["", "## 5 random tasks", ""]
    for t in sorted(random.Random(f"{seed}/{domain}/report").sample(tasks, min(5, len(tasks))), key=lambda t: t["id"]):
        o, n = set(t["old"]), set(t["new"])
        out += [f"### {t['id']} ({t['kind']}, {len(t['old'])} rules)", "", f"**Amendment:** {t['amendment']}", "",
                f"**Scope:** `{t['scope']}`", "", "```diff"]
        out += [("- " if l not in n else "  ") + l for l in t["old"]] + ["+ " + l for l in t["new"] if l not in o] + ["```", ""]
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Generate amendment tasks that pass every fairness gate.")
    ap.add_argument("--domain", default="lab_safety")
    ap.add_argument("--count", type=int, default=300)
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--purpose", choices=list(PURPOSES), default="train")
    ap.add_argument("--strict-partial", action="store_true", help="wrong_partial tries every unrelated true/false fact, not two")
    ap.add_argument("--out-dir", default=HERE)
    a = ap.parse_args(argv)
    if a.purpose == "heldout_eval":                            # this script's file names and wording are for training
        sys.exit("held-out tasks are made by generator_heldout.py, which names its files tasks_heldout_...")
    try:
        tasks, stats = generate(a.domain, a.count, a.seed, a.purpose, log=lambda s: print(s, flush=True), strict=a.strict_partial)
    except ValueError as e:
        sys.exit(str(e))
    stem = os.path.join(a.out_dir, f"tasks_generated_{a.domain}" + "_strict" * a.strict_partial)
    with open(stem + ".jsonl", "w") as f:
        f.writelines(json.dumps(t) + "\n" for t in tasks)
    with open(stem + "_report.md", "w") as f:
        f.write(report_text(tasks, stats, a.domain, a.seed))
    print(f"wrote {len(tasks)} tasks to {stem}.jsonl and {stem}_report.md (slowest solver call {stats['slowest_ms']:.0f} ms)")


if __name__ == "__main__":
    main()
