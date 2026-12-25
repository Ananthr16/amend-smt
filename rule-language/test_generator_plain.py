"""Tests for generator_plain.py, its 15 tasks, and check_nochange.py.

Run:  python test_generator_plain.py     (about a minute; output saved in test_generator_plain_output.txt)
      add --part tasks or --part check to run one half

  1. the earlier task files, the spot-check files and the grader are untouched
  2. the plain tasks: ids, mix, wording, logic (second opinion), prompts, reproducible
  3. the no-change check: its own judge of "does this edit change behavior" is right, it catches a bad
     grader and a bad task, and it finds no mismatch in the 30 tasks
"""
import collections, hashlib, json, os, random, re, sys
import check, harness
import check_nochange as cn
import generator as g
import generator_plain as plain
import test_generator as tg
from test_generator import PROBLEMS, expect

HERE = os.path.dirname(os.path.abspath(__file__))
FROZEN = {"tasks_generated_lab_safety.jsonl": "3902a0bf61dd3b727534266678f6bc67",
          "tasks_generated_lab_safety_report.md": "c66cf4f94b73181b84b92dc5b49ddd81",
          "tasks_generated_lab_safety_easy.jsonl": "1048f1a73d2130fad0107c10bd78e16d",
          "tasks_generated_lab_safety_easy_report.md": "8ec4991cae0a15b442b101ec0febf018",
          "tasks_generated_lab_safety_nochange.jsonl": "1f42cbcbeef9e71a5c931bf4a1cc532b",
          "tasks_generated_lab_safety_nochange_report.md": "6f44753e7728348a2c44f533ab2fb71c",
          "spot_check_prompts.md": "b3971d5d1b7dec171bb115cb62587672",
          "spot_check_tasks.jsonl": "c58d03b6502552f442698642d102bd52",
          "check.py": "d3d3fe5642af3508de91fc99365f1c6a"}
PLAIN = "tasks_generated_lab_safety_plain.jsonl"


def test_tasks():
    print("=== 1. Nothing earlier has changed ===")
    changed = [n for n, h in FROZEN.items() if hashlib.md5(open(os.path.join(HERE, n), "rb").read()).hexdigest() != h]
    expect(not changed, f"the {len(FROZEN)} task, report, spot-check and grader files are byte for byte the same {changed}")

    print("\n=== 2. The plain add_rule tasks ===")
    orig, ez, same, tasks = (tg.load(f"tasks_generated_lab_safety{k}.jsonl") for k in ("", "_easy", "_nochange", "_plain"))
    trees = tg.parsed(tasks)
    ids = [t["id"] for t in orig + ez + same + tasks] + list(harness.HANDWRITTEN_IDS) + harness.EXAMPLE_IDS
    expect(len(tasks) == 15 and len(ids) == len(set(ids)), f"15 tasks (PL001 to PL015), and all {len(ids)} ids are different")
    size = collections.Counter(len(t["old"]) for t in tasks)
    expect(set(size) == {3, 4, 5, 6} and min(size.values()) >= 3, f"rule counts are mixed: {dict(sorted(size.items()))}")
    used = collections.Counter(t["example"] for t in tasks)
    expect(max(used.values()) - min(used.values()) <= 1 and "E3" not in used,
           f"worked examples are split evenly: {dict(sorted(used.items()))} (E3 is an add_rule example, so the worked-example gate rules it out)")
    sigs = [g.task_signature(t) for t in tasks]
    earlier = {g.task_signature(t) for t in orig + ez} | set(g.handwritten_signatures())
    expect(len(set(sigs)) == 15 and not set(sigs) & earlier, "no edit repeats another plain task, the 300, the easy tasks or the hand-written ones")
    loud = [t["id"] for t in tasks if re.search(r"\b(new|now|rule|added?|instead|policy|from now on|no longer|also|change[sd]?)\b", t["amendment"], re.I)]
    expect(not loud, f"no sentence announces a change {loud}")
    announced = [t for t in orig if t["kind"] == "add_rule" and re.match(r"New rule: |A new |From now on, ", t["amendment"])]
    expect(len(announced) == sum(t["kind"] == "add_rule" for t in orig) == 45, "for comparison: all 45 add_rule tasks in the 300 do announce it")
    twin = [t for t in tasks if t["spec"]["shape"] in ("must_when", "when_must")]
    shape = lambda s: re.fullmatch(r"When the chemical is [^,]+, [^,]+\.|[^,]+ when the chemical is [^,]+\.", s) and "unless" not in s and "both)" not in s
    expect(len(twin) == 6 and all(shape(t["amendment"]) for t in twin) and sum(bool(shape(t["amendment"])) for t in same) >= 28,
           "6 of them use the no-change tasks' own sentence shapes")
    expect(all(len(re.findall(r"\.(?: |$)", t["amendment"])) == 1 for t in tasks), "one sentence each")
    bad = tg.english_problems(tasks, trees)
    expect(not any(bad), f"the English states every number, mentions every fact, and is tidy {bad if any(bad) else ''}")
    n, leaks, unseen, disagree = tg.second_opinion(tasks, trees)
    expect(not leaks and not disagree and not unseen, f"second opinion: old and new differ in the scope and nowhere else ({n} situations)")
    grade = lambda t, ls: check.grade_answer(*trees[t["id"]], "\n".join(ls), "A", lenient=False)["outcome"]
    expect(all(grade(t, t["new"]) == "pass" and grade(t, t["old"]) == "fail" for t in tasks), "reference answers pass; unchanged rules fail")
    expect(all(t["new"][:-1] == t["old"] for t in tasks), "every reference answer is the old rules plus one new rule")
    dom, clash = g.load_domain("lab_safety", "train"), []
    for t in tasks:
        rules = trees[t["id"]][1]
        hz = lambda r: g.facts_in(r[1]) & set(dom.hazards)
        if any(g.facts_in(r[2]) == g.facts_in(rules[-1][2]) and "!= none" not in g.rule_line(r) and (not hz(r) or hz(r) & hz(rules[-1])) for r in rules[:-1]):
            clash.append(t["id"])
    expect(not clash, f"no current rule sets the same requirement for the same hazard, so the sentence can't be read as changing one {clash}")
    again = [t["id"] for t in tasks if set(g.run_gates(dom, {**t, "wrong_everywhere": [], "wrong_partial": []}, random.Random(77))[0])]
    expect(not again, f"every task passes the gates again with fresh random wrong answers {again}")
    made = "".join(json.dumps(t) + "\n" for t in plain.generate()[0])
    expect(made == open(os.path.join(HERE, PLAIN), encoding="utf-8").read(), "regenerating the file gives the same bytes")
    shown, exbad = tg.prompt_problems(os.path.join(HERE, PLAIN), tasks)
    expect(not shown and not exbad, "prompts show no answer, and every worked example is allowed")


def test_check():
    print("\n=== 3. The no-change check ===")
    dom = g.load_domain("lab_safety", "train")
    a = ["rule R1: if is_toxic then in_fume_hood", "rule R2: if is_corrosive then quantity_ml <= 500"]
    pairs = [("reordered", a[::-1], True), ("<= 500 written as < 501", [a[0], a[1].replace("<= 500", "< 501")], True),
             ("contrapositive", ["rule R1: if not in_fume_hood then not is_toxic", a[1]], True),
             ("limit 1 higher", [a[0], a[1].replace("500", "501")], False), ("rule missing", a[:1], False),
             ("differs only when three facts line up", a + ["rule R3: if after_hours and working_alone then not container_opened"], False)]
    wrong = [n for n, b, same in pairs if cn.Situations(a + b).same(a, b) != same]
    expect(not wrong, f"its judge of 'same behavior' gets {len(pairs)} known cases right {wrong}")
    tasks = [json.loads(l) for l in open(cn.TASKS, encoding="utf-8")]
    small = min(tasks, key=lambda t: len("".join(t["old"])))
    real = check.grade_answer
    try:
        check.grade_answer = lambda *x, **k: {"outcome": "pass"}
        r = cn.check_task(dom, small)
        expect(len(r["wrong"]) == sum(r["changing"].values()), "a grader that passes everything is caught on every behavior-changing edit")
        check.grade_answer = lambda *x, **k: {"outcome": "fail"}
        r = cn.check_task(dom, small)
        expect(r["added"] == "fail" and len(r["wrong"]) == 1 + sum(r["harmless"].values()), "a grader that fails everything is caught on the redundant rule and every harmless edit")
    finally:
        check.grade_answer = real
    fake = {**small, "spec": {**small["spec"], "statement": "if is_toxic then months_since_peroxide_test <= 1"}}
    expect(cn.check_task(dom, fake)["wrong"][:1] != [], "a task whose amendment is not redundant is caught")
    results = [cn.check_task(dom, t) for t in tasks]
    expect(all(r["added"] == "pass" and r["added_same"] for r in results), "adding the amendment as an extra rule passes in all 30 tasks")
    expect(not any(r["wrong"] for r in results), f"{sum(sum(r['changing'].values()) for r in results)} behavior-changing edits all fail, "
                                                 f"{sum(sum(r['harmless'].values()) for r in results)} harmless ones all pass")
    expect(all(set(r["changing"]) >= {"rule deleted", "number changed", "condition removed", "condition added", "rule added"} for r in results),
           "every task was tested with a deleted rule, a changed number, a removed and an added condition, and an added rule")
    expect(cn.report(tasks, results) == open(cn.REPORT, encoding="utf-8").read(), "the saved report matches this run")


def main():
    part = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "all"
    if part in ("tasks", "all"):
        test_tasks()
    if part in ("check", "all"):
        test_check()
    print(f"\n{'ALL PLAIN-TASK AND NO-CHANGE CHECKS PASSED' if not PROBLEMS else str(len(PROBLEMS)) + ' PROBLEMS'}")
    return 1 if PROBLEMS else 0


if __name__ == "__main__":
    sys.exit(main())
