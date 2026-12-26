"""The big training set: about 1,000 new tasks for each training domain, in as many different words as possible.

  python3 generator_train.py                          every domain, then the manifest and variety_report.md
  python3 generator_train.py --domain lab_safety      one domain's files only
  python3 generator_train.py --reports                the manifest and variety_report.md, from the files

Files per domain: tasks_train_<domain>.jsonl (main tasks, 4 to 8 rules), _easy, _plain and _nochange, each with a _report.md.
The wording is in train_wording.py and train_domains.py. The gates are the ones generator_heldout.py runs, strict wrong_partial
included, for lab safety too. On top of them:
  - no task makes the same edit as any task saved before, or as another task here (the duplicate gate);
  - no task has the old rules or the amendment of a task saved before, numbers and rule names aside;
  - REPEAT_CAP: at most 2 tasks of a domain share an amendment, numbers and rule names aside. This also holds for each file.
Every candidate's random numbers depend only on (seed, domain, part, slot, i), and candidates are taken in order,
so the files don't depend on the number of processes.
"""
import argparse, collections, json, multiprocessing, os, random, re, sys, time

import check
import generator as g
import generator_easy as easy
import generator_heldout as held
import generator_newdomains as new
import generator_nochange as nc
import train_domains as td
from train_wording import WORDING, expand

HERE = os.path.dirname(os.path.abspath(__file__))
DOMAINS = td.DOMAINS
PARTS = ("main", "easy", "plain", "nochange")
SEEDS = {"lab_safety": 20271001, "library_lending": 20271101, "club_membership": 20271201}
SEED_OF = {d: {p: s + i for i, p in enumerate(PARTS)} for d, s in SEEDS.items()}
PREFIX = {"lab_safety": "TL", "library_lending": "TB", "club_membership": "TC"}
COUNTS = {"main": 250, "easy": 550, "plain": 100, "nochange": 100}
HALF = ("priority_swap", "overlap_relaxation", "two_coordinated_changes", "cross_cutting_extension", "hazard_overrides_exemption")
FORMS = held.NOCHANGE_FORMS
SHAPES = ("subject", "leading", "must_first", "case_first")
REPEAT_CAP = 2
TRIES = 6                           # an edit that fails the gates this many times is given up
MAX_DRAWS = 6000                    # per slot; a slot that is still short after this many draws stays short


# ================================================================ what to make
def shares(total, weights):
    """total split in proportion to weights; the leftovers go to the largest fractions."""
    unit = total / sum(weights.values())
    out = {k: int(w * unit) for k, w in weights.items()}
    for k in sorted(weights, key=lambda k: out[k] - weights[k] * unit)[:total - sum(out.values())]:
        out[k] += 1
    return out


def half_share(domain):
    """The kinds the small model nearly always fails."""
    return HALF + ("remove_exception",) * (domain == "lab_safety")


def plan(domain, part, total):
    """{slot: tasks wanted}. The slot is what generator_heldout.build() needs to know."""
    rng = random.Random(f"{SEED_OF[domain][part]}/{domain}/plan")
    if part == "main":
        return shares(total, {k: 0.5 if k in half_share(domain) else 1 for k in g.KIND_TYPE})
    if part == "easy":
        return shares(total, dict.fromkeys(easy.KINDS, 1))
    if part == "nochange":
        by_form = shares(total, dict.fromkeys(FORMS, 1))
        return collections.OrderedDict(((form, size), n) for form in reversed(FORMS)          # "weaker" first: it is the one that runs dry
                                       for size, n in shares(by_form[form], dict.fromkeys(nc.SIZES, 1)).items())
    slots = [(shape, topic, exc) for shape in SHAPES for topic in WORDING[domain].plain for exc in (0, 1)]
    rng.shuffle(slots)
    out = collections.Counter()
    for i in range(total):
        shape, topic, exc = slots[i % len(slots)]
        out[shape, topic, rng.choice((3, 4, 5, 6, 7, 8)), exc] += 1
    return out


def label(part, slot):
    return slot if part in ("main", "easy") else f"{'plain' if part == 'plain' else 'no change'}: {slot[0]}"


# ================================================================ tasks saved before
SAVED = ("tasks_generated_lab_safety", "tasks_trainsample_library_lending", "tasks_trainsample_club_membership", "tasks_dev_airline_baggage",
         "tasks_heldout_building_access", "tasks_heldout_expense_policy")


def saved_files(folder=HERE):
    """Every task file made before this set. Named one by one, so that a file made later can't change this set."""
    out = [os.path.join(folder, stem + end + ".jsonl") for stem in SAVED for end in ("", "_easy", "_nochange", "_plain")]
    return [p for p in out if os.path.exists(p)]


def rule_set(task):
    """The old rules, without numbers, rule IDs or order."""
    return tuple(sorted(re.sub(r"\d+", "#", check.canon_rule(r)) for r in g.parse(task["old"])))


def signature(task):
    return nc.signature(task) if task["kind"] == "no_change" else g.task_signature(task)


def saved(domain):
    """What the tasks saved before for this domain look like: {"edit", "rules", "text"}: {what: where}.
    Tasks of other domains use other facts, so only their texts could be the same."""
    out = {"edit": {}, "rules": {}, "text": {}}
    by_domain = collections.defaultdict(list)
    for p in saved_files():
        for line in open(p, encoding="utf-8"):
            t = json.loads(line)
            by_domain[t.get("domain", "lab_safety")].append((os.path.basename(p), t))
    for other in sorted(by_domain, key=lambda d: d == domain):          # this domain last, so that it stays loaded
        purpose = {"train": "train", "dev": "dev"}.get("train" if other in DOMAINS else new.SPLITS.get(other), "heldout_eval")
        g.load_domain(other, purpose)
        for name, t in by_domain[other]:
            out["text"][td.pattern(other, t["amendment"])] = name
            if other == domain:
                out["edit"][signature(t)] = out["rules"][rule_set(t)] = name
    g.load_domain(domain, "train")
    src = held.harness.SOURCES_A
    ids = list(held.harness.EXAMPLE_IDS) + (list(held.harness.HANDWRITTEN_IDS) if domain == "lab_safety" else [])
    for tid in ids:
        out["edit"][g.task_signature(src[tid])] = out["rules"][rule_set(src[tid])] = tid
        out["text"][td.pattern(domain, src[tid]["amendment"])] = tid
    if domain == "lab_safety":
        out["edit"][nc.signature(nc.T8)] = "T8"
    return out


# ================================================================ making them
def rng_of(job):
    domain, part, slot, i = job
    return random.Random(f"{SEED_OF[domain][part]}/{domain}/{part}/{slot}/{i}")


def draft(job):
    """(job, task, edit, rule set, amendment pattern) without the gates, or None. Quick."""
    domain, part, slot, i = job
    task = td.build(domain, rng_of(job), part, slot, (4, 8))
    if not task:
        return None
    return job, task, signature(task), rule_set(task), td.pattern(domain, task["amendment"])


def gated(got):
    job, task = got
    return held.judge(td.domain(job[0]), random.Random(f"{SEED_OF[job[0]][job[1]]}/gates/{job}"), job[1], task)


def fill(pool, domain, part, slot, want, state, stats, row):
    """Up to `want` tasks for one slot. state: what has been used so far (edits, rule sets, patterns)."""
    have, i, waiting = [], 0, []
    while len(have) < want:
        while len(waiting) < 2 * (want - len(have)) + 4 and i < MAX_DRAWS:
            jobs = [(domain, part, slot, i + j) for j in range(32)]
            i += len(jobs)
            waiting += [d for d in pool.map(draft, jobs, chunksize=8) if d]
        if not waiting:
            break
        now, later, edits, texts = [], [], set(), collections.Counter()
        for d in waiting:                                       # repeats are dropped before the slow gates
            _, task, edit, rules, text = d
            if len(now) == want - len(have):
                later.append(d)
            elif edit in state["edit"]:
                stats["repeat"][row] += 1
            elif state["failed"][edit] >= TRIES:
                stats["given up"][row] += 1
            elif rules in state["rules"] or text in state["text"]:
                stats["like a saved task"][row] += 1
            elif state["patterns"][text] >= REPEAT_CAP:
                stats["cap"][row] += 1
            elif rules in state["own rules"]:
                stats["same rules"][row] += 1
            elif edit in edits or state["patterns"][text] + texts[text] >= REPEAT_CAP:
                later.append(d)                                 # decided once the ones ahead of it have been through the gates
            else:
                now.append(d)
                edits.add(edit)
                texts[text] += 1
        for d, (task, fails, graded, ms) in zip(now, pool.map(gated, [d[:2] for d in now], chunksize=1)):
            stats["tried"][row] += 1
            stats["answers"].update(graded)
            stats["slowest"] = max(stats["slowest"], ms)
            for gate in fails:
                stats["any"].setdefault(row, collections.Counter())[gate] += 1
            if fails:
                gate = next(x for x in (nc if part == "nochange" else g).GATES if x in fails)
                stats["first"].setdefault(row, collections.Counter())[gate] += 1
                stats["reasons"].setdefault(gate, collections.Counter())[re.sub(r"\bR?\d+\b", "#", fails[gate])] += 1
                state["failed"][d[2]] += 1
                continue
            state["edit"][d[2]] = "this set"
            state["own rules"].add(d[3])
            state["patterns"][d[4]] += 1
            have.append(task)
        waiting = later
    return have


def new_stats():
    return {"tried": collections.Counter(), "first": {}, "any": {}, "reasons": {}, "answers": collections.Counter(), "slowest": 0.0,
            **{k: collections.Counter() for k in ("repeat", "given up", "like a saved task", "same rules", "cap", "wanted", "made")}}


def generate(domain, workers=None, counts=COUNTS, log=lambda s: None):
    """({part: tasks}, {part: stats})"""
    td.domain(domain)
    before = saved(domain)
    td.domain(domain)
    state = {**before, "failed": collections.Counter(), "patterns": collections.Counter(), "own rules": set()}
    out, stats, short = {}, {}, 0
    with multiprocessing.Pool(workers) as pool:
        for part in ("nochange", "plain", "main", "easy"):              # easy last: it makes up what the others lack
            start, st, kept = time.time(), new_stats(), []
            total = counts[part] + (short if part == "easy" else 0)
            wanted, lacking, dry = plan(domain, part, total), 0, set()

            def add(slot, n):
                got = fill(pool, domain, part, slot, n, state, st, label(part, slot))
                st["made"][label(part, slot)] += len(got)
                kept.extend(got)
                return n - len(got)
            for slot, n in wanted.items():
                st["wanted"][label(part, slot)] += n
                lacking = add(slot, n + (lacking if part == "nochange" else 0))         # a no-change form makes up for the one before
                if lacking:
                    dry.add(slot)
            while part != "main" and len(kept) < total and len(dry) < len(wanted):      # the slots that still have some share what is missing
                left = [s for s in wanted if s not in dry]
                for slot, n in shares(total - len(kept), dict.fromkeys(left, 1)).items():
                    if n and add(slot, n):
                        dry.add(slot)
            missing = total - len(kept)
            if part != "easy":
                short += missing
            for t in kept:
                t["variant"] = part
            out[part], stats[part] = kept, st
            log(f"{domain} {part}: {len(kept)} of {total} tasks, {time.time() - start:.0f} s")
    return finish(domain, out), stats


def finish(domain, parts):
    """Shuffled ids over the whole domain, so that an id says nothing about the file, the kind or the form."""
    dom, out = td.domain(domain), {}
    every = [t for p in PARTS for t in parts[p]]
    ids = list(range(1, len(every) + 1))
    random.Random(f"{SEEDS[domain]}/{domain}/ids").shuffle(ids)
    for t, n in zip(every, ids):
        t["id"] = f"{PREFIX[domain]}{n:04d}"
    for part in PARTS:
        tasks = sorted(parts[part], key=lambda t: t["id"])
        g.spread_examples(tasks)
        out[part] = []
        for t in tasks:
            kind, nochange = t["kind"], part == "nochange"
            typ = "no_change" if nochange else g.KIND_TYPE[kind]
            tier = "easy" if part == "easy" else "hard" if typ in g.HARD_TYPES or kind in g.HARD_KINDS else "basic"
            out[part].append({"id": t["id"], "domain": domain, "split": dom.split, "seed": SEED_OF[domain][part], "type": typ, "kind": kind, "tier": tier,
                              "variant": part, **({"expect_change": "no"} if nochange else {}), "family": "other" if nochange else g.FAMILY[typ],
                              "example": t["example"], "amendment": t["amendment"], "scope": t["scope"], "old": t["old"], "new": t["new"], "spec": t["spec"]})
    return out


# ================================================================ files
def path(domain, part, ending=".jsonl", folder=HERE):
    return os.path.join(folder, f"tasks_train_{domain}" + (f"_{part}" if part != "main" else "") + ending)


def write(domain, tasks, stats, folder=HERE):
    for part in PARTS:
        with open(path(domain, part, folder=folder), "w", encoding="utf-8") as f:
            f.writelines(json.dumps(t) + "\n" for t in tasks[part])
        with open(path(domain, part, "_report.md", folder), "w", encoding="utf-8") as f:
            f.write(report(domain, part, tasks[part], stats[part]))


def load(domain, part, folder=HERE):
    return [json.loads(l) for l in open(path(domain, part, folder=folder), encoding="utf-8")]


def row_of(t):
    return label(t["variant"], (t["spec"]["shape"],) if t["variant"] == "plain" else (form_of(t),)
                 if t["variant"] == "nochange" else t["kind"])


def form_of(t):
    """A no-change task's form, by the name generator_heldout.py uses; the tasks carry the domain's own name for the last two."""
    form = t["spec"]["form"]
    return "weaker" if form.startswith("weaker") else "one_of" if form.startswith("one_") else form


def report(domain, part, tasks, st):
    title = {"main": "main tasks, 4 to 8 rules", "easy": "easy tasks", "plain": "plainly worded added rules", "nochange": "no-change tasks"}[part]
    typ = {row_of(t): t["type"] for t in tasks}
    merged = {**st, "first": collections.defaultdict(collections.Counter, st["first"]), "any": collections.defaultdict(collections.Counter, st["any"]),
              "examples": collections.Counter(t["example"] for t in tasks)}
    body = g.report_text([{**t, "kind": row_of(t)} for t in tasks], merged, domain, SEED_OF[domain][part], title=f"Training set: {domain}, {title}",
                         kinds=[(typ.get(r, ""), r) for r in st["wanted"]], gates=(nc if part == "nochange" else g).GATES)
    head, rest = body.split("\n\n", 1)
    rest, examples = rest.split("## 5 random tasks", 1)
    rows = list(st["wanted"])
    names = (("wanted", "Planned"), ("made", "Made"), ("cap", "Repeat cap"), ("repeat", "Same edit"), ("like a saved task", "Like a saved task"),
             ("same rules", "Same old rules"), ("given up", f"Failed {TRIES} times"))
    table = ["## Dropped before the gates", "", "These candidates never reached the gates. Repeat cap: 2 tasks already had this amendment, numbers and rule names "
             "aside. Same edit: the duplicate gate, over this set and every task saved before. Like a saved task: the old rules or the amendment match a task saved "
             "before, numbers aside (and rule names, for the amendment).", "", "| Kind | " + " | ".join(n for _, n in names) + " |", "|---" * (len(names) + 1) + "|"]
    table += [f"| {r} | " + " | ".join(str(st[k][r]) for k, _ in names) + " |" for r in rows]
    table += ["| **all** | " + " | ".join(str(sum(st[k].values())) for k, _ in names) + " |", "", ""]
    return (f"{head}\n\n**Training split.** Made by generator_train.py. "
            + ("" if part == "nochange" else "The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, both ways round. ")
            + f"The gates use a solver; no model has seen these tasks.\n\n{rest}" + "\n".join(table) + "## 5 random tasks" + examples + "\n")


def manifest(folder=HERE):
    files = []
    for d in DOMAINS:
        for part in PARTS:
            tasks = load(d, part, folder)
            files.append({"file": os.path.basename(path(d, part)), "domain": d, "variant": part, "split": "train", "seed": SEED_OF[d][part], "count": len(tasks),
                          "kinds": dict(sorted(collections.Counter(t["kind"] for t in tasks).items())),
                          **({"forms": dict(sorted(collections.Counter(row_of(t).split(": ")[1] for t in tasks).items()))} if part in ("plain", "nochange") else {})})
    return {"split": "train", "made_by": "generator_train.py", "total": sum(f["count"] for f in files), "files": files}


# ================================================================ variety
DRAWN = 1500                        # sentences drawn per kind to count the patterns


def drawn_text(job):
    """The pattern of one amendment. when: "before" (the wording the domain had) or "after"."""
    when, domain, part, slot, i = job
    rng = random.Random(f"patterns/{when}/{domain}/{part}/{slot}/{i}")
    if when == "after":
        dom = td.dress(td.domain(domain), rng)
        text = None
        if part in ("plain", "nochange") or slot == "change_number":
            t = td.build(domain, rng, part, slot, (4, 4))
            text = t and t["amendment"]
        else:
            s = held.samplers(dom, rng, td.TrainEnglish)[part == "easy"]
            d = getattr(s, slot)()
            text = d and held.sentence(s, d, part == "easy")
    else:
        dom = g.load_domain(domain, "train")
        if part == "nochange":
            t = nc.build(dom, rng, dict(zip(FORMS, nc.FORMS))[slot[0]], slot[1]) if domain == "lab_safety" else held.build(dom, rng, part, slot, new.PatternEnglish)
            text = t and t["amendment"]
        elif domain == "lab_safety":
            if part == "plain":
                import generator_plain as plain
                shape, topic, _, exc = slot
                d = plain.build(g.Sampler(dom, rng), shape, topic, exc)
            else:
                d = getattr(easy.EasySampler(dom, rng) if part == "easy" else g.Sampler(dom, rng), slot)()
            text = d and d.english
        else:
            s = held.samplers(dom, rng, new.PatternEnglish)[part == "easy"]
            d = held.plain_draft(s, slot[0], slot[1], slot[3]) if part == "plain" else getattr(s, slot)()
            text = d and (d.english if part == "plain" else held.sentence(s, d, part == "easy"))
    if isinstance(text, dict):                                          # two ways to say it; generator.finish() picks one
        text = text["may"] if "may" in text and rng.random() < 0.7 else text["rule"]
    return text and td.pattern(domain, td.tidy(domain, text) if when == "after" else td.singular(text))


def slots_of(when, domain):
    """{(part, row): slots}"""
    out = {("main", k): [k] for k in g.KIND_TYPE}
    out.update({("easy", k): [k] for k in easy.KINDS})
    if when == "after":
        plain = [(sh, t, 4, e) for sh in SHAPES for t in WORDING[domain].plain for e in (0, 1)]
    elif domain == "lab_safety":
        import generator_plain
        plain = generator_plain.SLOTS
    else:
        plain = g.load_domain(domain, "train").plain_slots
    out["plain", "all shapes"] = list(dict.fromkeys(plain))
    out.update({("nochange", f): [(f, 4)] for f in FORMS})
    return out


def templates(when, domain, part, row):
    """Sentences as written in the wording files, with their openers and trigger words, before the slots are filled."""
    if when == "before" or part in ("plain", "nochange"):
        return None
    w = WORDING[domain]
    table = {**w.patterns, **(w.easy if part == "easy" else {})}
    keys = {"change_number": ("change_any", "change_up", "change_down"), "add_exception": ("add_exception", "may"), "linked_rule_exception": ("linked_rule_exception", "linked_may"),
            "two_coordinated_changes": ("loosen_and_tighten", "tighten_except")}.get(row, (row,))
    return sum(len(table[k]) for k in keys), sum(len(x) for k in keys for x in expand(table[k], w))


def count_patterns(pool):
    """{(domain, part, row): (before, after)}, different patterns in DRAWN draws each"""
    out = {}
    for d in DOMAINS:
        for when in ("before", "after"):
            for key, slots in slots_of(when, d).items():
                jobs = [(when, d, key[0], slots[i % len(slots)], i) for i in range(DRAWN)]
                got = set(pool.map(drawn_text, jobs, chunksize=50)) - {None, False}
                out.setdefault((d, *key), {})[when] = len(got)
    return out


def core(domain, text):
    """A pattern without its opener and with its trigger words masked, so that "Starting Monday, X stops applying if Y" is "x stops applying ~ y"."""
    w = WORDING[domain]
    for lead in w.leads:
        text = text.removeprefix(lead)
    return re.sub(r"\b(" + "|".join(sorted(w.triggers, key=len, reverse=True)) + r")\b", "~", text.lower())


def words(tasks):
    return collections.Counter(w for t in tasks for w in re.findall(r"[a-z][a-z'-]*", t["amendment"].lower()))


def near(texts):
    """How many texts are the same as an earlier one."""
    return len(texts) - len(set(texts))


def variety(counted, folder=HERE):
    tasks = {d: {p: load(d, p, folder) for p in PARTS} for d in DOMAINS}
    text = {}
    for d in DOMAINS:
        td.domain(d)
        text.update({t["id"]: td.pattern(d, t["amendment"]) for p in PARTS for t in tasks[d][p]})
    out = ["# How varied is the training set?", "", f"{sum(len(ts) for d in tasks.values() for ts in d.values()):,} tasks in 12 files, made by generator_train.py. No model was involved.", "",
           "**Pattern** means the amendment with every number and every rule name masked. The rule name includes what the rule covers, so \"the fume-hood rule for toxic chemicals "
           "is scrapped\" and \"the splash-goggles rule for flammable chemicals is scrapped\" are one pattern: \"[RULE] is scrapped\". Two tasks are **near-duplicates** when "
           "their patterns are the same.", "",
           "## 1. Patterns per kind, before and after the new wording", "",
           f"Each \"before\" and \"after\" is the number of different patterns in {DRAWN:,} random drafts, so a count near {DRAWN:,} means \"at least this many\". \"Written\" is the number of sentences "
           "written by hand for the kind; \"with openers\" counts them again with every opener (\"Starting Monday, \") and trigger word (\"when\", \"if\").", ""]
    for d in DOMAINS:
        out += [f"### {d}", "", "| Variant | Kind or form | Before | After | Written | With openers |", "|---|---|---|---|---|---|"]
        for (dd, part, row), c in counted.items():
            if dd == d:
                t = templates("after", d, part, row) or ("", "")
                out.append(f"| {part} | {row} | {c['before']} | {c['after']} | {t[0]} | {t[1]} |")
        out.append("")
    out += ["The two smallest no-change forms are limited by the logic, not by the wording: see \"Dropped before the gates\" in the _nochange reports.", "",
            "## 2. The tasks", "", "A near-duplicate is a task whose pattern an earlier task of the row already has. The last column is stricter: it also ignores openers such as "
            "\"Starting Monday, \" and treats \"when\", \"if\" and the like as the same word. The repeat cap does not use it.", ""]
    for d in DOMAINS:
        out += [f"### {d}", "", "| Variant | Kind or form | Tasks | Different patterns | Near-duplicates | Near-duplicates, openers aside |", "|---|---|---|---|---|---|"]
        for p in PARTS:
            by = collections.defaultdict(list)
            for t in tasks[d][p]:
                by[row_of(t)].append(text[t["id"]])
            out += [f"| {p} | {r} | {len(xs)} | {len(set(xs))} | {100 * near(xs) / len(xs):.0f}% | {100 * near([core(d, x) for x in xs]) / len(xs):.0f}% |" for r, xs in sorted(by.items())]
        xs = [text[t["id"]] for p in PARTS for t in tasks[d][p]]
        out += [f"| **all** | | {len(xs)} | {len(set(xs))} | {100 * near(xs) / len(xs):.1f}% | {100 * near([core(d, x) for x in xs]) / len(xs):.1f}% |", ""]
    vocab = {d: words([t for p in PARTS for t in tasks[d][p]]) for d in DOMAINS}
    out += ["## 3. Words the three domains share", "", "Different words in the amendments, and how many of them two domains share. \"Share of running text\" is the share of the first "
            "domain's words, counted with repeats, that the other domain also uses. Most shared words are grammar (\"the\", \"is\", \"when\") and numbers' units don't overlap.", "",
            "| Domains | Words in the first | Words in the second | In both | Overlap (both / either) | Share of running text |", "|---|---|---|---|---|---|"]
    for i, a in enumerate(DOMAINS):
        for b in DOMAINS[i + 1:]:
            both, either = set(vocab[a]) & set(vocab[b]), set(vocab[a]) | set(vocab[b])
            out.append(f"| {a}, {b} | {len(vocab[a])} | {len(vocab[b])} | {len(both)} | {100 * len(both) / len(either):.0f}% | {100 * sum(vocab[a][w] for w in both) / sum(vocab[a].values()):.0f}% |")
    all3 = set.intersection(*(set(v) for v in vocab.values()))
    out += ["", f"In all three ({len(all3)}): " + ", ".join(sorted(all3)) + ".", "",
            "No run of 5 words is shared between any two of the six domains (test_generator_train.py checks this).", "",
            "## 4. The most used openers", "", "The first three words of the amendments, numbers aside.", ""]
    for d in DOMAINS:
        c = collections.Counter(" ".join(re.sub(r"\d+", "#", t["amendment"]).split()[:3]) for p in PARTS for t in tasks[d][p])
        out.append(f"- {d}: {len(c)} different; " + ", ".join(f"\"{k}\" {n}" for k, n in c.most_common(6)) + ".")
    return "\n".join(out) + "\n"


def write_reports(folder=HERE):
    with open(os.path.join(folder, "train_manifest.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(manifest(folder), indent=1) + "\n")
    with multiprocessing.Pool() as pool:
        counted = count_patterns(pool)
    with open(os.path.join(folder, "variety_report.md"), "w", encoding="utf-8") as f:
        f.write(variety(counted, folder))


def main():
    ap = argparse.ArgumentParser(description="Make the big training set.")
    ap.add_argument("--domain", choices=DOMAINS)
    ap.add_argument("--workers", type=int)
    ap.add_argument("--reports", action="store_true", help="only the manifest and variety_report.md")
    ap.add_argument("--out-dir", default=HERE)
    a = ap.parse_args()
    start = time.time()
    for d in () if a.reports else (a.domain,) if a.domain else DOMAINS:
        tasks, stats = generate(d, a.workers, log=lambda s: print(s, flush=True))
        write(d, tasks, stats, a.out_dir)
        print(f"{d}: {sum(map(len, tasks.values()))} tasks written, {time.time() - start:.0f} s so far", flush=True)
    if a.reports or not a.domain:
        write_reports(a.out_dir)
        print(f"manifest and variety report written, {time.time() - start:.0f} s in all", flush=True)


if __name__ == "__main__":
    main()
