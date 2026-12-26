"""Tests for the big training set (generator_train.py).

Run:  python test_generator_train.py      (about an hour; output saved in test_generator_train_output.txt)
      add --part files, or --part lab_safety, library_lending or club_membership, to run one part
      add --quick to skip making the files again, which is most of the time

  files    1. every task file, report, spot-check file and domain made before is byte for byte the same, and so are the grader,
              the parser and the Z3 translation; train_manifest.json fits the files
           2. thousands of drawn amendments share no run of 5 words, and no key word, with another domain; every kind has 60 or more patterns
           3. lab safety's strict wrong_partial gate is an option, and the default is as before
  a domain 4. the files: counts, ids, seeds, split
           5. no task repeats, or is a near-duplicate of, a task saved before; the repeat cap holds
           6. every task passes every gate again, with fresh random wrong answers, and every unrelated true/false fact
           7. the logic, checked a second way: a small evaluator that shares no code with the grader or solver
           8. the English and the vocabulary
           9. the no-change tasks: the redundant rule passes and edits that change behavior fail
          10. prompts
          11. the same bytes with 1 process and with 4
"""
import collections, itertools, json, multiprocessing, os, random, re, sys
import check, harness
import check_nochange as cn
import generator as g
import generator_easy as easy
import generator_heldout as held
import generator_nochange as nc
import generator_train as gt
import test_generator as tg
import test_generator_heldout as th
import test_generator_newdomains as tn
import train_domains as td
from test_generator import PROBLEMS, expect
from test_generator_heldout import HERE, md5

# Made since test_generator_newdomains.BEFORE was written.
BEFORE = {**tn.BEFORE,
          "capacity_report.md": "f2277e9e7b539d57f7fd245487ad9ccc",
          "domain_airline_baggage.py": "95878a12a09750fda514969ae3ec331b",
          "domain_club_membership.py": "959fad24d619aad65c45a9c1ba2c999d",
          "domain_library_lending.py": "866c61ca5f3153724a0dd782724a3e84",
          "examples_airline_baggage.txt": "ac56d089dcb27d2c2ba212e58054cf80",
          "examples_club_membership.txt": "9bb031fbf8fa553746863a06d0e2e963",
          "examples_library_lending.txt": "7cb3d2a251f114dee89cee8e36f68568",
          "facts_airline_baggage.json": "2479cb16b78c632b72eec3875477c436",
          "facts_airline_baggage.txt": "625f64b345e64659caa934756b1ad4dd",
          "facts_club_membership.json": "62dcd64fc218427a8c96e3a3fcae0cd9",
          "facts_club_membership.txt": "0c5738acdb7e7ba70922aaba0cc747f0",
          "facts_library_lending.json": "029aaea0685836494dfdee06c278a380",
          "facts_library_lending.txt": "ace2035d77b58b816a45f61fe2ced9d3",
          "spot_check_dev_airline_baggage_prompts.md": "9952e62aeed5e1592f796385649c3256",
          "spot_check_dev_airline_baggage_tasks.jsonl": "56d215f46a8756eaf8fbb225fbc8f481",
          "spot_check_train_club_membership_prompts.md": "b73f623b0abf1e7ceaf91e3c2fe6f097",
          "spot_check_train_club_membership_tasks.jsonl": "b2d058cd4e02b166ba16988022f2c596",
          "spot_check_train_library_lending_prompts.md": "5489aa38062f791755e745aa0c4323f2",
          "spot_check_train_library_lending_tasks.jsonl": "bc8366b47a5276160b807f5133756f3f",
          "tasks_A.txt": "2f722a731fd2a3db81aa6898360dad8b",
          "tasks_B.json": "e54d2e5372a56b88c828eceeb9752561",
          "tasks_dev_airline_baggage.jsonl": "46a1856a6b5771e3f0354ac0600df4ce",
          "tasks_dev_airline_baggage_report.md": "bad0c6c57e77ef616156dae27e01a70a",
          "tasks_trainsample_club_membership.jsonl": "fb3a94bc11defff58675b5a552dfff37",
          "tasks_trainsample_club_membership_report.md": "79cba592b6e7584a5019363191c402a4",
          "tasks_trainsample_library_lending.jsonl": "18f6d246aca9d6b4e1b7d2a07926e9e8",
          "tasks_trainsample_library_lending_report.md": "618ffe47d0626391a945b7bfab486e3c",
}
KEY = {"lab_safety": {**tg.KEY, "working_alone": tg.KEY["working_alone"] + "|working with (the person|someone else|them)"},
       **tn.KEY, "library_lending": {**tn.KEY["library_lending"], "reserved_by_other": "reserv"}}
SAFE = {"lab_safety": dict(in_fume_hood=True, eye_protection="splash_goggles", working_alone=False, after_hours=False, supervisor_approval=True,
                           container_opened=False, quantity_ml=0, training_months_ago=0, months_since_peroxide_test=0), **tn.SAFE}
CORES = min(4, os.cpu_count() or 1)


def everything(domain):
    return [t for p in gt.PARTS for t in gt.load(domain, p)]


# ================================================================ the files made before, the manifest and the wording
def test_files():
    print("=== 1. Nothing made before has changed ===")
    after = {n: md5(n) for n in BEFORE}
    for n in BEFORE:
        if n.endswith(".jsonl") and n.startswith("tasks_"):
            print(f"  {n}\n    before {BEFORE[n]}\n    after  {after[n]}")
    changed = [n for n in BEFORE if after[n] != BEFORE[n]]
    tasks = {n for n in BEFORE if n.startswith("tasks_") and n.endswith(".jsonl")}
    expect(not changed, f"{len(BEFORE)} files are byte for byte the same: all {len(tasks)} task files, their reports, the spot checks, the grader, the parser, "
                        f"the Z3 translation and all six domains {changed}")
    expect(tasks == {os.path.basename(p) for p in gt.saved_files()}, "the duplicate gate looks at exactly these task files")
    now = json.load(open(os.path.join(HERE, "train_manifest.json"), encoding="utf-8"))
    expect(now == gt.manifest() and len(now["files"]) == 12, f"train_manifest.json fits the 12 files: {now['total']} tasks")
    every = [t for d in gt.DOMAINS for t in everything(d)]
    old = [json.loads(l)["id"] for p in gt.saved_files() for l in open(p, encoding="utf-8")]
    expect(len({t["id"] for t in every} | set(old)) == len(every) + len(old), f"all {len(every) + len(old)} task ids in the project are different")
    mixed = [p for d in gt.DOMAINS for p in gt.PARTS if len({(t["domain"], t["split"]) for t in harness_load(gt.path(d, p))}) != 1]
    expect(not mixed, f"the harness loads every file {mixed}")


def harness_load(path):
    harness.load_tasks_file(path)                               # raises if the file mixes domains or splits
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def drawn(job):
    d, part, slot, i = job
    t = td.build(d, random.Random(f"wording/{job}"), part, slot, (4, 4))
    return d, re.sub(r"\d+", "0", t["amendment"]) if t else ""


def test_wording():
    print("\n=== 2. The wording, beyond the saved files ===")
    jobs = [(d, key[0], slots[i % len(slots)], i) for d in gt.DOMAINS for key, slots in gt.slots_of("after", d).items() for i in range(1500)]
    others = [(d, "main", k, i) for d in tn.WORDS for k in g.KIND_TYPE for i in range(300)] + [(d, "nochange", (f, 4), i) for d in tn.WORDS for f in gt.FORMS for i in range(60)]
    for d in tn.WORDS:
        if d != "lab_safety":
            dom = g.load_domain(d, "heldout_eval" if d in held.DOMAINS else tn.new.SPLITS[d])
            others += [(d, "easy", k, i) for k in easy.KINDS for i in range(100)] + [(d, "plain", s, i) for s in dict.fromkeys(dom.plain_slots) for i in range(40)]
    texts, earlier = collections.defaultdict(set), collections.defaultdict(set)
    with multiprocessing.Pool(CORES) as pool:
        for d, text in pool.imap_unordered(drawn, jobs, chunksize=50):
            texts[d].add(text)
        for d, text in pool.imap_unordered(tn.drawn, others, chunksize=50):
            earlier[d].add(text)
        counted = gt.count_patterns(pool)
    for d in tn.WORDS:
        earlier[d] |= {re.sub(r"\d+", "0", t["amendment"]) for t in tn.tasks_of(d)}
    for d in gt.DOMAINS:
        texts[d] |= {re.sub(r"\d+", "0", t["amendment"]) for t in everything(d)}
    runs, old = {d: tn.phrases(ts) for d, ts in texts.items()}, {d: tn.phrases(ts) for d, ts in earlier.items()}
    shared = {(d, o): sorted(runs[d] & (runs.get(o, set()) | old[o])) for d in runs for o in tn.WORDS if o != d}
    shared = {k: v for k, v in shared.items() if v}
    expect(not shared, f"in {sum(map(len, texts.values()))} different training amendments, none shares a run of 5 words with any of the other five domains {shared or ''}")
    found = {d: sorted({w for t in texts[d] for w in tn.other_words(d).findall(t)}) for d in gt.DOMAINS}
    expect(not any(found.values()), f"and none of them uses another domain's key words or fact names {found if any(found.values()) else ''}")
    low = {k: c["after"] for k, c in counted.items() if c["after"] < 60}
    expect(not low, f"every kind, easy kind and no-change form, and the plain slots, have 60 or more sentence patterns in every domain; the fewest is "
                    f"{min(c['after'] for c in counted.values())} {low or ''}")


def test_option():
    print("\n=== 3. The strict gate is an option for lab safety ===")
    jobs = [("lab_safety", "train", 5, k, i) for k in ("add_rule", "add_exception", "delete_rule") for i in range(25)]
    plain, strict, more = [g.candidate(j) for j in jobs], [g.candidate_strict(j) for j in jobs], 0
    same = all((a is None) == (b is None) and (a is None or a[0]["amendment"] == b[0]["amendment"] and set(a[1]) <= set(b[1])) for a, b in zip(plain, strict))
    more = sum(b[2].total() - a[2].total() for a, b in zip(plain, strict) if a)
    expect(same and more > 0, f"the strict gate sees the same candidates and rejects at least the same ones; it graded {more} more wrong answers over {sum(a is not None for a in plain)} candidates")


# ================================================================ one domain
def again(job):
    """Run a stored task through its gates once more, with other random wrong answers, and every unrelated true/false fact."""
    d, t = job
    dom = td.domain(d)
    if t["kind"] == "no_change":
        return t["id"], nc.run_gates(dom, {**t, "statement": "rule N1: " + t["spec"]["statement"]}, random.Random(78))[0], None
    fails = g.run_gates(dom, {**t, "wrong_everywhere": [], "wrong_partial": []}, random.Random(78))[0]
    trees = tg.parsed([t])[t["id"]]
    grade = lambda ls: check.grade_answer(*trees, "\n".join(ls), "A", lenient=False)["outcome"]
    slips = [label for label, ls in held.partial_answers(t) if grade(ls) != "fail"]
    return t["id"], fails, (grade(t["new"]), grade(t["old"]), slips)


def edit_check(job):
    d, t = job
    dom = td.domain(d)
    cn.FACTS = check.FACTS
    return cn.check_task(dom, t)


def opinion(job):
    d, ts, seed = job
    td.domain(d)
    th.SAFE[d] = SAFE[d]
    return th.second_opinion(ts, tg.parsed(ts), d, random.Random(seed))


def test_domain(d, quick):
    dom, foreign = td.domain(d), tn.other_words(d)
    parts = {p: gt.load(d, p) for p in gt.PARTS}
    tasks, same = [t for ts in parts.values() for t in ts], parts["nochange"]
    edits = [t for t in tasks if t["kind"] != "no_change"]

    print(f"\n=== {d}: 4. The files ===")
    print(f"  {len(tasks)} tasks: { {p: len(ts) for p, ts in parts.items()} }")
    expect(len(tasks) >= 990 and len(parts["main"]) == 250, "about 1,000 tasks, 250 of them main tasks")
    expect({t["split"] for t in tasks} == {"train"} and {t["domain"] for t in tasks} == {d}, "split is \"train\" and the domain is right everywhere")
    expect(all(t["seed"] == gt.SEED_OF[d][p] and t["variant"] == p for p, ts in parts.items() for t in ts), f"seeds: {gt.SEED_OF[d]}")
    expect(sorted(t["id"] for t in tasks) == [f"{gt.PREFIX[d]}{i:04d}" for i in range(1, len(tasks) + 1)], "the ids are numbered without gaps over the four files")
    kinds = collections.Counter(t["kind"] for t in parts["main"])
    expect(kinds == gt.plan(d, "main", 250), f"main: the planned mix, {dict(kinds)}")
    half = gt.half_share(d)
    expect(max(kinds[k] for k in half) <= 0.55 * min(n for k, n in kinds.items() if k not in half), f"the kinds that nearly always fail have about half the share: {', '.join(half)}")
    ez = collections.Counter(t["kind"] for t in parts["easy"])
    expect(set(ez) == set(easy.KINDS), f"easy: all 11 easy kinds, {dict(ez)}")
    expect(all(4 <= len(t["old"]) <= 8 for t in parts["main"]) and all(3 <= len(t["old"]) <= 8 for t in tasks), "4 to 8 rules in main tasks, 3 to 8 in all")
    order = [t["kind"] for t in parts["main"]]
    runs = sum(a == b for a, b in zip(order, order[1:]))
    expect(runs < 40, f"ids don't follow the kinds: {runs} of 249 neighbors in the main file are of one kind (about 18 by chance)")

    print(f"\n=== {d}: 5. Nothing is repeated ===")
    before = gt.saved(d)
    td.domain(d)
    text = {t["id"]: td.pattern(d, t["amendment"]) for t in tasks}
    for what, f in (("edit", gt.signature), ("rules", gt.rule_set), ("text", lambda t: text[t["id"]])):
        hits = [(t["id"], before[what][f(t)]) for t in tasks if f(t) in before[what]]
        expect(not hits, {"edit": "no task makes the same edit as a task saved before (444, samples, hand-written, worked examples), even ignoring numbers",
                          "rules": "no task has the same old rules as one saved before, even ignoring numbers",
                          "text": "no amendment is a near-duplicate of one in any saved file, dev and held-out files included"}[what] + f" {hits or ''}")
    expect(len({gt.signature(t) for t in tasks}) == len(tasks), "no two tasks of the four files make the same edit")
    expect(len({gt.rule_set(t) for t in tasks}) == len(tasks), "and no two have the same old rules")
    most = {p: max(collections.Counter(text[t["id"]] for t in ts).values()) for p, ts in parts.items()}
    expect(max(most.values()) <= gt.REPEAT_CAP and max(collections.Counter(text.values()).values()) <= gt.REPEAT_CAP,
           f"repeat cap: at most {gt.REPEAT_CAP} tasks share an amendment pattern, in each file and over all four {most}")

    print(f"\n=== {d}: 6. Every gate, again ===")
    with multiprocessing.Pool(CORES) as pool:
        got = pool.map(again, [(d, t) for t in tasks], chunksize=4)
        results = pool.map(edit_check, [(d, t) for t in same], chunksize=1)
        opinions = pool.map(opinion, [(d, edits[i::16], i) for i in range(16)], chunksize=1)
    fails = {i: f for i, f, _ in got if f}
    expect(not fails, f"all {len(tasks)} tasks pass all their gates with fresh random wrong answers {fails or ''}")
    expect(all(x[0] == "pass" for *_, x in got if x), "every reference answer passes the strict grader")
    expect(all(x[1] == "fail" for *_, x in got if x), f"the unchanged rules fail in all {len(edits)} tasks that ask for a change")
    slips = {i: x[2] for i, _, x in got if x and x[2]}
    expect(not slips, f"making the change only when some unrelated fact is true, or only when it is false, always fails {slips or ''}")

    print(f"\n=== {d}: 7. Second opinion on the logic ===")
    n, leaks, unseen, disagree = (sum((o[i] for o in opinions), [] if i else 0) for i in range(4))
    expect(not leaks, f"old and new rules never differ outside the scope ({n} random situations) {sorted(set(leaks))}")
    expect(len(unseen) <= 0.03 * len(edits), f"a real difference inside the scope was seen in {len(edits) - len(unseen)} of {len(edits)} (the solver proved it for all) {unseen}")
    expect(not disagree, f"the evaluator and the Z3 translation agree {sorted(set(disagree))}")

    print(f"\n=== {d}: 8. The English and the vocabulary ===")
    trees, tg.KEY = tg.parsed(tasks), KEY[d]
    bad = tg.english_problems(edits, trees)
    expect(not any(bad), f"changed numbers are stated, new facts are mentioned, sentences are tidy {bad if any(bad) else ''}")
    bad = [t["id"] for t in same for r in g.parse(["rule N1: " + t["spec"]["statement"]])
           if tg.bad_sentence(t["amendment"]) or set(re.findall(r"\d+", t["amendment"])) != set(re.findall(r"\d+", t["spec"]["statement"]))
           or not all(re.search(KEY[d][f], t["amendment"], re.I) for f in g.facts_in(r[1]) | g.facts_in(r[2]))]
    expect(not bad, f"each no-change sentence matches its statement's numbers and facts {bad}")
    odd = [t["id"] for t in tasks if re.search(r"\b1 (weeks|guests|titles|renewals|sign-ups|months)\b|\.\.|,,| ,|\b(\w+) \2\b|(?<=[a-z], )[A-Z](?!D)|\. [a-z]", t["amendment"])]
    expect(not odd, f"no doubled words, stray punctuation or capitals, or '1 weeks' {odd}")
    unclear = th.unclear_names(dom, tasks, trees)
    expect(not unclear, f"'the X rule for Y' always fits exactly one current rule {unclear}")
    found = {t["id"]: foreign.findall(s) for t in tasks for s in ["\n".join([t["amendment"], t["scope"], *t["old"], *t["new"]])] if foreign.search(s)}
    expect(not found, f"no key word or fact name of the other five domains in any amendment, rule or scope {found or ''}")
    loud = [t["id"] for t in parts["plain"] + same if re.search(r"\b(new (?!release)|now|rule(?! out|s out)|adds?|added|instead|policy|also|effective|change[sd]?\b)", t["amendment"], re.I)]
    expect(not loud, f"no plain or no-change sentence announces a change {loud}")

    print(f"\n=== {d}: 9. The no-change tasks ===")
    expect(all(t["new"] == t["old"] for t in same) and {gt.form_of(t) for t in same} == set(gt.FORMS), "every reference answer is the current rules exactly, and all four forms are there")
    changing, harmless = (sum((r[k] for r in results), collections.Counter()) for k in ("changing", "harmless"))
    expect(all(r["added"] == "pass" and r["added_same"] for r in results), f"adding the redundant statement as an extra rule passes in all {len(same)}")
    expect(not any(r["wrong"] for r in results), f"{sum(changing.values())} edits that change behavior all fail and {sum(harmless.values())} harmless ones all pass")

    print(f"\n=== {d}: 10. Prompts ===")
    shown, exbad, words = [], [], []
    for p in gt.PARTS:
        a, b = tg.prompt_problems(gt.path(d, p), parts[p])
        shown, exbad = shown + a, exbad + b
        words += [t["id"] for t in parts[p] if foreign.search(harness.build_prompt(t["id"], "A"))] if d != "lab_safety" else []
    expect(not shown and not exbad and not words, f"no prompt shows an answer or another domain's word, and no example is of the task's own kind {shown + exbad + words}")

    if quick:
        return
    print(f"\n=== {d}: 11. Made again ===")
    for workers in (1, 4):
        made, stats = gt.generate(d, workers)
        same_bytes = all("".join(json.dumps(t) + "\n" for t in made[p]) == open(gt.path(d, p), encoding="utf-8").read()
                         and gt.report(d, p, made[p], stats[p]) == open(gt.path(d, p, "_report.md"), encoding="utf-8").read() for p in gt.PARTS)
        expect(same_bytes, f"making the four files and their reports again with {workers} process{'es' * (workers > 1)} gives the same bytes")


def main():
    part = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "all"
    if part in ("files", "all"):
        test_files()
        test_wording()
        test_option()
    for d in gt.DOMAINS:
        if part in (d, "all"):
            test_domain(d, "--quick" in sys.argv)
    print(f"\n{'ALL TRAINING-SET CHECKS PASSED' if not PROBLEMS else str(len(PROBLEMS)) + ' PROBLEMS'}", flush=True)
    return 1 if PROBLEMS else 0


if __name__ == "__main__":
    sys.exit(main())
