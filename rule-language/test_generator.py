"""Tests for the generators and the generated lab-safety tasks.

Run:  python test_generator.py            (about 2 minutes; output saved in test_generator_output.txt)
      python test_generator.py --full     also regenerates every task file (another minute or two) and compares byte for byte
      add --part original (sections 1 to 10) or --part new (11 to 15) to run one half

  1. the task file: size, mix, fields, no repeats, none like a hand-written task
  2. a second opinion on the logic: a small evaluator that shares no code with the grader or
     the solver runs every task's rules on random situations, with numbers at the edges
  3. the English: every number that changes is stated, every fact that matters is mentioned
  4. each gate really catches the fault it is there for (planted faults)
  5. each lenient format and each rewrite, graded on real tasks
  6. held-out domains can't be loaded for training
  7. same seed gives the same tasks, however many processes are used
  8. prompts: unchanged for the hand-written tasks; same template, no answer shown for generated ones
  9. run_local.py end to end on generated tasks, against a fake Ollama server
 10. the hand-written tasks put through the automatic gates (for information, not pass/fail)
 11. the original 300 tasks are untouched, and no new id or edit collides with them
 12. the easy tasks: the size limits they promise, the logic (second opinion) and the English
 13. the no-change tasks: the logic (second opinion), wrong and right answers, the English
 14. each no-change gate really catches the fault it is there for (planted faults)
 15. the spot-check files: the same tasks and prompts as the 4B run, and replies grade correctly
"""
import collections, contextlib, hashlib, http.server, io, json, os, random, re, sys, tempfile, threading, types
import check, harness, generator as g, generator_easy as easy, generator_nochange as nc, run_local, grade_results

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "tasks_generated_lab_safety.jsonl")
PROBLEMS = []


def expect(ok, label):
    print(f"  [{'ok' if ok else 'PROBLEM'}] {label}", flush=True)
    if not ok:
        PROBLEMS.append(label)


# ---------------------------------------------------------------- independent evaluator
WORDS = {"true": True, "false": False, "none": "none", "safety_glasses": "safety_glasses", "splash_goggles": "splash_goggles"}
FACTS = json.load(open(os.path.join(HERE, "facts.json")))


def compile_rules(rule_lines):
    parts = []
    for l in rule_lines:
        body = l.split(":", 1)[1].strip()
        if body.startswith("if "):
            a, b = body[3:].split(" then ")
            body = f"(not ({a})) or ({b})"
        parts.append(f"({body})")
    return compile(" and ".join(parts), "rules", "eval")


def situations(numbers, n, rng):
    out = []
    for _ in range(n):
        s = {}
        for f, spec in FACTS.items():
            if spec["type"] == "bool":
                s[f] = rng.random() < 0.5
            elif spec["type"] == "enum":
                s[f] = rng.choice(spec["values"])
            else:
                near = [x for v in numbers[f] for x in (v - 1, v, v + 1)] + [0, spec["max"]]
                s[f] = rng.choice(near)
        s.update(WORDS)
        out.append(s)
    return out


def numbers_of(ls):
    out = {f: set() for f in FACTS}
    for f, v in re.findall(r"(\w+) (?:<=|>=|<|>|==|!=) (\d+)", "\n".join(ls)):
        out[f].add(int(v))
    return out


def run(code, s):
    return bool(eval(code, {"__builtins__": {}}, s))


def second_opinion(tasks, trees):
    """Run every task's rules on random situations without the solver. Returns (situations tried, tasks that
    change something outside the scope, tasks where no change was seen, tasks where Z3's translation disagrees)."""
    rng, n, leaks, unseen, disagree = random.Random(5), 0, [], [], []
    for t in tasks:
        o, w, sc = compile_rules(t["old"]), compile_rules(t["new"]), compile_rules(["rule S: " + t["scope"]])
        so, sw, ss = (check.S.policy(trees[t["id"]][0]), check.S.policy(trees[t["id"]][1]), check.S.cond(trees[t["id"]][2]))
        changed = False
        # Half the situations keep most rules satisfied (safe values), so one broken rule can be seen.
        safe = dict(in_fume_hood=True, eye_protection="splash_goggles", working_alone=False, after_hours=False,
                    supervisor_approval=True, container_opened=False, training_months_ago=0,
                    months_since_peroxide_test=0, quantity_ml=0)
        sits = situations(numbers_of(t["old"] + t["new"] + ["rule S: " + t["scope"]]), 1500, rng)
        for i, s in enumerate(sits):
            if i % 2:
                for f in rng.sample(sorted(safe), rng.randint(3, 8)):
                    s[f] = safe[f]
            n += 1
            a, b, inside = run(o, s), run(w, s), run(sc, s)
            if a != b and not inside:
                leaks.append(t["id"])
            changed |= a != b and inside
            if i < 6:                                    # and does Z3's translation agree, fact by fact?
                sub = [(check.S.vars[f], check.S.enums[f][s[f]] if f in check.S.enums else
                        (check.z3.BoolVal(s[f]) if FACTS[f]["type"] == "bool" else check.z3.IntVal(s[f]))) for f in FACTS]
                z = [check.z3.is_true(check.z3.simplify(check.z3.substitute(x, *sub))) for x in (so, sw, ss)]
                if z != [a, b, inside]:
                    disagree.append(t["id"])
        if not changed:
            unseen.append(t["id"])
    return n, leaks, unseen, disagree


KEY = {"is_flammable": "flammable", "is_corrosive": "corrosive", "is_toxic": "toxic", "is_peroxide_former": "peroxide former",
       "quantity_ml": "mL|quantity", "in_fume_hood": "fume", "eye_protection": "goggles|eye", "working_alone": "alone",
       "after_hours": "hours", "supervisor_approval": "supervisor", "training_months_ago": "training",
       "container_opened": "opened|unopened", "months_since_peroxide_test": "test"}


def bad_sentence(s):
    return not s[0].isupper() or not s.endswith(".") or "_" in s or "{" in s or "  " in s or re.search(r"\b1 months|[<>=]", s)


def english_problems(tasks, trees):
    """Ids of tasks with a number not stated (or stated for no reason), a fact not mentioned, or an untidy sentence."""
    bad_num, bad_fact, bad_form = [], [], []
    for t in tasks:
        old, new, _ = trees[t["id"]]
        gone = [r for r in new if check.canon_rule(r) not in {check.canon_rule(x) for x in old}]
        lost = [r for r in old if check.canon_rule(r) not in {check.canon_rule(x) for x in new}]
        nums = lambda rs: set(re.findall(r"\d+", " ".join(check.canon_rule(r) for r in rs)))
        said = set(re.findall(r"\d+", t["amendment"]))
        if (nums(gone) - nums(lost)) - said or said - nums(gone) - nums(lost):
            bad_num.append(t["id"])
        facts = lambda rs: set().union(*[g.facts_in(r[1]) | g.facts_in(r[2]) for r in rs]) if rs else set()
        need = facts(gone) - facts(lost) if lost else facts(gone)
        if any(not re.search(KEY[f], t["amendment"], re.I) for f in need):
            bad_fact.append(t["id"])
        if bad_sentence(t["amendment"]):
            bad_form.append(t["id"])
    return bad_num, bad_fact, bad_form


def load(name):
    return [json.loads(l) for l in open(os.path.join(HERE, name), encoding="utf-8")]


def parsed(tasks):
    return {t["id"]: (g.parse(t["old"]), g.parse(t["new"]), check.A.parse_condition(t["scope"], check.FACTS)) for t in tasks}


def test_original():
    tasks = [json.loads(l) for l in open(PATH, encoding="utf-8")]
    by_kind = collections.Counter(t["kind"] for t in tasks)
    trees = {t["id"]: (g.parse(t["old"]), g.parse(t["new"]), check.A.parse_condition(t["scope"], check.FACTS)) for t in tasks}
    dom = g.load_domain("lab_safety", "train")

    print("=== 1. The task file ===")
    expect(len(tasks) == 300 and len({t["id"] for t in tasks}) == 300, "300 tasks with 300 different ids")
    expect(dict(by_kind) == g.targets(300), f"the mix is the planned one: {dict(collections.Counter(t['type'] for t in tasks))}")
    expect(all(4 <= len(t["old"]) <= 8 for t in tasks), "every task starts with 4 to 8 rules")
    sigs = [g.edit_signature(*trees[t["id"]][:2]) for t in tasks]
    expect(len(set(sigs)) == 300, "no two tasks make the same edit, even ignoring numbers")
    expect(not set(sigs) & set(g.handwritten_signatures()), "no task makes the same edit as T1-T8, H1-H3 or E1-E3")
    expect(len({t["amendment"] for t in tasks}) >= 295, f"{len({t['amendment'] for t in tasks})} different amendment sentences")
    passes = [check.grade_answer(*trees[t["id"]], "\n".join(t["new"]), "A", lenient=False)["outcome"] for t in tasks]
    expect(set(passes) == {"pass"}, "all 300 stored reference answers pass in strict mode")
    same = [check.grade_answer(*trees[t["id"]], "\n".join(t["old"]), "A", lenient=False)["outcome"] for t in tasks]
    expect(set(same) == {"fail"}, "all 300 unchanged rule sets fail")

    print("\n=== 2. Second opinion: independent evaluator on random situations ===")
    n, leaks, unseen, disagree = second_opinion(tasks, trees)
    expect(not leaks, f"old and new rules never differ outside the scope ({n} situations)")
    expect(len(unseen) <= 6, f"a real difference inside the scope was found by sampling in {300 - len(unseen)} of 300 tasks "
                             f"(the solver proved it for all; sampling can miss narrow ones: {unseen})")
    expect(not disagree, "evaluator and solver translation agree on 1800 task/situation pairs (old, new and scope)")

    print("\n=== 3. The English ===")
    bad_num, bad_fact, bad_form = english_problems(tasks, trees)
    expect(not bad_num, f"every new number is stated, and no number is stated that isn't in the edited rules {bad_num}")
    expect(not bad_fact, f"every fact the edit brings in is mentioned {bad_fact}")
    expect(not bad_form, f"sentences are clean: capital, full stop, no code words, no symbols {bad_form}")
    clash = []
    for t in tasks:
        seen = collections.defaultdict(list)
        for rid, cond, then in trees[t["id"]][0]:
            hz = frozenset(f for f in g.facts_in(cond) if f in dom.hazards)
            seen[re.sub(r"\d+", "N", check.canon(then))].append(hz)
        if t["kind"] != "priority_swap" and any(a & b or not a or not b for v in seen.values() for i, a in enumerate(v) for b in v[:i]):
            clash.append(t["id"])
    expect(not clash, f"rules with the same requirement always name different hazards, so 'the X rule for Y' fits one rule {clash}")

    print("\n=== 4. Planted faults: each gate catches its own ===")
    base = {"kind": "add_exception", "amendment": "x", "spec": {}, "wrong_everywhere": [], "wrong_partial": [],
            "old": ["rule R1: if is_toxic then in_fume_hood", "rule R2: training_months_ago <= 24",
                    "rule R3: if is_corrosive then eye_protection == splash_goggles", "rule R4: if after_hours then supervisor_approval"],
            "new": ["rule R1: if is_toxic and quantity_ml > 50 then in_fume_hood", "rule R2: training_months_ago <= 24",
                    "rule R3: if is_corrosive then eye_protection == splash_goggles", "rule R4: if after_hours then supervisor_approval"],
            "scope": "is_toxic and quantity_ml <= 50"}
    gates = lambda **kw: g.run_gates(dom, {**base, **kw}, random.Random(1))[0]
    expect(gates() == {}, "a sound task passes every gate")
    expect("reference" in gates(scope="is_toxic and quantity_ml <= 20"), "reference: catches an answer that changes something outside the scope")
    expect(gates(scope="is_toxic and not is_toxic").get("scope") == "scope is impossible", "scope: catches an impossible scope")
    expect(gates(scope="is_toxic or not is_toxic").get("scope") == "scope is everything", "scope: catches a scope that is everything")
    f = gates(new=base["old"])
    expect(f.get("scope", "").startswith("nothing changes") and "wrong_unchanged" in f, "scope, wrong_unchanged: catch an amendment that changes nothing")
    f = gates(new=base["old"] + ["rule R5: if is_corrosive then eye_protection == safety_glasses"], scope="is_corrosive")
    expect("no_dead_end" in f, "no_dead_end: catches rules that leave corrosive work impossible")
    expect("wrong_everywhere" in gates(wrong_everywhere=[("same meaning", base["new"])]), "wrong_everywhere: catches a 'wrong' answer that is in fact right")
    masked = base["old"] + ["rule R5: if is_toxic and not after_hours then in_fume_hood",
                            "rule R6: if is_toxic and not is_flammable then in_fume_hood",
                            "rule R7: if is_toxic and container_opened then in_fume_hood"]
    found = [g.run_gates(dom, {**base, "old": masked, "new": base["new"] + masked[4:]}, random.Random(i))[0] for i in range(12)]
    expect(any("wrong_partial" in f for f in found), "wrong_partial: its automatic split catches an exception mostly blocked by other rules")
    expect("wrong_partial" in gates(wrong_partial=[("same meaning", base["new"])]), "wrong_partial: catches a 'wrong' answer that is in fact right")
    f = gates(old=base["old"] + ["rule R5: if is_toxic and quantity_ml > 40 then in_fume_hood"],
              new=base["new"] + ["rule R5: if is_toxic and quantity_ml > 40 then in_fume_hood"])
    expect("wrong_off_by_one" in f, "wrong_off_by_one: catches a number hidden behind another rule")
    real = check.grade_answer
    try:
        check.grade_answer = lambda o, w, s, txt, n="A", lenient=True: (
            {"outcome": "fail"} if "not (not" in txt else real(o, w, s, txt, n, lenient=lenient))
        expect("right_rewrites" in gates(), "right_rewrites: catches a grader that rejects double negation")
        check.grade_answer = lambda o, w, s, txt, n="A", lenient=True: (
            {"outcome": "parse_error"} if "&&" in txt else real(o, w, s, txt, n, lenient=lenient))
        expect("right_formats" in gates(), "right_formats: catches a grader that rejects && and ||")
    finally:
        check.grade_answer = real
    ex = base["old"] + ["rule R5: if is_flammable and after_hours then quantity_ml <= 1000",
                        "rule R6: if is_corrosive and container_opened then in_fume_hood"]
    expect("worked_example" in gates(old=ex, new=base["new"] + ex[4:]), "worked_example: catches a task that overlaps with every example")
    a, b = g.parse(base["old"]), g.parse(base["new"])
    b2 = g.parse([l.replace("> 50", "> 10") for l in reversed(base["new"])])
    expect(g.edit_signature(a, b) == g.edit_signature(a[:2], b2[2:]) == g.edit_signature(
        g.parse(harness.TASKS_A["T2"]["old"]), g.parse(harness.TASKS_A["T2"]["new"])),
        "duplicate: other numbers, order and neighbouring rules still count as the same edit (this one is T2's)")

    print("\n=== 5. Rewrites and formats on real tasks (every 5th task) ===")
    names, wrong = collections.Counter(), []
    for t in tasks[::5]:
        old, new, scope = trees[t["id"]]
        for label, ls in g.rewrites(old, new, random.Random(3)):
            names[re.sub(r" by \w+$", "", label)] += 1
            if check.grade_answer(old, new, scope, "\n".join(ls), "A", lenient=False)["outcome"] != "pass":
                wrong.append((t["id"], label))
        for name in g.FORMATS:
            ls = "\n".join(g.format_variant(name, t["new"]))
            names[name] += 1
            if (check.grade_answer(old, new, scope, ls)["outcome"], check.grade_answer(old, new, scope, ls, lenient=False)["outcome"]) != ("pass", "parse_error"):
                wrong.append((t["id"], name))
    expect(not wrong, f"all pass: {dict(names)} {wrong}")

    print("\n=== 6. Held-out split ===")
    fake = types.ModuleType("fake_heldout")
    fake.DOMAIN = types.SimpleNamespace(split="heldout", facts_file=dom.facts_file)
    sys.modules["fake_heldout"] = fake
    g.DOMAINS["fake_heldout"] = "fake_heldout"

    def refused(*a):
        try:
            g.load_domain(*a)
            return False
        except ValueError:
            return True
    expect(refused("fake_heldout", "train"), "a held-out domain can't be loaded for training")
    expect(refused("lab_safety", "heldout_eval"), "the training domain can't be loaded as a held-out one")
    expect(not refused("fake_heldout", "heldout_eval") and refused("nope", "train"), "held-out evaluation loads it; unknown names are refused")
    del g.DOMAINS["fake_heldout"]
    expect({t["split"] for t in tasks} == {"train"}, "every generated task is marked split=train")

    print("\n=== 7. Reproducible ===")
    one, two = g.generate(count=15, seed=99, workers=1)[0], g.generate(count=15, seed=99, workers=4)[0]
    expect(one == two, "15 tasks made with 1 process and with 4 are identical")
    expect(g.generate(count=15, seed=100)[0] != one, "another seed gives other tasks")
    if "--full" in sys.argv:
        again = "".join(json.dumps(t) + "\n" for t in g.generate()[0])
        expect(again == open(PATH, encoding="utf-8").read(), "regenerating all 300 gives the same file, byte for byte")

    print("\n=== 8. Prompts ===")
    expect(harness.prompt_set_hash() == "794e1325", "prompts for the 11 hand-written tasks are unchanged (fingerprint 794e1325)")
    hand = {t: harness.TASKS_A[t] for t in harness.HANDWRITTEN_IDS}
    skeleton = harness.build_prompt("T1", "A").split("YOUR TASK")[0].split("WORKED EXAMPLE")[0]
    tail = harness.build_prompt("T1", "A").split("INSTRUCTIONS")[1]
    harness.load_tasks_file(PATH)
    leaked, shape, exbad = [], [], []
    for t in tasks:
        p = harness.build_prompt(t["id"], "A")
        if any(l.split(":", 1)[1] + "\n" in p for l in t["new"] if l not in t["old"]) or \
           any(w in p.lower() for w in ("scope", "z3", "grade", t["kind"])):
            leaked.append(t["id"])
        if not p.startswith(skeleton) or not p.endswith(tail) or t["amendment"] not in p:
            shape.append(t["id"])
        if harness.example_problems(t["id"], t["example"]):
            exbad.append(t["id"])
    expect(not leaked, f"no prompt shows a changed rule, the scope, the kind or anything about grading {leaked}")
    expect(not shape, "same facts, language and instructions text as the v2 prompts")
    expect(not exbad, "every worked example obeys the v2 overlap and different-kind rules")
    pb = [harness.grade_output(t["id"], "B", "<rules>" + json.dumps(harness.TASKS_B[t["id"]]["new"]) + "</rules>")["outcome"] for t in tasks[::10]]
    expect(set(pb) == {"pass"}, "the reference answers also pass in Notation B (every 10th task)")

    print("\n=== 9. run_local.py on generated tasks (fake Ollama server) ===")
    find = {t["amendment"] + "\n".join(t["old"]): t for t in tasks}

    class Fake(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            mine = body["messages"][0]["content"].split("YOUR TASK\nCurrent rules:\n")[1]
            old, rest = mine.split("\nAmendment: ")
            t = find[rest.split("\n")[0] + old]
            ls = t["new"] if body["options"]["seed"] == 1 else t["old"]           # sample 0 right, sample 1 wrong
            out = json.dumps({"message": {"content": "<rules>\n" + "\n".join(ls) + "\n</rules>"}, "eval_count": 1}).encode()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(out)

        def log_message(self, *a):
            pass
    srv = http.server.HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    out = os.path.join(tempfile.mkdtemp(), "gen.json")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        run_local.main(["fake", "--k", "2", "--notations", "A", "--tasks-file", PATH, "--per-kind", "2",
                        "--host", f"http://127.0.0.1:{srv.server_port}", "--out", out])
    srv.shutdown()
    d = json.load(open(out))
    kinds = collections.Counter(harness.TASKS_A[s["task"]]["kind"] for s in d["samples"])
    expect(len(d["samples"]) == 60 and set(kinds.values()) == {4}, "--per-kind 2 with k=2 runs 2 tasks of each of the 15 kinds, twice")
    got = [harness.grade_output(s["task"], "A", s["output"])["outcome"] for s in sorted(d["samples"], key=lambda s: s["sample"])]
    expect(got == ["pass"] * 30 + ["fail"] * 30, "right replies pass, unchanged replies fail")
    expect(buf.getvalue().count("| A | lenient | delete_rule | 2 | 4 | 0% | 50% |") == 1, "the report adds up pass rates by kind of change")
    expect(len(grade_results.load_json(out)) == 60, "grade_results.py reads the file back")

    print("\n=== 10. The hand-written tasks under the automatic gates (information only) ===")
    for tid, t in hand.items():
        f = g.run_gates(dom, {"kind": "add_rule", "old": t["old"], "new": t["new"], "scope": t["scope"],
                              "wrong_everywhere": [], "wrong_partial": []}, random.Random(2))[0]
        f.pop("worked_example", None)
        print(f"  {tid}: " + ("passes" if not f else "; ".join(f"{k} ({v})" for k, v in f.items())))


def prompt_problems(path, tasks):
    """Load a task file into the harness and check its prompts. Returns ids that show an answer, or whose worked example breaks a rule."""
    harness.load_tasks_file(path)
    shown, bad = [], []
    for t in tasks:
        p = harness.build_prompt(t["id"], "A")
        if any(l.split(":", 1)[1] + "\n" in p for l in t["new"] if l not in t["old"]) or \
           any(w in p.lower() for w in ("scope", "z3", "grade", t["kind"], "easy")) or t["amendment"] not in p:
            shown.append(t["id"])
        if harness.example_problems(t["id"], t["example"]):
            bad.append(t["id"])
    return shown, bad


def test_new():
    dom = g.load_domain("lab_safety", "train")
    names = {k: f"tasks_generated_lab_safety{k}.jsonl" for k in ("", "_easy", "_nochange")}
    orig, ez, same = (load(n) for n in names.values())
    trees, same_trees = parsed(ez), parsed(same)
    outcome = lambda tr, ls, **kw: check.grade_answer(*tr, "\n".join(ls), "A", **kw)["outcome"]

    print("\n=== 11. The original 300 are untouched, and nothing collides ===")
    md5 = hashlib.md5(open(PATH, "rb").read()).hexdigest()
    expect(md5 == "3902a0bf61dd3b727534266678f6bc67", "tasks_generated_lab_safety.jsonl is the exact file the 4B run used")
    ids = [t["id"] for t in orig + ez + same] + list(harness.HANDWRITTEN_IDS) + harness.EXAMPLE_IDS
    expect(len(ids) == len(set(ids)), f"all {len(ids)} ids are different (G, EZ, NC, and the hand-written T, H, E)")
    seen = {g.task_signature(t) for t in orig} | set(g.handwritten_signatures())
    sigs = [g.task_signature(t) for t in ez]
    expect(len(set(sigs)) == len(ez) and not set(sigs) & seen, "no easy task repeats an edit of the 300, the hand-written tasks or another easy task")
    sigs = [nc.signature(t) for t in same]
    expect(len(set(sigs)) == len(same) and nc.signature(nc.T8) not in sigs, "no two no-change tasks say the same thing about the same rule, and none repeats T8")
    if "--full" in sys.argv:
        for mod, k in ((easy, "_easy"), (nc, "_nochange")):
            again = "".join(json.dumps(t) + "\n" for t in mod.generate()[0])
            expect(again == open(os.path.join(HERE, names[k]), encoding="utf-8").read(), f"regenerating {names[k]} gives the same file, byte for byte")

    print("\n=== 12. The easy tasks ===")
    expect(collections.Counter(t["kind"] for t in ez) == {k: easy.PER_KIND for k in easy.KINDS} and {t["tier"] for t in ez} == {"easy"},
           f"{len(ez)} tasks, {easy.PER_KIND} of each of the {len(easy.KINDS)} hard kinds, all tier easy")
    expect(all(len(t["old"]) in (3, 4) for t in ez), "3 or 4 rules each")
    rule_facts = lambda r: len(g.facts_in(r[1]) | g.facts_in(r[2]))
    two_hazards = ("overlap_relaxation", "hazard_overrides_exemption", "cross_cutting_extension")
    expect(all(rule_facts(r) <= (4 if t["kind"] in two_hazards else 3) for t in ez for w in (0, 1) for r in trees[t["id"]][w]),
           "at most 3 facts per rule (4 in the kinds that need two hazards and an exemption)")
    expect(all(len(re.split(r" and | or ", t["scope"])) <= 2 for t in ez), "at most 2 conditions in the scope")
    expect(all(len(re.findall(r"\.(?: |$)", t["amendment"])) == 1 for t in ez), "one sentence per amendment")
    n_over = {t["id"]: len(easy.overlapping(dom, *trees[t["id"]][:2])) for t in ez}
    expect(all(n_over[t["id"]] == (t["kind"] != "two_coordinated_changes") for t in ez),
           "exactly 1 other rule overlaps the changed ones (0 for two_coordinated_changes)")
    n, leaks, unseen, disagree = second_opinion(ez, trees)
    expect(not leaks and not disagree, f"second opinion: old and new never differ outside the scope, and Z3's translation agrees ({n} situations)")
    expect(len(unseen) <= 2, f"second opinion: a real difference inside the scope found in {len(ez) - len(unseen)} of {len(ez)} {unseen}")
    expect(all(outcome(trees[t["id"]], t["new"], lenient=False) == "pass" and outcome(trees[t["id"]], t["old"], lenient=False) == "fail"
               for t in ez), "every reference answer passes in strict mode, and every unchanged rule set fails")
    bad = english_problems(ez, trees)
    expect(not any(bad), f"the English states every new number, mentions every new fact, and is tidy {bad if any(bad) else ''}")
    unclear = []
    for t in ez:
        old, new, _ = trees[t["id"]]
        keep = {check.canon_rule(r) for r in new}
        for r in [r for r in old if check.canon_rule(r) not in keep]:
            mine = g.facts_in(r[1]) & set(dom.hazards)
            for o in old:
                other = g.facts_in(o[1]) & set(dom.hazards)
                if o is not r and g.facts_in(o[2]) == g.facts_in(r[2]) and "eye_protection != none" not in g.rule_line(o) \
                        and t["kind"] != "priority_swap" and (mine & other or not mine or not other):
                    unclear.append(t["id"])
    expect(not unclear, f"the rule an amendment names is the only one that fits the name {unclear}")
    wide = []
    for t in ez:
        if t["kind"] == "cross_cutting_extension":
            if any(t["spec"]["from"] in l and l in t["new"] and t["spec"]["to"] not in l for l in t["old"]):
                wide.append(t["id"])
    expect(not wide, f"'every rule for X' is exactly the rules that change {wide}")
    refails = [t["id"] for t in ez[::4] if set(g.run_gates(dom, {**t, "wrong_everywhere": [], "wrong_partial": []}, random.Random(77))[0])]
    expect(not refails, f"every 4th task passes generator.py's gates again with fresh random wrong answers {refails}")
    shown, exbad = prompt_problems(os.path.join(HERE, names["_easy"]), ez)
    expect(not shown and not exbad, "prompts show no answer, and every worked example is allowed")

    print("\n=== 13. The no-change tasks ===")
    expect(len(same) == 30 and collections.Counter(len(t["old"]) for t in same) == {3: 8, 4: 8, 5: 7, 6: 7}, "30 tasks: 8 with 3 rules, 8 with 4, 7 with 5, 7 with 6")
    expect(all(t["new"] == t["old"] for t in same), "every reference answer is the old rules exactly")
    rng, n, broken, applied = random.Random(8), 0, [], []
    for t in same:
        ls = t["old"] + ["rule N1: " + t["spec"]["statement"]]
        o, st, sc = compile_rules(t["old"]), compile_rules(ls[-1:]), compile_rules(["rule S: " + t["scope"]])
        hit = 0
        for s in situations(numbers_of(ls), 4000, rng):
            n += 1
            if run(o, s):
                hit += run(sc, s)
                if not run(st, s):
                    broken.append(t["id"])
        if not hit:
            applied.append(t["id"])
    expect(not broken, f"second opinion: whenever the old rules hold, the amendment's statement holds too ({n} situations)")
    expect(len(applied) <= 3, f"second opinion: the case the amendment describes really comes up in {30 - len(applied)} of 30 {applied}")
    wrong_n, right_n, slips = collections.Counter(), collections.Counter(), []
    for t in same:
        task = {**t, "statement": "rule N1: " + t["spec"]["statement"]}
        tr = same_trees[t["id"]]
        for gate, answers in nc.wrong_answers(dom, task, random.Random(78)).items():
            for label, ls in answers:
                wrong_n[gate[6:]] += 1
                if outcome(tr, ls, lenient=False) != "fail":
                    slips.append((t["id"], label))
        for label, ls in g.rewrites(tr[0], tr[0], random.Random(79)) + [("statement added", t["old"] + [task["statement"]])]:
            right_n["rewrites"] += 1
            if outcome(tr, ls, lenient=False) != "pass":
                slips.append((t["id"], label))
        for name in g.FORMATS:
            right_n["formats"] += 1
            if outcome(tr, g.format_variant(name, t["new"])) != "pass":
                slips.append((t["id"], name))
    expect(not slips, f"wrong answers fail {dict(wrong_n)}, right ones pass {dict(right_n)} {slips}")
    KEYS = lambda f, s: re.search(KEY[f], s, re.I)
    bad = [t["id"] for t in same if bad_sentence(t["amendment"])
           or set(re.findall(r"\d+", t["amendment"])) != set(re.findall(r"\d+", t["spec"]["statement"]))
           or not all(KEYS(f, t["amendment"]) for r in g.parse(["rule N1: " + t["spec"]["statement"]]) for f in g.facts_in(r[1]) | g.facts_in(r[2]))
           or re.search(r"\b(now|only|new|no longer|instead|may)\b", t["amendment"].replace("may work", "").replace("may be done", ""), re.I)]
    expect(not bad, f"the English matches the statement's numbers and facts, and never says now, only, new or instead {bad}")
    shown, exbad = prompt_problems(os.path.join(HERE, names["_nochange"]), same)
    expect(not shown and not exbad, "prompts give nothing away, and every worked example is allowed")

    print("\n=== 14. Planted faults: each no-change gate catches its own ===")
    old = ["rule R1: if is_toxic then in_fume_hood", "rule R2: if is_flammable and after_hours then quantity_ml <= 1000",
           "rule R3: if is_corrosive and quantity_ml > 50 then eye_protection == splash_goggles"]
    base = {"old": old, "new": old, "scope": "is_toxic and after_hours", "statement": "rule N1: if is_toxic and after_hours then in_fume_hood",
            "spec": {"form": "narrower", "covered_by": "R1"}}

    def gates(extra=(), **kw):
        t = {**base, **kw}
        if extra:
            t["old"] = t["new"] = t["old"] + list(extra)
        return nc.run_gates(dom, t, random.Random(1))[0]
    expect(gates() == {}, "a sound task passes every gate")
    expect("reference" in gates(new=old[:2]), "reference: catches an answer that isn't the old rules exactly")
    expect("reference" in gates(new=old[::-1]), "reference: even reordering the stored answer is caught")
    f = gates(statement="rule N1: if is_corrosive then in_fume_hood", scope="is_corrosive")
    expect("implied" in f and "right_rewrites" in f, "implied: catches a statement the rules don't already cover")
    f = gates(statement="rule N1: if is_flammable and after_hours then quantity_ml <= 999", scope="is_flammable and after_hours", spec={"form": "restated", "covered_by": "R2"})
    expect("implied" in f, "implied: catches a limit that is 1 lower than the rule's")
    expect("true whatever" in gates(statement="rule N1: if is_toxic then in_fume_hood or not in_fume_hood", scope="is_toxic").get("statement", ""),
           "statement: catches one that is always true")
    f = gates(extra=["rule R4: if is_toxic then not after_hours"])
    expect("can't happen" in f.get("statement", ""), "statement: catches a case the rules already forbid")
    f = gates(extra=["rule R4: if is_flammable then eye_protection == safety_glasses", "rule R5: if is_flammable then eye_protection == splash_goggles"])
    expect("no_dead_end" in f, "no_dead_end: catches rules that leave flammable work impossible")
    f = gates(statement="rule N1: if is_flammable and after_hours then quantity_ml <= 1000", scope="is_flammable and after_hours",
              extra=["rule R4: if is_flammable then quantity_ml <= 500"], spec={"form": "restated", "covered_by": "R2"})
    expect("wrong_added_rule" in f, "wrong_added_rule: catches a tighter rule that would change nothing")
    expect("wrong_deleted_rule" in gates(extra=["rule R4: if is_toxic and container_opened then in_fume_hood"]), "wrong_deleted_rule: catches a rule that could be deleted unnoticed")
    expect("wrong_number" in gates(extra=["rule R4: if is_corrosive and quantity_ml > 40 then eye_protection == splash_goggles"]), "wrong_number: catches a number hidden behind another rule")
    expect(gates(old=(o := old[:1] + ["rule R2: if is_flammable then not after_hours", "rule R3: if is_corrosive then not working_alone"]), new=o).get("wrong_number") == "nothing to test",
           "wrong_number: catches rules with no number to change")
    expect("wrong_condition" in gates(extra=["rule R4: if is_flammable then quantity_ml <= 1000"]), "wrong_condition: catches a condition that could be dropped unnoticed")
    f = gates(extra=["rule R4: if is_toxic and not after_hours then in_fume_hood"])
    expect("wrong_replaced_rule" in f, "wrong_replaced_rule: catches a rule that could be narrowed to the statement unnoticed")
    real = check.grade_answer
    try:
        for gate, bad_text, out in (("right_rewrites", "not (not", "fail"), ("right_formats", "&&", "parse_error")):
            check.grade_answer = lambda o, w, s, txt, n="A", lenient=True: (
                {"outcome": out} if bad_text in txt else real(o, w, s, txt, n, lenient=lenient))
            expect(gate in gates(), f"{gate}: catches a grader that rejects '{bad_text}'")
    finally:
        check.grade_answer = real
    ex = ["rule R4: if is_flammable and after_hours then not container_opened", "rule R5: if is_corrosive and container_opened then in_fume_hood",
          "rule R6: training_months_ago <= 24"]
    print("  worked examples still allowed next to look-alike rules: " + str(nc.run_gates(dom, {**base, "old": old + ex, "new": old + ex}, random.Random(1))[1]))
    like_t8 = {"old": ["rule R1: training_months_ago <= 3", "rule R2: if is_corrosive then eye_protection == splash_goggles"],
               "spec": {"covered_by": "R2", "statement": "if is_corrosive then eye_protection != none"}}
    expect(nc.signature(like_t8) == nc.signature(nc.T8), "duplicate: T8 with other rules around it still counts as T8")

    print("\n=== 15. The spot-check files ===")
    import make_spot_check as spot
    lines = open(os.path.join(HERE, "spot_check_tasks.jsonl"), encoding="utf-8").read().splitlines(True)
    chosen = [json.loads(l) for l in lines]
    expect(set(lines) <= set(open(PATH, encoding="utf-8")) and len(chosen) == 12, "12 tasks, each line copied unchanged from the 300")
    kinds = collections.Counter(t["kind"] for t in chosen)
    expect(set(kinds) == set(easy.KINDS[:5]) and set(kinds.values()) <= {2, 3}, f"2 or 3 of each of the five 0% kinds: {dict(kinds)}")
    harness.load_tasks_file(os.path.join(HERE, "spot_check_tasks.jsonl"))
    runs = [s for s in json.load(open(spot.RESULTS, encoding="utf-8"))["samples"] if s["task"] in harness.TASK_IDS]
    graded = collections.Counter(harness.grade_output(s["task"], "A", s["output"])["outcome"] == "pass" for s in runs)
    expect(graded == {False: 96}, "all 96 of the 4B model's answers to them fail (8 per task)")
    md = open(os.path.join(HERE, "spot_check_prompts.md"), encoding="utf-8").read()
    boxes = re.findall(r"## (G\d+) A .*?\n\n````text\n(.*?)\n````", md, re.S)
    expect([b[0] for b in boxes] == harness.TASK_IDS and all(p == harness.build_prompt(i, "A").rstrip("\n") for i, p in boxes)
           and all(s["prompt_hash"] == harness.prompt_hash(s["task"], "A") for s in runs), "the pasted prompts are the ones the 4B model got")
    expect(not any(l in p.splitlines() for (_, p), t in zip(boxes, chosen) for l in t["new"] if l not in t["old"])
           and not any(k in md for k in kinds), "no prompt shows an answer, and the file never names a task's kind")
    filled = open(os.path.join(HERE, "results", "spot_check_replies_template.txt"), encoding="utf-8").read()
    for i, t in enumerate(chosen):
        filled = filled.replace(f"=== {t['id']} A ===\n", f"=== {t['id']} A ===\nSure:\n<rules>\n" + "\n".join(t["new" if i % 2 else "old"]) + "\n</rules>\n")
    tmp = os.path.join(tempfile.mkdtemp(), "replies.txt")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(filled)
    got = [harness.grade_output(r["task"], "A", r["output"])["outcome"] for r in grade_results.load(tmp)]
    expect(got == ["fail", "pass"] * 6, "a filled-in replies file is read, right answers pass and unchanged ones fail")


def main():
    part = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "all"
    if part in ("original", "all"):
        test_original()
    if part in ("new", "all"):
        test_new()
    print(f"\n{'ALL GENERATOR CHECKS PASSED' if not PROBLEMS else str(len(PROBLEMS)) + ' PROBLEMS'}")
    return 1 if PROBLEMS else 0


if __name__ == "__main__":
    sys.exit(main())
