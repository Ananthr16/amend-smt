"""The three training domains, dressed in train_wording.py's extra wording. Used by generator_train.py only.

domain(name) gives a copy of the domain with every sentence pattern expanded; the domain files themselves are
untouched. dress(dom, rng) then picks the few phrases one task uses where the shared code expects a single one.
"""
import itertools, re
from dataclasses import fields, replace
from functools import lru_cache

import generator as g
import generator_heldout as held
import generator_newdomains as new
from generator import English, cap
from heldout_wording import HeldoutDomain
from train_wording import WORDING, expand

DOMAINS = tuple(WORDING)
LED = 0.35                          # share of announcements that open with a lead such as "Starting Monday, "


def lab_domain():
    """domain_lab_safety.py's domain with the parts generator_heldout.py expects of a domain added."""
    base = g.load_domain("lab_safety", "train")
    return HeldoutDomain(**{f.name: getattr(base, f.name) for f in fields(base)}, prefix="T", thing="the chemical",
                         not_also="{all} that are not also {other}", either_way="{all}, whether or not they are also {other}",
                         amount={"mL": "{n} mL", "months": "{n} months"}, weaker=("weaker_eye", "goggles", "any_eye"), one_of="one_hazard")


@lru_cache(maxsize=None)
def _dressed(name):
    dom, w = lab_domain() if name == "lab_safety" else g.load_domain(name, "train"), WORDING[name]
    topics = {k: replace(t, may=t.may[:1].lower() + t.may[1:]) for k, t in {**dom.topics, **w.topics}.items()}
    more = lambda old, extra: {k: v + list(extra.get(k, ())) for k, v in old.items()}
    return replace(dom, topics=topics, clauses=more(dom.clauses, w.clauses),
                   patterns={k: expand(p, w) for k, p in w.patterns.items()}, easy_patterns={k: expand(p, w) for k, p in w.easy.items()},
                   unchanged_patterns=expand(["!" + p for p in w.unchanged], w)[0])


def domain(name):
    g.load_domain(name, "train")                                # points the grader and the prompts at this domain
    return _dressed(name)


def weaker_pairs(dom):
    return (dom.weaker,) + WORDING[dom.name].weaker


def dress(dom, rng):
    """The domain with one plain sentence per topic, one trigger and one 'weaker requirement' pair picked."""
    w, pick = WORDING[dom.name], lambda ps: rng.choice(ps)
    t1, t2 = rng.choice(w.triggers), rng.choice(w.triggers)
    said = {k: pick(ps) for k, ps in w.plain.items()}
    low = {k: (p[0] + "c" + p[2:]) if p.startswith("{C}") else p[0].lower() + p[1:] for k, p in said.items()}
    return replace(dom, plain={"subject": said, "leading": low}, weaker=rng.choice(weaker_pairs(dom)),
                   patterns=Picked(dom.patterns, rng), easy_patterns=Picked(dom.easy_patterns, rng),
                   unchanged_patterns=(w.unchanged[0].replace("{w}", t1), w.unchanged[1].replace("{W}", cap(t2))))


class Picked:
    """{kind: patterns}, giving the patterns with a lead for a share LED of the lookups."""
    def __init__(self, table, rng):
        self.table, self.rng = table, rng

    def __contains__(self, kind):
        return kind in self.table

    def __getitem__(self, kind):
        bare, led = self.table[kind]
        return led if led and self.rng.random() < LED else bare


class TrainEnglish(new.PatternEnglish):
    """Picks among the extra names, nouns and requirements."""
    def __init__(self, dom, rng):
        super().__init__(dom, rng)
        self.w = WORDING[dom.name]

    def noun(self, atoms):
        f, op, v = atoms[0]
        key = atoms[0] if atoms[0] in self.d.nouns else (f, op, None)
        return self.rng.choice((self.d.nouns[key],) + self.w.nouns.get(key, ())).format(n=v)

    def must(self, r):
        return self.rng.choice((self.d.topics[r.topic].must,) + self.w.must.get(r.topic, ())).format(n=r.then[2])

    def name(self, topic):
        t = self.d.topics[topic]
        return self.rng.choice([(t.name, t.prep)] + [self.w.names[topic]] * (topic in self.w.names))

    def ref(self, r):
        (name, prep), what = self.name(r.topic), self.chems(r.subj, r.ctx)
        return f"the {name}" + (f" {prep} {what}" if what else "")

    def chems(self, subj, ctx=()):
        return English.chems(self, subj, ctx) if self.d.name == "lab_safety" else super().chems(subj, ctx)


# ================================================================ the text of one task
def singular(s):
    return re.sub(r"\b1 (week|guest|month)s\b", r"1 \1", s)


def tidy(name, s):
    s = re.sub(r"\b(even|only) (?:whenever|every time|any time)\b", r"\1 when", s)
    if name == "lab_safety":
        # "must not work alone every time ..." could mean "only sometimes"
        s = re.sub(r"\b((?:not|nobody|cannot|no|nothing|neither)\b[^.:;]*?) every time\b", r"\1 whenever", s, flags=re.I)
        s = s.replace("they are also a peroxide former", "they are also peroxide formers").replace("that are not also a peroxide former", "that are not also peroxide formers")
        s = re.sub(r"([Cc]hemicals[^.,;:]*? that are \w+) or a peroxide former\b", r"\1 or peroxide formers", s)
    return singular(s)


def number_sentence(sampler, r, a, b):
    """change_number: patterns for either direction, plus the ones for going up or for going down."""
    dom, en = sampler.d, sampler.en
    way = "change_up" if b > a else "change_down"
    bare = dom.patterns.table["change_any"][0] + dom.patterns.table[way][0]
    led = dom.patterns.table["change_any"][1] + dom.patterns.table[way][1]
    ref = en.ref(r)
    top = ref if dom.topics[r.topic].name.endswith(("limit", "cap")) else f"the maximum in {ref}"
    v = {"ref": ref, "max": top, "A": en.amount(r.topic, a), "B": en.amount(r.topic, b)}
    return en.pick(*(led if sampler.rng.random() < LED else bare)).format(**v, Ref=cap(ref), Max=cap(top))


def restate(dom, task, rng):
    """A no-change task's statement as one of the plain sentences, where it has the shape of one; else None."""
    _, cond, then = g.parse(["rule N1: " + task["spec"]["statement"]])[0]
    parts = [held.atom(c) if c[0] != "or" else None for c in held.parts_of(cond)]
    if None in parts:
        return None
    subj = tuple(a[0] for a in parts if a[0] in dom.hazards)
    need, ctx = held.atom(then), tuple(a for a in parts if a[0] not in dom.hazards)
    for k, t in dom.topics.items():
        if k in dom.plain["subject"] and need[:2] == t.then[:2] and t.then[2] in (None, need[2]) and set(ctx) <= set(t.ctx):
            en = TrainEnglish(dom, rng)
            return held.plain_sentence(en, g.Rule(k, need, subj, ctx), "leading" if ctx and rng.random() < 0.4 else "subject")
    return None


def build(name, rng, part, slot, sizes):
    """One task without its gates. part: main, easy, mid (a main task with 3 or 4 rules), plain or nochange."""
    dom = dress(domain(name), rng)
    if part in ("main", "mid") and slot == "change_number":
        task = number_task(dom, rng, sizes)
    else:
        task = held.build(dom, rng, "main" if part == "mid" else part, slot, TrainEnglish, sizes)
    if not task:
        return None
    if part == "nochange" and rng.random() < 0.5:
        task["amendment"] = restate(dom, task, rng) or task["amendment"]
    task["amendment"] = tidy(name, task["amendment"])
    return task


def number_task(dom, rng, sizes):
    sampler, _ = held.samplers(dom, rng, TrainEnglish)
    sampler.d = replace(dom, topics={k: replace(t, changed=("-",)) for k, t in dom.topics.items()})
    draft = sampler.change_number()
    if not draft:
        return None
    sampler.d = dom
    draft.english = number_sentence(sampler, draft.core[0], draft.spec["from"], draft.spec["to"])
    return g.finish(sampler, draft, sizes=sizes)


# ================================================================ comparing texts
@lru_cache(maxsize=None)
def _refs(name):
    """A pattern for every way this domain's sentences can name a rule: 'the fume-hood rule for toxic chemicals after hours'."""
    if name in DOMAINS:
        dom, words = domain(name), WORDING[name]
        names = {(t.name, t.prep) for t in dom.topics.values()} | set(words.names.values())
        en = TrainEnglish(dom, None)
    else:
        dom = g.load_domain(name, {"dev": "dev"}.get(new.SPLITS.get(name), "heldout_eval"))
        names, en = {(t.name, t.prep) for t in dom.topics.values()}, held.HeldoutEnglish(dom, None)
    names |= {(n, "for") for n, _ in dom.swap.values()} | {("one", "for")}
    hz, ctxs = tuple(dom.hazards), sorted({a for t in dom.topics.values() for a in t.ctx})
    subjects = [()] + [tuple(h for h in hz if h in c) for k in (1, 2) for c in itertools.combinations(hz, k)] + [hz]
    heads = sorted({en.chems(s) for s in subjects if s}, key=len, reverse=True)
    whole = {en.chems(s, c) for s in subjects for k in range(4) for c in itertools.combinations(ctxs, k)} - {""}
    whole |= {tidy(name, x) for x in whole}
    alone = "|".join(re.escape(x) for x in sorted(whole, key=len, reverse=True))
    return re.compile(r"\bthe (?:" + "|".join(rf"{re.escape(n)}(?: {p} (?:{alone}))?" for n, p in sorted(names, key=lambda x: -len(x[0]))) + r")(?![\w-])", re.I)


def pattern(name, amendment):
    """The amendment with every rule name and every number masked out."""
    amendment = re.sub(r"\bthe two [^()]+ \([^()]*\)", "[RULE] and [RULE]", amendment, flags=re.I)       # "the two fume-hood rules (for ... and for ...)"
    return re.sub(r"\d+", "#", _refs(name).sub("[RULE]", amendment))
