"""Tests for the two extra training domains, the dev domain and their tasks.

Run:  python test_generator_newdomains.py      (several minutes; output saved in test_generator_newdomains_output.txt)
      add --part files, --part library_lending, --part club_membership or --part airline_baggage to run one part

  files    1. every task file, report, spot-check file and domain made before this job is byte for byte the same,
              and so are the grader, the parser and the Z3 translation
           2. the train, dev and held-out splits can't mix; thousands of drawn amendments share no wording across domains
  a domain 3. the domain loads, and shares no fact, number range, key word or run of 5 words with the other domains
           4. the task file: counts, ids, seed, split, no repeats, and the same bytes with 1 process and with 4
           5. every task passes every gate again, with fresh random wrong answers
           6. the logic, checked a second way: a small evaluator that shares no code with the grader or solver
           7. the English
           8. the no-change tasks: the redundant rule passes and edits that change behavior fail
           9. every easy kind, no-change form and plain sentence shape works in the domain
          10. prompts and spot-check files
"""
import collections, itertools, json, multiprocessing, os, random, re, sys, tempfile
import check, harness
import check_nochange as cn
import generator as g
import generator_easy as easy
import generator_heldout as held
import generator_newdomains as new
import generator_nochange as nc
import grade_results
import make_spot_check_newdomains as spot
import test_generator as tg
import test_generator_heldout as th
from test_generator import PROBLEMS, expect
from test_generator_heldout import HERE, md5, refused, write

# Every file that existed before this job, except the four edited ones: generator.py, generator_heldout.py, harness.py, README.md.
BEFORE = {
    "tasks_generated_lab_safety.jsonl": "3902a0bf61dd3b727534266678f6bc67",
    "tasks_generated_lab_safety_easy.jsonl": "1048f1a73d2130fad0107c10bd78e16d",
    "tasks_generated_lab_safety_nochange.jsonl": "1f42cbcbeef9e71a5c931bf4a1cc532b",
    "tasks_generated_lab_safety_plain.jsonl": "9618ba0bdbaa7f86e1d1af58ce68cdc2",
    "tasks_heldout_building_access.jsonl": "3432b3331eddc6b57085ef43036e1cf3",
    "tasks_heldout_building_access_easy.jsonl": "60bde58457dfae0e1410466326757954",
    "tasks_heldout_building_access_nochange.jsonl": "d4d26d35e42c03d4a595ee439de55f9c",
    "tasks_heldout_building_access_plain.jsonl": "68299c803b73cba6811a99b41b2b932d",
    "tasks_heldout_expense_policy.jsonl": "e0a5328ea9d8b8775f22b2fa0c71bb18",
    "tasks_heldout_expense_policy_easy.jsonl": "85adf6ed1876d31221754fdef19442a1",
    "tasks_heldout_expense_policy_nochange.jsonl": "3fa37bd9caf6979d358ec6287268d46c",
    "tasks_heldout_expense_policy_plain.jsonl": "e573115653dfc2742bf57345f7b8def0",
    "tasks_generated_lab_safety_easy_report.md": "8ec4991cae0a15b442b101ec0febf018",
    "tasks_generated_lab_safety_nochange_check_report.md": "3f5ba380bbde0e3df16a2436b124a4e5",
    "tasks_generated_lab_safety_nochange_report.md": "6f44753e7728348a2c44f533ab2fb71c",
    "tasks_generated_lab_safety_plain_report.md": "1dc9318d4b53e48c5344d7887c905d0a",
    "tasks_generated_lab_safety_report.md": "c66cf4f94b73181b84b92dc5b49ddd81",
    "tasks_heldout_building_access_easy_report.md": "0dc86cb874501235b5a8bbd2368328a4",
    "tasks_heldout_building_access_nochange_report.md": "36fc6e5062ae3296bd42aeb7dc0f6570",
    "tasks_heldout_building_access_plain_report.md": "018af7c8ece5d2612827300ecb50fa94",
    "tasks_heldout_building_access_report.md": "10b910a69f0bcb42aba0b53a40c191ad",
    "tasks_heldout_expense_policy_easy_report.md": "9d4d14a2453f57480a2b6da6de03f79b",
    "tasks_heldout_expense_policy_nochange_report.md": "cc0d46c4e85c35bc5dfcceac9231ff4d",
    "tasks_heldout_expense_policy_plain_report.md": "69fb504787925dcb938b5926ca7ab0e6",
    "tasks_heldout_expense_policy_report.md": "81806b43fbafaefc9819db2b4293e2c7",
    "spot_check_heldout_building_access_prompts.md": "75f4b1b746be556296205aeb5f880745",
    "spot_check_heldout_building_access_tasks.jsonl": "92299547f687ca6611888930374c7bea",
    "spot_check_heldout_expense_policy_prompts.md": "778e413f08135ea9133df4d222f207de",
    "spot_check_heldout_expense_policy_tasks.jsonl": "19fb548050454ba3dfcb5c9dd888ea48",
    "spot_check_prompts.md": "b3971d5d1b7dec171bb115cb62587672",
    "spot_check_tasks.jsonl": "c58d03b6502552f442698642d102bd52",
    "check.py": "d3d3fe5642af3508de91fc99365f1c6a",
    "notation_a.py": "039e88c54cb89dedc07f5d34cdf6d3aa",
    "to_z3.py": "5dec6e0436c2b1cdea5aa7b920d11e78",
    "domain_building_access.py": "037561c43c97ed87496ae57e9d46ea3c",
    "domain_expense_policy.py": "1a14788e2687543cd53e0d1cc968cff3",
    "domain_lab_safety.py": "7fffc446874a5bfc7133353132f566b5",
    "facts.json": "6a4e13644da2a513b9f90560c8fa4794",
    "facts_A.txt": "c0590353f01ec20cb5b6aa9760a774c0",
    "facts_building_access.json": "4a4e15ee6ca461bd8e3cfca8b611ba7f",
    "facts_building_access.txt": "e5daacd965c1fac05596adc14854b0b9",
    "facts_expense_policy.json": "961f1bd1c64ee4cf4ce504b5e43425fd",
    "facts_expense_policy.txt": "6f8697f09ab473073ecb8f6d7581d513",
    "examples_A.txt": "7288da7961be2f4af6995b4cdd345b28",
    "examples_B.json": "e650cbb5ad0016eea98c0a0050f90765",
    "examples_building_access.txt": "632f580d19c61659545bb43feacdd95b",
    "examples_expense_policy.txt": "17722c4dafabe344db0a346fca5d4fda",
}
SAFE = {"library_lending": dict(reserved_by_other=False, kept_in_reading_room=True, deposit_paid=True, owes_fines=False, reader_type="researcher",
                                pickup_method="counter", loan_weeks=0, renewals_used=0, titles_out=0),
        "club_membership": dict(waiver_signed=True, dues_settled=True, uses_pool=False, peak_session=False, membership_tier="gold",
                                booking_channel="app", guests_brought=0, class_signups=0, member_age=5),
        "airline_baggage": dict(fee_prepaid=True, name_tag_attached=True, overseas_route=False, connecting_flight=False, fare_class="business",
                                loyalty_status="elite", weight_kg=0, length_cm=0, bags_handed_in=1)}
KEY = {"library_lending": {"is_rare_edition": "rare edition", "is_new_release": "new release", "is_reference_work": "reference work",
                           "is_local_history": "local-history", "loan_weeks": "week", "reserved_by_other": "reserved",
                           "kept_in_reading_room": "reading room", "deposit_paid": "deposit", "owes_fines": "fines",
                           "reader_type": "researcher|junior", "pickup_method": "counter|mail", "renewals_used": "renew", "titles_out": "titles"},
       "club_membership": {"is_student": "student", "is_trial_member": "trial member", "is_squad_player": "squad player", "is_volunteer": "volunteer",
                           "guests_brought": "guest", "waiver_signed": "waiver", "dues_settled": "dues", "uses_pool": "pool|swim",
                           "peak_session": "peak", "membership_tier": "gold|bronze", "booking_channel": "app|phone", "class_signups": "sign", "member_age": "age|old"},
       "airline_baggage": {"is_oversized": "oversized", "is_fragile": "fragile", "is_motorized": "motorized", "is_soft_sided": "soft-sided",
                           "weight_kg": "kg", "fee_prepaid": "prepaid", "name_tag_attached": "name tag", "overseas_route": "overseas|domestic",
                           "connecting_flight": "connect|nonstop|changes planes", "fare_class": "fare", "loyalty_status": "elite",
                           "length_cm": "cm", "bags_handed_in": "bags"}}
# Each domain's own key words. None may show up in another domain's files.
WORDS = {"lab_safety": th.LAB_WORDS,
         "building_access": ("visitor", "contractor", "journalist", "courier", "job applicant", "escort", "badge", "host", "entrance", "camera",
                             "lockdown", "group", "background", "screening", r"minutes?\b", "building", "lobby"),
         "expense_policy": ("expense", "travel", "meal", "client", "equipment", "receipt", "manager", "cash", "weekend", "weekday", "vendor",
                            "claim", "company card", "purchase", r"nights?\b", r"trips?\b", "dollar", r"\$", "reimburs"),
         "library_lending": ("librar", "loan", "borrower", "renew", "titles", "reading room", "reserved", "fines", "deposit", "researcher",
                             "rare edition", "new release", "reference work", "local-history"),
         "club_membership": (r"clubs?\b", "member", "guest", "waiver", "dues", "pool", r"swims?\b", "peak", "bronze", "student", "volunteer",
                             "squad", "sign-up", r"tiers?\b"),
         "airline_baggage": ("airline", r"bags?\b", "baggage", "passenger", r"fares?\b", "elite", "oversized", "fragile", "motorized",
                             "soft-sided", "overseas", "nonstop", "flight", r"kg\b", r"cm\b", "name tag", "prepaid")}
FACT_FILES = {d: "facts.json" if d == "lab_safety" else f"facts_{d}.json" for d in WORDS}
OLD_TASKS = {"lab_safety": [f"tasks_generated_lab_safety{k}.jsonl" for k in th.LAB_PROMPTS],
             **{d: [os.path.basename(held.path(d, p)) for p in held.PARTS] for d in held.DOMAINS}}


def facts_of(d):
    return json.load(open(os.path.join(HERE, FACT_FILES[d]), encoding="utf-8"))


def other_words(d):
    """A pattern for the fact names and key words of every domain except d."""
    return re.compile("|".join(x for o in WORDS if o != d for x in [r"\b" + w if w[0].isalpha() else w for w in WORDS[o]] + list(facts_of(o))), re.I)


def tasks_of(d):
    return [t for n in OLD_TASKS.get(d) or [os.path.basename(new.path(d))] for t in tg.load(n)]


def phrases(texts, k=5):
    return {" ".join(w[i:i + k]) for s in texts for w in [re.findall(r"[\w'-]+", s.lower())] for i in range(len(w) - k + 1)}


# ================================================================ the files made before, and the splits
def test_files():
    print("=== 1. Nothing made before has changed ===")
    after = {n: md5(n) for n in BEFORE}
    for n in BEFORE:
        if n.endswith(".jsonl"):
            print(f"  {n}\n    before {BEFORE[n]}\n    after  {after[n]}")
    changed = [n for n in BEFORE if after[n] != BEFORE[n]]
    tasks = [n for n in BEFORE if n.startswith("tasks_") and n.endswith(".jsonl")]
    expect(not changed and len(tasks) == 12, f"{len(BEFORE)} files are byte for byte the same: all {len(tasks)} task files, their reports, the spot checks, "
                                             f"the grader, the parser, the Z3 translation and the three older domains {changed}")

    print("\n=== 2. Train, dev and held-out tasks can't mix ===")
    purposes = {"train": "train", "dev": "dev", "heldout": "heldout_eval"}
    splits = {"lab_safety": "train", **{d: "heldout" for d in held.DOMAINS}, **new.SPLITS}
    expect(set(splits) == set(g.DOMAINS), f"six domains are registered: {splits}")
    for d, s in splits.items():
        wrong = [p for p in purposes.values() if p != purposes[s] and not refused(g.load_domain, d, p)]
        expect(g.load_domain(d, purposes[s]).split == s and not wrong, f"{d} loads as {s} and is refused for the other two purposes {wrong}")
    expect(refused(g.load_domain, "lab_safety", "test"), "an unknown purpose is refused")
    expect(all(refused(g.generate, d, 15, 1, new.SPLITS[d]) for d in new.DOMAINS), "generator.py refuses to write lab-safety style tasks for a new domain")
    files = {d: tg.load(os.path.basename(new.path(d))) for d in new.DOMAINS}
    expect(all({(t["domain"], t["split"]) for t in ts} == {(d, new.SPLITS[d])} for d, ts in files.items()), "each new file holds one domain and one split")
    expect(all(("tasks_dev" in new.path(d)) == (s == "dev") for d, s in new.SPLITS.items()), "only the dev file has 'dev' in its name")
    every = [t for d in splits for t in tasks_of(d)]
    expect(len({t["id"] for t in every}) == len(every), f"all {len(every)} task ids in the project are different")
    one = {d: tasks_of(d)[0] for d in splits}
    folder = tempfile.mkdtemp()
    bad = [(a, b) for a, b in itertools.combinations(splits, 2) if not refused(harness.load_tasks_file, write(folder, "mixed.jsonl", [one[a], one[b]]))]
    expect(not bad, f"the harness refuses a file that mixes any two domains (all 15 pairs, which covers every pair of splits) {bad}")
    a, b = files["library_lending"][:2]
    expect(refused(harness.load_tasks_file, write(folder, "mixed.jsonl", [a, {**b, "split": "dev"}])), "the harness refuses one domain with two splits in a file")
    bad = [(d, s) for d in splits for s in ("train", "dev", "heldout", "test") if s != splits[d]
           and not refused(harness.load_tasks_file, write(folder, "wrong.jsonl", [{**one[d], "split": s}]))]
    expect(not bad, f"the harness refuses a file whose split is not its domain's own, or is unknown {bad}")
    bad = [d for d in new.DOMAINS if refused(harness.load_tasks_file, new.path(d))]
    expect(not bad, f"the harness loads all three new files, the dev one included {bad}")


def drawn(job):
    """One amendment, without the gates: (domain, its text with numbers masked)."""
    d, part, slot, i = job
    kept = g.run_gates, nc.run_gates, held.partial_answers
    g.run_gates, nc.run_gates, held.partial_answers = lambda *a: ({}, [], {}), lambda *a: ({}, [], {}), lambda t: []
    try:
        got = (nc if part == "nochange" else g).candidate((d, "train", 909, slot, i)) if d == "lab_safety" else \
            (held if d in held.DOMAINS else new).make((d, 909, part, slot, i))
    finally:
        g.run_gates, nc.run_gates, held.partial_answers = kept
    return d, re.sub(r"\d+", "0", got[0]["amendment"]) if got else ""


def test_wording():
    print("\n=== 2b. The wording, beyond the saved files ===")
    jobs = []
    for d in WORDS:
        jobs += [(d, "main", k, i) for k in g.KIND_TYPE for i in range(300)] + [(d, "nochange", (f, 4), i) for f in new.FORMS for i in range(60)]
        if d != "lab_safety":
            slots = dict.fromkeys(g.load_domain(d, "heldout_eval" if d in held.DOMAINS else new.SPLITS[d]).plain_slots)
            jobs += [(d, "easy", k, i) for k in easy.KINDS for i in range(100)] + [(d, "plain", s, i) for s in slots for i in range(40)]
    texts = collections.defaultdict(set)
    with multiprocessing.Pool(min(4, os.cpu_count() or 1)) as pool:
        for d, text in pool.imap_unordered(drawn, jobs, chunksize=50):
            texts[d].add(text)
    runs = {d: phrases(ts) for d, ts in texts.items()}
    shared = {(a, b): sorted(runs[a] & runs[b]) for a, b in itertools.combinations(WORDS, 2) if {a, b} & set(new.DOMAINS) and runs[a] & runs[b]}
    expect(not shared, f"in {sum(map(len, texts.values()))} different amendments drawn from all six domains, no new domain shares a run of 5 words with another {shared or ''}")
    found = {d: sorted({w for t in texts[d] for w in other_words(d).findall(t)}) for d in new.DOMAINS}
    expect(not any(found.values()), f"and none of them uses another domain's key words {found if any(found.values()) else ''}")


# ================================================================ one new domain
def again(job):
    """Run a stored task through its gates once more, with other random wrong answers."""
    d, t = job
    dom = g.load_domain(d, new.SPLITS[d])
    if t["kind"] == "no_change":
        return t["id"], nc.run_gates(dom, {**t, "statement": "rule N1: " + t["spec"]["statement"]}, random.Random(77))[0]
    return t["id"], g.run_gates(dom, {**t, "wrong_everywhere": [], "wrong_partial": []}, random.Random(77))[0]


def edit_check(job):
    d, t = job
    dom = g.load_domain(d, new.SPLITS[d])
    cn.FACTS = check.FACTS
    return cn.check_task(dom, t)


def slot_works(job):
    """Does a slot give a task that passes every gate within 60 draws?"""
    return job, any(got and not got[1] for got in (new.make((job[0], 424242, *job[1:], i)) for i in range(60)))


def test_domain(d):
    split = new.SPLITS[d]
    dom = g.load_domain(d, split)
    foreign, others = other_words(d), [o for o in WORDS if o != d]

    print(f"\n=== {d}: 3. The domain ===")
    mix = lambda facts: collections.Counter(s["type"] for s in facts.values())
    expect(mix(check.FACTS) == {"bool": 8, "int": 3, "enum": 2} and dom.split == split, f"13 facts: {dict(mix(check.FACTS))}, split {split}")
    expect(not any(set(check.FACTS) & set(facts_of(o)) for o in others), "no fact name is shared with any of the other five domains")
    ranges = lambda facts: {(s["min"], s["max"]) for s in facts.values() if s["type"] == "int"}
    expect(len(ranges(check.FACTS)) == 3 and not any(ranges(check.FACTS) & ranges(facts_of(o)) for o in others),
           f"three different number ranges, none shared with another domain: {sorted(ranges(check.FACTS))}")
    values = lambda facts: {v for s in facts.values() if s["type"] == "enum" for v in s["values"]}
    expect(not any(values(check.FACTS) & values(facts_of(o)) for o in others), "no enum value is shared with another domain")
    expect(len(harness.EXAMPLE_IDS) == 3, f"its own worked examples are in use: {', '.join(harness.EXAMPLE_IDS)}")
    bad = [e for e in harness.EXAMPLE_IDS for x in [harness.SOURCES_A[e]]
           if check.grade_answer(*tg.parsed([x])[e], "\n".join(x["new"]), "A", lenient=False)["outcome"] != "pass"]
    expect(not bad, f"each worked example's answer passes the strict grader {bad}")
    texts = {n: re.sub(r"(?m)^tier:.*", "", open(os.path.join(HERE, n), encoding="utf-8").read()) for n in (f"facts_{d}.txt", f"facts_{d}.json", f"examples_{d}.txt")}
    found = {n: sorted(set(foreign.findall(s))) for n, s in texts.items() if foreign.search(s)}
    expect(not found, f"no other domain's fact name or key word in its facts or worked examples {found or ''}")

    print(f"\n=== {d}: 4. The task file ===")
    tasks = tg.load(os.path.basename(new.path(d)))
    parts = {p: [t for t in tasks if t["variant"] == p] for p in new.PARTS}
    edits, same = [t for t in tasks if t["variant"] != "nochange"], parts["nochange"]
    wanted = new.plan(d)
    expect(len(tasks) == (100 if split == "dev" else 60) and {p: len(ts) for p, ts in parts.items() if ts} == {p: sum(w.values()) for p, w in wanted.items()},
           f"{len(tasks)} tasks: { {p: len(ts) for p, ts in parts.items() if ts} }")
    expect(collections.Counter(t["kind"] for t in parts["main"]) == wanted["main"] and set(wanted["main"]) == set(g.KIND_TYPE),
           f"main: {wanted['main']['add_rule']} of each of the 15 kinds")
    forms = collections.Counter(t["spec"]["form"] for t in same)
    expect(len(forms) == 4, f"no-change: all four forms {dict(forms)}")
    expect(all((t["domain"], t["split"], t["seed"]) == (d, split, new.SEEDS[d]) for t in tasks), f"every task says split={split} and seed {new.SEEDS[d]}")
    expect(all(3 <= len(t["old"]) <= 8 for t in tasks), f"3 to 8 rules per task: {dict(sorted(collections.Counter(len(t['old']) for t in tasks).items()))}")
    sigs = [g.task_signature(t) for t in edits]
    expect(len(set(sigs)) == len(sigs) and not set(sigs) & {g.task_signature(harness.SOURCES_A[e]) for e in harness.EXAMPLE_IDS},
           "no two tasks make the same edit, even ignoring numbers, and none repeats a worked example")
    expect(len({nc.signature(t) for t in same}) == len(same), "no two no-change tasks say the same thing about the same rule")
    saved, saved_report = (open(new.path(d, e), encoding="utf-8").read() for e in (".jsonl", "_report.md"))
    for workers in (1, 4):
        made, stats = new.generate(d, workers)
        expect("".join(json.dumps(t) + "\n" for t in made) == saved and new.report(d, made, stats) == saved_report,
               f"making the file and its report again with {workers} process{'es' * (workers > 1)} gives the same bytes")

    print(f"\n=== {d}: 5. Every gate, again ===")
    slots = [(d, "easy", k) for k in easy.KINDS] + [(d, "nochange", (f, 4)) for f in new.FORMS] + [(d, "plain", s) for s in dict.fromkeys(dom.plain_slots)]
    with multiprocessing.Pool(min(4, os.cpu_count() or 1)) as pool:
        fails = {i: f for i, f in pool.imap_unordered(again, [(d, t) for t in tasks], chunksize=4) if f}
        results = pool.map(edit_check, [(d, t) for t in same], chunksize=1)
        dead = [s for s, ok in pool.imap_unordered(slot_works, slots) if not ok]
    expect(not fails, f"all {len(tasks)} tasks pass all their gates with fresh random wrong answers {fails or ''}")
    trees = tg.parsed(tasks)
    grade = lambda t, ls: check.grade_answer(*trees[t["id"]], "\n".join(ls), "A", lenient=False)["outcome"]
    expect(all(grade(t, t["new"]) == "pass" for t in tasks), "every reference answer passes the strict grader")
    expect(all(grade(t, t["old"]) == "fail" for t in edits), f"the unchanged rules fail in all {len(edits)} tasks that ask for a change")
    slips = [(t["id"], label) for t in edits for label, ls in held.partial_answers(t) if grade(t, ls) != "fail"]
    expect(not slips, f"making the change only when some unrelated fact is true, or only when it is false, always fails (every unrelated true/false fact tried) {slips}")

    print(f"\n=== {d}: 6. Second opinion on the logic ===")
    th.SAFE[d] = SAFE[d]
    n, leaks, unseen, disagree = th.second_opinion(edits, trees, d, random.Random(5))
    expect(not leaks, f"old and new rules never differ outside the scope ({n} random situations) {sorted(set(leaks))}")
    expect(len(unseen) <= 4, f"a real difference inside the scope was seen in {len(edits) - len(unseen)} of {len(edits)} (the solver proved it for all) {unseen}")
    expect(not disagree, f"the evaluator and the Z3 translation agree {sorted(set(disagree))}")

    print(f"\n=== {d}: 7. The English ===")
    tg.KEY = KEY[d]
    bad = tg.english_problems(edits, trees)
    expect(not any(bad), f"changed numbers are stated, new facts are mentioned, sentences are tidy {bad if any(bad) else ''}")
    bad = [t["id"] for t in same for r in g.parse(["rule N1: " + t["spec"]["statement"]])
           if tg.bad_sentence(t["amendment"]) or set(re.findall(r"\d+", t["amendment"])) != set(re.findall(r"\d+", t["spec"]["statement"]))
           or not all(re.search(KEY[d][f], t["amendment"], re.I) for f in g.facts_in(r[1]) | g.facts_in(r[2]))]
    expect(not bad, f"each no-change sentence matches its statement's numbers and facts {bad}")
    odd = [t["id"] for t in tasks if re.search(r"\b1 (weeks|guests|bags|titles|renewals|sign-ups)\b|\.\.|,,| ,|\b(\w+) \2\b", t["amendment"])]
    expect(not odd, f"no doubled words, stray punctuation or '1 weeks' {odd}")
    unclear = th.unclear_names(dom, tasks, trees)
    expect(not unclear, f"'the X rule for Y' always fits exactly one current rule {unclear}")
    found = {t["id"]: foreign.findall(s) for t in tasks for s in ["\n".join([t["amendment"], t["scope"], *t["old"], *t["new"]])] if foreign.search(s)}
    expect(not found, f"no other domain's fact name or key word in any amendment, rule or scope {found or ''}")
    leaked = {o for o in others if re.search("|".join(list(facts_of(d))), "\n".join(json.dumps(t) for t in tasks_of(o)))}
    expect(not leaked, f"none of its fact names is in another domain's tasks {leaked or ''}")
    mine = phrases([t["amendment"] for t in tasks])
    shared = {o: sorted(mine & phrases([t["amendment"] for t in tasks_of(o)])) for o in others}
    expect(not any(shared.values()), f"no run of 5 words is shared with an amendment of any other domain { {o: s for o, s in shared.items() if s} or ''}")
    loud = [t["id"] for t in parts["plain"] + same if re.search(r"\b(new (?!release)|now|rule|adds?|added|instead|policy|also|effective|change[sd]?\b(?! planes))", t["amendment"], re.I)]
    expect(not loud, f"no plain or no-change sentence announces a change {loud}")

    print(f"\n=== {d}: 8. The no-change tasks ===")
    expect(all(t["new"] == t["old"] for t in same), "every reference answer is the current rules exactly")
    changing, harmless = (sum((r[k] for r in results), collections.Counter()) for k in ("changing", "harmless"))
    expect(all(r["added"] == "pass" and r["added_same"] for r in results), f"adding the redundant statement as an extra rule passes in all {len(same)}")
    expect(not any(r["wrong"] for r in results), f"{sum(changing.values())} edits that change behavior all fail and {sum(harmless.values())} harmless ones all pass")

    print(f"\n=== {d}: 9. Every kind works here ===")
    expect(not dead, f"all {len(easy.KINDS)} easy kinds, 4 no-change forms and {len(slots) - len(easy.KINDS) - 4} plain sentence slots give a task that passes every gate {dead}")

    print(f"\n=== {d}: 10. Prompts and spot-check files ===")
    shown, exbad = tg.prompt_problems(new.path(d), tasks)
    words = [t["id"] for t in tasks if foreign.search(harness.build_prompt(t["id"], "A"))]
    expect(not shown and not exbad and not words, f"no prompt shows an answer or another domain's word, and no example is of the task's own kind {shown + exbad + words}")
    b = [t["id"] for t in tasks[::5] if harness.grade_output(t["id"], "B", "<rules>" + json.dumps(harness.TASKS_B[t["id"]]["new"]) + "</rules>")["outcome"] != "pass"]
    expect(not b, f"reference answers also pass in Notation B (every 5th task) {b}")
    made = spot.files(d)
    stale = [n for n, s in made.items() if open(os.path.join(HERE, n), encoding="utf-8").read() != s]
    expect(not stale, f"the 3 spot-check files are up to date {stale}")
    prompts, answers, template = (list(made.values())[i] for i in range(3))
    chosen = [json.loads(l) for l in answers.splitlines()]
    expect(collections.Counter(t["kind"] for t in chosen) == {k: 1 for k in spot.KINDS} and all(t in parts["main"] for t in chosen),
           "12 tasks, one of each harder kind, copied unchanged from the task file")
    boxes = re.findall(r"## (\w+) A .*?\n\n````text\n(.*?)\n````", prompts, re.S)
    expect([i for i, _ in boxes] == [t["id"] for t in chosen] and not any(k in prompts for k in spot.KINDS)
           and not any(l in p.splitlines() for (_, p), t in zip(boxes, chosen) for l in t["new"] if l not in t["old"]),
           "the prompts file shows no answer and never names a task's kind")
    for i, t in enumerate(chosen):
        template = template.replace(f"=== {t['id']} A ===\n", f"=== {t['id']} A ===\n<rules>\n" + "\n".join(t["new" if i % 2 else "old"]) + "\n</rules>\n")
    folder = tempfile.mkdtemp()
    harness.load_tasks_file(write(folder, "spot.jsonl", chosen))
    with open(os.path.join(folder, "replies.txt"), "w", encoding="utf-8") as f:
        f.write(template)
    got = [harness.grade_output(r["task"], "A", r["output"])["outcome"] for r in grade_results.load(os.path.join(folder, "replies.txt"))]
    expect(got == ["fail", "pass"] * 6, "a filled-in replies file grades correctly: right answers pass, unchanged rules fail")


def main():
    part = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "all"
    if part in ("files", "all"):
        test_files()
        test_wording()
    for d in new.DOMAINS:
        if part in (d, "all"):
            test_domain(d)
    print(f"\n{'ALL NEW-DOMAIN CHECKS PASSED' if not PROBLEMS else str(len(PROBLEMS)) + ' PROBLEMS'}")
    return 1 if PROBLEMS else 0


if __name__ == "__main__":
    sys.exit(main())
