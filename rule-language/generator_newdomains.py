"""Tasks for the domains added after lab safety and the held-out pair: two for training, one for dev.

Run:  python generator_newdomains.py                             all three files
      python generator_newdomains.py --domain library_lending
Writes:
  tasks_trainsample_library_lending.jsonl    60 tasks, a sample to read (split "train")
  tasks_trainsample_club_membership.jsonl    60 tasks, a sample to read (split "train")
  tasks_dev_airline_baggage.jsonl            100 tasks (split "dev"): for deciding when to stop training
and a _report.md next to each. A file holds one domain, so it holds one split.

The task logic, the sentence builder and all the gates are the ones generator_heldout.py uses, including
its stricter wrong_partial gate (see partial_answers() there). Only the facts and the wording are new.
No model is involved anywhere.
"""
import argparse, collections, json, os, random, re

import generator as g
import generator_easy as easy
import generator_heldout as held
import generator_nochange as nc
from heldout_wording import HeldoutEnglish

HERE = os.path.dirname(os.path.abspath(__file__))
SPLITS = {"library_lending": "train", "club_membership": "train", "airline_baggage": "dev"}
DOMAINS = tuple(SPLITS)
SEEDS = {"library_lending": 20270401, "club_membership": 20270501, "airline_baggage": 20270601}
FILES = {d: ("tasks_dev_" if s == "dev" else "tasks_trainsample_") + d for d, s in SPLITS.items()}
PARTS = ("main", "easy", "nochange", "plain")
FORMS = held.NOCHANGE_FORMS


def plan(domain):
    """{part: {slot: how many}} for a domain's file. A slot is a kind, a no-change (form, size) or a plain sentence slot."""
    if SPLITS[domain] == "dev":                                          # 6 x 15 + 10 = 100
        return {"main": {k: 6 for k in g.KIND_TYPE},
                "nochange": dict(collections.Counter((FORMS[i % 4], 3 + (i + i // 4) % 4) for i in range(10)))}
    slots = g.load_domain(domain, "train").plain_slots                   # 45 + 6 + 4 + 5 = 60
    return {"main": {k: 3 for k in g.KIND_TYPE},
            "easy": {k: 1 for k in easy.KINDS[::2]},
            "nochange": {(f, 3 + i): 1 for i, f in enumerate(FORMS)},
            "plain": {slots[i]: 1 for i in (0, 3, 5, 7, 12)}}            # one of each main sentence shape


class PatternEnglish(HeldoutEnglish):
    def __init__(self, *args):
        super().__init__(*args)
        self.joined = {}

    def both(self, items):
        """Join clauses. A clause added to a joined pair makes one list of three, and two clauses about the same
        thing name it once: 'the borrower owes fines and has a junior account'."""
        parts = [x for item in items for x in self.joined.get(item, [item])]
        items = parts
        leads = {" ".join(x.split()[:2]) for x in items}
        if len(items) == 2 and len(leads) == 1 and not any("(or both)" in x for x in items):
            items = [items[0], items[1][len(leads.pop()) + 1:]]
        out = super().both(items)
        self.joined[out] = parts
        return out


def make(job):
    domain, seed, part, slot, i = job
    dom = g.load_domain(domain, SPLITS[domain])
    made = held.candidate(dom, random.Random(f"{seed}/{domain}/{part}/{slot}/{i}"), part, slot, PatternEnglish)
    if made:                                                             # "1 weeks" -> "1 week"
        made[0]["amendment"] = re.sub(r"\b1 (week|guest)s\b", r"1 \1", made[0]["amendment"])
    return made


def label(dom, part, slot):
    """The report's name for a slot."""
    if part in ("nochange", "plain"):
        return f"{part}: " + {"one_of": dom.one_of, "weaker": dom.weaker[0]}.get(slot[0], slot[0])
    return slot if part == "main" else f"easy: {slot}"


def path(domain, ending=".jsonl", folder=HERE):
    return os.path.join(folder, FILES[domain] + ending)


def generate(domain, workers=None, log=lambda s: None):
    dom, seed = g.load_domain(domain, SPLITS[domain]), SEEDS[domain]
    seen, kept, parts = {g.task_signature(held.harness.SOURCES_A[e]): e for e in held.harness.EXAMPLE_IDS}, [], {}
    for part, wanted in plan(domain).items():
        nochange = part == "nochange"
        got, stats = g.collect(make, wanted, {} if nochange else seen, nc.signature if nochange else g.task_signature,
                               nc.GATES if nochange else g.GATES, (domain, seed, part), workers, log)
        for name in ("first", "any"):                                   # slots -> the report's rows
            by = collections.defaultdict(collections.Counter)
            for slot, c in stats[name].items():
                by[label(dom, part, slot)].update(c)
            stats[name] = by
        tried = collections.Counter()
        for slot, n in stats["tried"].items():
            tried[label(dom, part, slot)] += n
        stats["tried"], parts[part] = tried, stats
        kept += [{**t, "variant": part} for t in got]
    random.Random(f"{seed}/{domain}/order").shuffle(kept)
    used, out = g.spread_examples(kept), []
    for i, t in enumerate(kept, 1):
        kind, nochange = t["kind"], t["variant"] == "nochange"
        typ = "no_change" if nochange else g.KIND_TYPE[kind]
        tier = "easy" if t["variant"] == "easy" else "hard" if typ in g.HARD_TYPES or kind in g.HARD_KINDS else "basic"
        out.append({"id": f"{dom.prefix}{'S' if dom.split == 'train' else ''}{i:03d}", "domain": domain, "split": dom.split, "seed": seed,
                    "type": typ, "kind": kind, "tier": tier, "variant": t["variant"], **({"expect_change": "no"} if nochange else {}),
                    "family": "other" if nochange else g.FAMILY[typ], "example": t["example"], "amendment": t["amendment"],
                    "scope": t["scope"], "old": t["old"], "new": t["new"], "spec": t["spec"]})
    return out, {"parts": parts, "examples": used}


def report(domain, tasks, stats):
    dom, seed = g.load_domain(domain, SPLITS[domain]), SEEDS[domain]
    row = {t["id"]: label(dom, t["variant"], (t["spec"]["form" if t["variant"] == "nochange" else "shape"],) if t["variant"] in ("nochange", "plain")
                          else t["kind"]) for t in tasks}
    order = [r for p in stats["parts"].values() for r in p["tried"]]
    merged = {"examples": stats["examples"], "answers": sum((p["answers"] for p in stats["parts"].values()), collections.Counter()),
              "tried": sum((p["tried"] for p in stats["parts"].values()), collections.Counter()), "reasons": {}, "first": {}, "any": {}}
    for p in stats["parts"].values():
        merged["first"].update(p["first"])
        merged["any"].update(p["any"])
        for gate, c in p["reasons"].items():
            merged["reasons"].setdefault(gate, collections.Counter()).update(c)
    typ = {row[t["id"]]: t["type"] for t in tasks}
    gates = g.GATES[:-1] + tuple(x for x in nc.GATES if x not in g.GATES) * ("nochange" in stats["parts"]) + g.GATES[-1:]
    title = "Dev tasks" if dom.split == "dev" else "Training sample"
    body = g.report_text([{**t, "kind": row[t["id"]]} for t in tasks], merged, domain, seed, title=f"{title}: {domain}",
                         kinds=[(typ[r], r) for r in order], gates=gates)
    use = {"dev": "**Dev split.** For deciding when to stop training. Never train on this file.",
           "train": "**Training split.** A sample to read; the full training set is a separate job."}[dom.split]
    head, rest = body.split("\n\n", 1)
    return (f"{head}\n\n{use} The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, "
            f"both ways round. The gates use a solver; no model has seen these tasks.\n\n{rest}\n")


def main():
    ap = argparse.ArgumentParser(description="Make the dev set and the training samples.")
    ap.add_argument("--domain", choices=DOMAINS)
    ap.add_argument("--out-dir", default=HERE)
    a = ap.parse_args()
    for domain in [a.domain] if a.domain else DOMAINS:
        tasks, stats = generate(domain, log=lambda s: print(f"  {s}", flush=True))
        with open(path(domain, folder=a.out_dir), "w", encoding="utf-8") as f:
            f.writelines(json.dumps(t) + "\n" for t in tasks)
        with open(path(domain, "_report.md", a.out_dir), "w", encoding="utf-8") as f:
            f.write(report(domain, tasks, stats))
        print(f"wrote {len(tasks)} tasks to {os.path.basename(path(domain))}", flush=True)


if __name__ == "__main__":
    main()
