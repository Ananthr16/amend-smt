"""Tests for the two held-out domains and their tasks.

Run:  python test_generator_heldout.py      (a few minutes; output saved in test_generator_heldout_output.txt)
      add --part lab, --part building_access or --part expense_policy to run one part

  lab      1. the lab-safety files, the grader, the parser and the Z3 translation are untouched, and making
              the 300 lab-safety tasks again gives the same bytes
           2. held-out tasks can't get into training files, and training tasks can't pass as held out
  a domain 3. the domain loads: its facts, its worked examples, no lab-safety words
           4. the task files: counts, ids, seeds, split, no repeats, and making them again gives the same bytes
           5. every task passes every gate again, with fresh random wrong answers
           6. the logic, checked a second way: a small evaluator that shares no code with the grader or solver
           7. the English
           8. the no-change tasks: the redundant rule passes and edits that change behavior fail
           9. prompts and spot-check files
"""
import collections, hashlib, json, multiprocessing, os, random, re, sys, tempfile
import check, harness
import check_nochange as cn
import generator as g
import generator_easy as easy
import generator_heldout as held
import generator_nochange as nc
import grade_results
import make_spot_check_heldout as spot
import test_generator as tg
from test_generator import PROBLEMS, expect

HERE = os.path.dirname(os.path.abspath(__file__))
LAB_TASKS = "tasks_generated_lab_safety.jsonl"
FROZEN = {LAB_TASKS: "3902a0bf61dd3b727534266678f6bc67",
          "tasks_generated_lab_safety_report.md": "c66cf4f94b73181b84b92dc5b49ddd81",
          "tasks_generated_lab_safety_easy.jsonl": "1048f1a73d2130fad0107c10bd78e16d",
          "tasks_generated_lab_safety_nochange.jsonl": "1f42cbcbeef9e71a5c931bf4a1cc532b",
          "tasks_generated_lab_safety_plain.jsonl": "9618ba0bdbaa7f86e1d1af58ce68cdc2",
          "spot_check_prompts.md": "b3971d5d1b7dec171bb115cb62587672",
          "check.py": "d3d3fe5642af3508de91fc99365f1c6a"}
FROZEN_STARTS = {"notation_a.py": "039e88c5", "to_z3.py": "5dec6e04", "domain_lab_safety.py": "7fffc446",
                 "spot_check_tasks.jsonl": "c58d03b6"}
LAB_PROMPTS = {"": "f0de7cee", "_easy": "bd18cc96", "_nochange": "206ac34c", "_plain": "b2777a53"}
COUNTS = {"main": 150, "easy": 30, "nochange": 20, "plain": 15}
# Lab-safety words that must not show up in a held-out file. The lab-safety fact names are added to these.
LAB_WORDS = ("flammable", "corrosive", "toxic", "peroxide", "former", "fume", "hood", "goggles", "splash", "glasses", "eye",
             "chemical", "hazard", "laborator", r"lab\b", "quantity", r"ml\b", "container", "opened", "unopened", "supervisor",
             "training", "trained", "months", "alone", "after hours", "after-hours", "normal hours", "the amount", "approval")
# Safe values: with these most rules hold, so a single broken rule shows up in the second opinion.
SAFE = {"building_access": dict(has_escort=True, badge_type="photo_badge", host_confirmed=True, side_entrance=False,
                                carrying_camera=False, lockdown_active=False, visit_minutes=0, days_since_screening=0, group_size=1),
        "expense_policy": dict(has_receipt=True, payment_method="company_card", manager_signoff=True, weekend_purchase=False,
                               split_claim=False, preferred_vendor=True, cost_dollars=0, days_since_purchase=0, nights_away=0)}
# What the English must contain when an edit brings in a fact.
KEY = {"building_access": {"is_contractor": "contractor", "is_journalist": "journalist", "is_courier": "courier",
                           "is_job_applicant": "job applicant", "visit_minutes": "minute", "has_escort": "escort", "badge_type": "badge",
                           "host_confirmed": "confirm", "side_entrance": "side.entrance", "carrying_camera": "camera",
                           "days_since_screening": "background.check", "lockdown_active": "lockdown", "group_size": "group"},
       "expense_policy": {"is_travel": "travel", "is_meal": "meal", "is_client": "client", "is_equipment": "equipment",
                          "cost_dollars": r"\$", "has_receipt": "receipt", "payment_method": "card|cash|payment",
                          "manager_signoff": "manager", "weekend_purchase": "weekend|weekday", "split_claim": "claim",
                          "preferred_vendor": "vendor", "days_since_purchase": "days", "nights_away": "night"}}


def md5(name):
    return hashlib.md5(open(os.path.join(HERE, name), "rb").read()).hexdigest()


def refused(f, *a, error=ValueError):
    try:
        f(*a)
        return False
    except error:
        return True


def write(folder, name, tasks):
    p = os.path.join(folder, name)
    with open(p, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(t) + "\n" for t in tasks)
    return p


# ================================================================ lab safety, and the split
def test_lab():
    print("=== 1. Lab safety is unchanged ===")
    changed = [n for n, h in {**FROZEN, **FROZEN_STARTS}.items() if not md5(n).startswith(h)]
    expect(not changed, f"{len(FROZEN) + len(FROZEN_STARTS)} files are byte for byte the same: the lab-safety tasks and domain, "
                        f"the grader, the parser and the Z3 translation {changed}")
    g.load_domain("building_access", "heldout_eval")                    # leave another domain in use first, on purpose
    tasks, stats = g.generate()
    made = "".join(json.dumps(t) + "\n" for t in tasks).encode()
    print(f"  committed {LAB_TASKS}: {FROZEN[LAB_TASKS]}\n  regenerated with the same seed:           {hashlib.md5(made).hexdigest()}")
    expect(hashlib.md5(made).hexdigest() == md5(LAB_TASKS) == FROZEN[LAB_TASKS],
           "making the 300 lab-safety tasks again gives the same file, byte for byte, even right after using a held-out domain")
    prints = {}
    for k in LAB_PROMPTS:
        harness.load_tasks_file(os.path.join(HERE, f"tasks_generated_lab_safety{k}.jsonl"))
        prints[k] = harness.prompt_set_hash()
    expect(prints == LAB_PROMPTS, f"every lab-safety prompt is the same as before (fingerprints {', '.join(prints.values())})")

    print("\n=== 2. Training and held-out tasks can't mix ===")
    expect(g.load_domain("lab_safety", "train").split == "train" and refused(g.load_domain, "lab_safety", "heldout_eval"),
           "lab safety is a training domain and can't be loaded as a held-out one")
    for d in held.DOMAINS:
        expect(g.load_domain(d, "heldout_eval").split == "heldout" and refused(g.load_domain, d, "train"),
               f"{d} is held out and can't be loaded for training")
        expect(refused(g.generate, d), f"generator.py refuses to make training tasks from {d}")
    train = [n for n in sorted(os.listdir(HERE)) if n.startswith("tasks_generated") and n.endswith(".jsonl")]
    out = [os.path.basename(held.path(d, p)) for d in held.DOMAINS for p in held.PARTS]
    found = [n for n in sorted(os.listdir(HERE)) if n.startswith("tasks_heldout") and n.endswith(".jsonl")]
    expect(sorted(out) == found and not any(n.startswith("tasks_generated") for n in out), "all 8 held-out files have 'heldout' in their names")
    expect(all((t["domain"], t["split"]) == ("lab_safety", "train") for n in train for t in tg.load(n)),
           f"the {len(train)} training files hold only lab-safety tasks marked split=train")
    held_facts = {f for d in held.DOMAINS for f in KEY[d]}
    expect(not any(f in open(os.path.join(HERE, n), encoding="utf-8").read() for n in train for f in held_facts), "no held-out fact name is in a training file")
    ids = [t["id"] for n in train + out for t in tg.load(n)]
    expect(len(ids) == len(set(ids)), f"all {len(ids)} task ids are different")
    folder = tempfile.mkdtemp()
    lab, one, two = tg.load(LAB_TASKS)[0], *(tg.load(os.path.basename(held.path(d, "main")))[0] for d in held.DOMAINS)
    for name, mixed in (("training + held-out", [lab, one]), ("two held-out domains", [one, two]), ("held-out marked train", [{**one, "split": "train"}])):
        expect(refused(harness.load_tasks_file, write(folder, "mixed.jsonl", mixed)), f"the harness refuses a file with {name} tasks")


# ================================================================ one held-out domain
def again(job):
    """Run a stored task through its gates once more, with other random wrong answers."""
    domain, t = job
    dom = g.load_domain(domain, "heldout_eval")
    if t["kind"] == "no_change":
        return t["id"], nc.run_gates(dom, {**t, "statement": "rule N1: " + t["spec"]["statement"]}, random.Random(77))[0]
    return t["id"], g.run_gates(dom, {**t, "wrong_everywhere": [], "wrong_partial": []}, random.Random(77))[0]


def edit_check(job):
    domain, t = job
    dom = g.load_domain(domain, "heldout_eval")
    cn.FACTS = check.FACTS
    return cn.check_task(dom, t)


def second_opinion(tasks, trees, domain, rng):
    """(situations, ids that differ outside the scope, ids where no difference was seen inside it, ids where Z3's translation disagrees)"""
    facts, safe, n, leaks, unseen, disagree = check.FACTS, SAFE[domain], 0, [], [], []
    words = {"true": True, "false": False, **{v: v for s in facts.values() if s["type"] == "enum" for v in s["values"]}}
    for t in tasks:
        ls = t["old"] + t["new"] + ["rule S: " + t["scope"]]
        o, w, sc = (tg.compile_rules(x) for x in (t["old"], t["new"], ls[-1:]))
        z3s = check.S.policy(trees[t["id"]][0]), check.S.policy(trees[t["id"]][1]), check.S.cond(trees[t["id"]][2])
        numbers = collections.defaultdict(set)
        for f, v in re.findall(r"(\w+) (?:<=|>=|<|>|==|!=) (\d+)", "\n".join(ls)):
            numbers[f] |= {int(v) - 1, int(v), int(v) + 1}
        near = {f: sorted(v for v in numbers[f] | {s["min"], s["max"]} if s["min"] <= v <= s["max"]) for f, s in facts.items() if s["type"] == "int"}
        changed = False
        for i in range(2000):
            s = {f: rng.random() < 0.5 if x["type"] == "bool" else rng.choice(x["values"] if x["type"] == "enum" else near[f]) for f, x in facts.items()}
            if i % 2:
                s.update({f: safe[f] for f in rng.sample(sorted(safe), rng.randint(3, 8))})
            n += 1
            a, b, inside = (tg.run(c, {**s, **words}) for c in (o, w, sc))
            if a != b and not inside:
                leaks.append(t["id"])
            changed |= a != b and inside
            if i < 6:
                sub = [(check.S.vars[f], check.S.enums[f][s[f]] if f in check.S.enums else
                        (check.z3.BoolVal(s[f]) if facts[f]["type"] == "bool" else check.z3.IntVal(s[f]))) for f in facts]
                if [check.z3.is_true(check.z3.simplify(check.z3.substitute(z, *sub))) for z in z3s] != [a, b, inside]:
                    disagree.append(t["id"])
        if not changed:
            unseen.append(t["id"])
    return n, leaks, unseen, disagree


def unclear_names(dom, tasks, trees):
    """Ids of tasks where two current rules ask for the same thing of the same category, so 'the X rule for Y' could be either."""
    out = []
    for t in tasks:
        seen = collections.defaultdict(list)
        for _, cond, then in trees[t["id"]][0]:
            seen[re.sub(r"\d+", "N", check.canon(then))].append(g.facts_in(cond) & set(dom.hazards))
        if t["kind"] != "priority_swap" and any(a & b or not a or not b for v in seen.values() for i, a in enumerate(v) for b in v[:i]):
            out.append(t["id"])
    return out


def test_domain(d):
    dom = g.load_domain(d, "heldout_eval")
    lab_facts = json.load(open(os.path.join(HERE, "facts.json"), encoding="utf-8"))
    lab_words = re.compile("|".join([r"\b" + w for w in LAB_WORDS] + list(lab_facts)), re.I)

    print(f"\n=== {d}: 3. The domain ===")
    types = lambda facts: collections.Counter(s["type"] for s in facts.values())
    expect(types(check.FACTS) == types(lab_facts), f"{len(check.FACTS)} facts, the same mix as lab safety: {dict(types(check.FACTS))}")
    expect(not set(check.FACTS) & set(lab_facts), "no fact name is shared with lab safety")
    ranges = lambda facts: {(s["min"], s["max"]) for s in facts.values() if s["type"] == "int"}
    expect(not ranges(check.FACTS) & ranges(lab_facts), f"no number range is shared with lab safety: {sorted(ranges(check.FACTS))}")
    expect(len(harness.EXAMPLE_IDS) == 3 and not set(harness.EXAMPLE_IDS) & {"E1", "E2", "E3"},
           f"its own worked examples are in use: {', '.join(harness.EXAMPLE_IDS)}")
    bad = [e for e in harness.EXAMPLE_IDS for x in [harness.SOURCES_A[e]]
           if check.grade_answer(*tg.parsed([x])[e], "\n".join(x["new"]), "A", lenient=False)["outcome"] != "pass"]
    expect(not bad, f"each worked example's answer passes the strict grader {bad}")
    texts = {n: open(os.path.join(HERE, n), encoding="utf-8").read() for n in
             (f"facts_{d}.txt", f"facts_{d}.json", f"examples_{d}.txt")}
    found = {n: sorted(set(lab_words.findall(s))) for n, s in texts.items() if lab_words.search(s)}
    expect(not found, f"no lab-safety word in its facts or worked examples {found or ''}")

    print(f"\n=== {d}: 4. The task files ===")
    files = {p: tg.load(os.path.basename(held.path(d, p))) for p in held.PARTS}
    every = [t for p in held.PARTS for t in files[p]]
    edits = files["main"] + files["easy"] + files["plain"]
    expect({p: len(ts) for p, ts in files.items()} == COUNTS, f"task counts: {COUNTS}")
    kinds = {p: collections.Counter(t["kind"] for t in ts) for p, ts in files.items()}
    expect(kinds["main"] == {k: 10 for k in g.KIND_TYPE}, "main: 10 of each of the 15 kinds")
    expect(kinds["easy"] == held.EASY and set(held.EASY) == set(easy.KINDS), f"easy: 2 or 3 of each of the {len(easy.KINDS)} harder kinds")
    forms = collections.Counter(t["spec"]["form"] for t in files["nochange"])
    expect(sorted(forms.values()) == [4, 5, 5, 6], f"no-change: all four forms {dict(forms)}")
    expect(kinds["plain"] == {"add_rule": 15}, "plain: 15 add_rule tasks")
    expect(all(3 <= len(t["old"]) <= 8 for t in every), f"3 to 8 rules per task: {dict(sorted(collections.Counter(len(t['old']) for t in every).items()))}")
    expect(all((t["domain"], t["split"], t["seed"]) == (d, "heldout", held.SEEDS[d][p]) for p, ts in files.items() for t in ts),
           f"every task says split=heldout and its seed: {held.SEEDS[d]}")
    sigs = [g.task_signature(t) for t in edits]
    expect(len(set(sigs)) == len(sigs) and not set(sigs) & {g.task_signature(harness.SOURCES_A[e]) for e in harness.EXAMPLE_IDS},
           "no two tasks make the same edit, even ignoring numbers, and none repeats a worked example")
    same = [nc.signature(t) for t in files["nochange"]]
    expect(len(set(same)) == len(same), "no two no-change tasks say the same thing about the same rule")
    folder, differ = tempfile.mkdtemp(), []
    for p in held.PARTS:
        tasks, stats = held.generate(d, p, folder)
        write(folder, os.path.basename(held.path(d, p)), tasks)
        differ += [p] * (open(held.path(d, p, folder=folder), "rb").read() != open(held.path(d, p), "rb").read())
        differ += [p + " report"] * (held.report(d, p, tasks, stats) != open(held.path(d, p, "_report.md"), encoding="utf-8").read())
    expect(not differ, f"making the 4 files and 4 reports again gives the same bytes {differ}")

    print(f"\n=== {d}: 5. Every gate, again ===")
    with multiprocessing.Pool(min(4, os.cpu_count() or 1)) as pool:
        fails = {i: f for i, f in pool.imap_unordered(again, [(d, t) for t in every], chunksize=4) if f}
        results = pool.map(edit_check, [(d, t) for t in files["nochange"]], chunksize=1)
    expect(not fails, f"all {len(every)} tasks pass all their gates with fresh random wrong answers {fails or ''}")
    trees = tg.parsed(every)
    grade = lambda t, ls: check.grade_answer(*trees[t["id"]], "\n".join(ls), "A", lenient=False)["outcome"]
    expect(all(grade(t, t["new"]) == "pass" for t in every), "every reference answer passes the strict grader")
    expect(all(grade(t, t["old"]) == "fail" for t in edits), f"the unchanged rules fail in all {len(edits)} tasks that ask for a change")

    slips = [(t["id"], label) for t in edits for label, ls in held.partial_answers(t) if grade(t, ls) != "fail"]
    expect(not slips, f"making the change only when some unrelated fact is true, or only when it is false, always fails {slips}")

    print(f"\n=== {d}: 6. Second opinion on the logic ===")
    n, leaks, unseen, disagree = second_opinion(edits, trees, d, random.Random(5))
    expect(not leaks, f"old and new rules never differ outside the scope ({n} random situations) {sorted(set(leaks))}")
    expect(len(unseen) <= 4, f"a real difference inside the scope was seen in {len(edits) - len(unseen)} of {len(edits)} (the solver proved it for all) {unseen}")
    expect(not disagree, f"the evaluator and the Z3 translation agree {sorted(set(disagree))}")

    print(f"\n=== {d}: 7. The English ===")
    tg.KEY = KEY[d]
    bad = tg.english_problems(edits, trees)
    expect(not any(bad), f"changed numbers are stated, new facts are mentioned, sentences are tidy {bad if any(bad) else ''}")
    bad = [t["id"] for t in files["nochange"] for r in g.parse(["rule N1: " + t["spec"]["statement"]])
           if tg.bad_sentence(t["amendment"]) or set(re.findall(r"\d+", t["amendment"])) != set(re.findall(r"\d+", t["spec"]["statement"]))
           or not all(re.search(KEY[d][f], t["amendment"], re.I) for f in g.facts_in(r[1]) | g.facts_in(r[2]))]
    expect(not bad, f"each no-change sentence matches its statement's numbers and facts {bad}")
    odd = [t["id"] for t in every if re.search(r"\b1 (days|nights|minutes|people)\b|\.\.|,,| ,|\b(\w+) \2\b", t["amendment"])]
    expect(not odd, f"no doubled words or stray punctuation {odd}")
    unclear = unclear_names(dom, every, trees)
    expect(not unclear, f"'the X rule for Y' always fits exactly one current rule {unclear}")
    found = [t["id"] for t in every if lab_words.search("\n".join([t["amendment"], t["scope"], *t["old"], *t["new"]]))]
    expect(not found, f"no lab-safety fact name or word in any amendment, rule or scope {found}")
    phrases = lambda ts, k=5: {" ".join(w[i:i + k]) for t in ts for w in [re.findall(r"[\w'-]+", t["amendment"].lower())] for i in range(len(w) - k + 1)}
    lab = [t for k in LAB_PROMPTS for t in tg.load(f"tasks_generated_lab_safety{k}.jsonl")]
    shared = phrases(lab) & phrases(every)
    expect(not shared, f"no run of 5 words from a lab-safety amendment appears in any amendment {sorted(shared)}")
    loud = [t["id"] for t in files["plain"] + files["nochange"] if re.search(r"\b(new|now|rule|adds?|added|instead|policy|also|effective|change[sd]?)\b", t["amendment"], re.I)]
    expect(not loud, f"no plain or no-change sentence announces a change {loud}")

    print(f"\n=== {d}: 8. The no-change tasks ===")
    expect(all(t["new"] == t["old"] for t in files["nochange"]), "every reference answer is the current rules exactly")
    changing, harmless = (sum((r[k] for r in results), collections.Counter()) for k in ("changing", "harmless"))
    expect(all(r["added"] == "pass" and r["added_same"] for r in results), "adding the redundant statement as an extra rule passes in all 20")
    expect(not any(r["wrong"] for r in results), f"{sum(changing.values())} edits that change behavior all fail and {sum(harmless.values())} harmless ones all pass")
    expect({"rule deleted", "number changed", "condition removed", "condition added", "rule added"} <= set(changing), f"behavior-changing edits by kind: {dict(changing)}")

    print(f"\n=== {d}: 9. Prompts and spot-check files ===")
    for p in held.PARTS:
        shown, exbad = tg.prompt_problems(held.path(d, p), files[p])
        words = [t["id"] for t in files[p] if lab_words.search(harness.build_prompt(t["id"], "A") + harness.build_prompt(t["id"], "B"))]
        expect(not shown and not exbad and not words, f"{p}: no prompt shows an answer or a lab-safety word, and no example is of the task's own kind {shown + exbad + words}")
        b = [t["id"] for t in files[p][::5] if harness.grade_output(t["id"], "B", "<rules>" + json.dumps(harness.TASKS_B[t["id"]]["new"]) + "</rules>")["outcome"] != "pass"]
        expect(not b, f"{p}: reference answers also pass in Notation B (every 5th task) {b}")
    made = spot.files(d)
    stale = [n for n, s in made.items() if open(os.path.join(HERE, n), encoding="utf-8").read() != s]
    expect(not stale, f"the 3 spot-check files are up to date {stale}")
    prompts, answers, template = (list(made.values())[i] for i in range(3))
    chosen = [json.loads(l) for l in answers.splitlines()]
    expect(collections.Counter(t["kind"] for t in chosen) == {k: 1 for k in spot.KINDS} and all(t in files["main"] for t in chosen),
           "12 tasks, one of each harder kind, copied unchanged from the main file")
    boxes = re.findall(r"## (\w+) A .*?\n\n````text\n(.*?)\n````", prompts, re.S)
    expect([i for i, _ in boxes] == [t["id"] for t in chosen] and not any(k in prompts for k in spot.KINDS)
           and not any(l in p.splitlines() for (_, p), t in zip(boxes, chosen) for l in t["new"] if l not in t["old"]),
           "the prompts file shows no answer and never names a task's kind")
    for i, t in enumerate(chosen):
        template = template.replace(f"=== {t['id']} A ===\n", f"=== {t['id']} A ===\n<rules>\n" + "\n".join(t["new" if i % 2 else "old"]) + "\n</rules>\n")
    harness.load_tasks_file(write(folder, "spot.jsonl", chosen))
    with open(os.path.join(folder, "replies.txt"), "w", encoding="utf-8") as f:
        f.write(template)
    got = [harness.grade_output(r["task"], "A", r["output"])["outcome"] for r in grade_results.load(os.path.join(folder, "replies.txt"))]
    expect(got == ["fail", "pass"] * 6, "a filled-in replies file grades correctly: right answers pass, unchanged rules fail")


def main():
    part = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "all"
    if part in ("lab", "all"):
        test_lab()
    for d in held.DOMAINS:
        if part in (d, "all"):
            test_domain(d)
    print(f"\n{'ALL HELD-OUT CHECKS PASSED' if not PROBLEMS else str(len(PROBLEMS)) + ' PROBLEMS'}")
    return 1 if PROBLEMS else 0


if __name__ == "__main__":
    sys.exit(main())
