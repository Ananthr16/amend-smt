"""Quick prototype checker for the example tasks.  Not the final grader.
Facts and their ranges are read from facts_A.txt (Notation A) and facts.json
(Notation B) and must match. Answers are compared by meaning; rule IDs and order
are never used (the "-x +y" diagnostic matches rules by content).

For every task it:
  1. parses the task in Notation A (tasks_A.txt) and Notation B (tasks_B.json)
     and proves the two versions mean exactly the same thing;
  2. sanity-checks the task itself (the amendment really changes something
     inside the scope, changes nothing outside it, and the new rules can be met);
  3. grades the hand-written correct answer, any other correct answers, and
     deliberately wrong answers with the two checks:
       IN  : inside the scope, the answer agrees with the intended new rules
       OUT : outside the scope, the answer agrees with the old rules
     and prints a counterexample situation when a check fails. Each answer is also
     converted to Notation B and must get the same verdict there;
  4. feeds malformed answers (deep nesting, huge "and" chains, null bytes, empty)
     to the grading function: each must score 0 as parse_error, never crash;
  5. confirms a solver that gives up yields "could_not_verify" (score 0), not a pass.

grade_answer() is the grading function: it never raises, and returns one of
pass (score 1) | fail | could_not_verify | parse_error (score 0). Every Z3 call
has a timeout of Z3_TIMEOUT_MS.

Run:  python check.py            (python check.py --write-b  regenerates tasks_B.json from tasks_A.txt;
                                  --write-examples-b regenerates examples_B.json from examples_A.txt)
It also checks the worked examples in examples_A.txt / examples_B.json the same way
(they are shown in prompts, not graded) and that they share no rule with any task.
"""
import json, os, re, sys, time
import z3
import notation_a as A
import notation_b as B
from to_z3 import Situation, to_json

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = A.parse_facts(open(os.path.join(HERE, "facts_A.txt")).read())   # Notation A declaration
FACTS_B = json.load(open(os.path.join(HERE, "facts.json")))            # Notation B declaration
S = Situation(FACTS)

Z3_TIMEOUT_MS = 5000      # per solver call; an answer that can't be verified in time scores 0
SLOWEST = {"ms": 0.0}     # slowest solver call seen in the current task (for the report)


# ---------- read tasks_A.txt (simple sectioned text) ----------
def load_tasks_a(path):
    tasks, cur, section = [], None, None
    for raw in open(path):
        line = raw.rstrip("\n")
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("task "):
            cur = {"id": s.split()[1], "old": [], "new": []}
            tasks.append(cur)
            section = None
        elif s in ("old:", "new:"):
            section = s[:-1]
        elif section and s.startswith("rule "):
            cur[section].append(s)
        else:
            key, _, val = s.partition(":")
            cur[key.strip()] = val.strip()
            section = None
    return tasks


# ---------- logic helpers ----------
def holds_everywhere(formula, timeout_ms=None):
    """Is formula true in every allowed situation?
    Returns ("proved", None), ("counterexample", situation) or ("unknown", None).
    "unknown" covers a solver timeout or Z3 giving up."""
    sol = z3.Solver()
    sol.set("timeout", Z3_TIMEOUT_MS if timeout_ms is None else timeout_ms)
    sol.add(S.domain, z3.Not(formula))
    t0 = time.perf_counter()
    res = sol.check()
    SLOWEST["ms"] = max(SLOWEST["ms"], (time.perf_counter() - t0) * 1000)
    if res == z3.unsat:
        return "proved", None
    if res == z3.sat:
        m = sol.model()
        return "counterexample", {f: m.eval(v, model_completion=True) for f, v in S.vars.items()}
    return "unknown", None


def always(formula):
    """For checks on our own task files: True only if proved."""
    return holds_everywhere(formula)[0] == "proved"


def show(cex):
    """Print a counterexample situation, leaving out facts that are false or 0."""
    parts = [f"{k}={v}" for k, v in cex.items() if str(v) not in ("False", "0")]
    return ", ".join(parts) + "  (all other facts false or 0)"


def grade_formulas(in_check, out_check, timeout_ms=None):
    """Run the two checks. Outcome is "pass", "fail" or "could_not_verify"."""
    r_in, cex_in = holds_everywhere(in_check, timeout_ms)
    r_out, cex_out = holds_everywhere(out_check, timeout_ms)
    if "unknown" in (r_in, r_out):
        outcome = "could_not_verify"
    elif r_in == "proved" and r_out == "proved":
        outcome = "pass"
    else:
        outcome = "fail"
    return {"outcome": outcome, "in": r_in, "out": r_out, "cex_in": cex_in, "cex_out": cex_out}


FENCE_OPEN_RE = re.compile(r"^```(rules|text|json)?[ \t]*$")
FENCE_CLOSE_RE = re.compile(r"^```[ \t]*$")


def strip_code_fence(text):
    """Variant 6 (decided 2026-12-22), both notations: if the answer's first line is a
    fence (``` or ```rules / ```text / ```json) AND its last line is a closing ```,
    drop exactly those two lines. A fence on one side only, or any other text, is left
    alone (and will then fail to parse)."""
    if not isinstance(text, str):
        return text
    lines = text.strip().split("\n")
    if len(lines) >= 3 and FENCE_OPEN_RE.match(lines[0].strip()) and FENCE_CLOSE_RE.match(lines[-1].strip()):
        return "\n".join(lines[1:-1])
    return text


def grade_answer(old, new, scope, answer_text, notation="A", lenient=True):
    """The grading function. Never raises. Score is 1 only for a verified pass.
    Outcomes: pass | fail | could_not_verify | parse_error.
    lenient=True first applies the accepted format variants: a code fence around
    the whole answer is removed (both notations), and for Notation A the five
    rewrites in notation_a.py. "normalized" in the result says whether any fired."""
    normalized = False
    try:
        if lenient:
            unfenced = strip_code_fence(answer_text)
            normalized = unfenced != answer_text
            answer_text = unfenced
        if notation == "A":
            normalized = normalized or (lenient and A.normalize(answer_text, FACTS) != answer_text)
            cand = A.parse_answer(answer_text, FACTS, lenient=lenient)
        else:
            cand = B.parse_answer(answer_text, FACTS)
        in_check = z3.Implies(S.cond(scope), S.policy(cand) == S.policy(new))
        out_check = z3.Implies(z3.Not(S.cond(scope)), S.policy(cand) == S.policy(old))
    except (A.ParseError, B.ParseError) as e:
        return {"outcome": "parse_error", "score": 0, "error": str(e), "normalized": normalized}
    except BaseException as e:            # translation trouble of any kind
        if isinstance(e, KeyboardInterrupt):
            raise
        return {"outcome": "parse_error", "score": 0, "error": f"could not translate ({type(e).__name__})"}
    try:
        r = grade_formulas(in_check, out_check)
    except BaseException as e:            # Z3 failure of any kind: never a pass
        if isinstance(e, KeyboardInterrupt):
            raise
        return {"outcome": "could_not_verify", "score": 0, "error": type(e).__name__}
    r["score"] = 1 if r["outcome"] == "pass" else 0
    r["cand"] = cand
    r["normalized"] = normalized
    return r


def canon(c):
    """Canonical text of a condition: order of and/or parts doesn't matter."""
    if c[0] in ("and", "or"):
        return c[0] + "(" + ",".join(sorted(canon(x) for x in c[1])) + ")"
    if c[0] == "not":
        return "not(" + canon(c[1]) + ")"
    return f"{c[1]}{c[2]}{c[3]}"


def canon_rule(r):
    """A rule's content as text, ignoring its ID and the order of and/or parts."""
    return ("" if r[1] is None else canon(r[1])) + "=>" + canon(r[2])


def content_diff(old, cand):
    """Rules matched by content, ignoring IDs and order. Returns (#removed, #added)."""
    key = lambda r: ("" if r[1] is None else canon(r[1])) + "=>" + canon(r[2])
    o, n = [key(r) for r in old], [key(r) for r in cand]
    return len([x for x in o if x not in n]), len([x for x in n if x not in o])


def patch(rule_lines, changes):
    if "__full__" in changes:
        return changes["__full__"]
    return _patch(rule_lines, changes)


def _patch(rule_lines, changes):
    """Start from a rule list (Notation A lines); replace or delete rules by id."""
    out = []
    for line in rule_lines:
        rid = line.split()[1].rstrip(":")
        if rid in changes:
            if changes[rid] is not None:
                out.append(changes[rid])
        else:
            out.append(line)
    out += [v for k, v in changes.items() if v and k not in {l.split()[1].rstrip(":") for l in rule_lines}]
    return out


# ---------- candidate answers (Notation A) ----------
HAZ = "(is_flammable or is_corrosive or is_toxic or is_peroxide_former)"

# Each entry: (label, expected verdict "pass"/"fail", changes applied to the correct new rules,
#              or a full list of Notation A rule lines under the key "__full__")
CANDIDATES = {
    "T1": [
        ("WRONG value: 4 months instead of 3", "fail",
         {"R4": "rule R4: if is_peroxide_former and container_opened then months_since_peroxide_test <= 4"}),
        ("WRONG outside scope: also applies 3 months to unopened containers", "fail",
         {"R4": "rule R4: if is_peroxide_former then months_since_peroxide_test <= 3"}),
        ("WRONG no-op: old rules returned unchanged", "fail",
         {"R4": "rule R4: if is_peroxide_former and container_opened then months_since_peroxide_test <= 6"}),
    ],
    "T2": [
        ("OTHER CORRECT: exception written as a separate 'or'", "pass",
         {"R3": "rule R3: if is_toxic then in_fume_hood or quantity_ml <= 10"}),
        ("WRONG boundary: exactly 10 mL still needs the hood", "fail",
         {"R3": "rule R3: if is_toxic and quantity_ml > 9 then in_fume_hood"}),
        ("WRONG outside scope: exception up to 100 mL", "fail",
         {"R3": "rule R3: if is_toxic and quantity_ml > 100 then in_fume_hood"}),
    ],
    "T3": [
        ("WRONG missed exception: small-quantity exception kept at 5 mL", "fail",
         {"R3": "rule R3: if is_corrosive and quantity_ml > 5 then eye_protection == splash_goggles"}),
        ("WRONG outside scope: also removed the toxic small-quantity exception", "fail",
         {"R4": "rule R4: if is_toxic then in_fume_hood"}),
    ],
    "T4": [
        ("OTHER CORRECT: same rules renumbered and in a different order", "pass",
         {"__full__": [
             f"rule A: if working_alone and {HAZ} then supervisor_approval",
             "rule B: if is_toxic and quantity_ml > 10 then in_fume_hood",
             "rule C: eye_protection != none",
             "rule D: training_months_ago <= 12",
             "rule E: if is_corrosive then eye_protection == splash_goggles"]}),
        ("WRONG too narrow: only toxic chemicals need approval", "fail",
         {"R5": "rule R5: if working_alone and is_toxic then supervisor_approval"}),
        ("WRONG outside scope: approval even with no hazardous chemical", "fail",
         {"R5": "rule R5: if working_alone then supervisor_approval"}),
    ],
    "T5": [
        ("WRONG value: raised the limit to 8000 mL instead of deleting", "fail",
         {"R4": "rule R4: if is_flammable and not in_fume_hood then quantity_ml <= 8000"}),
        ("WRONG rule deleted: removed the toxic fume-hood rule instead", "fail",
         {"R3": None, "R4": "rule R4: if is_flammable and not in_fume_hood then quantity_ml <= 4000"}),
    ],
    "T6": [
        ("OTHER CORRECT: delete R5 (R4 already demands approval for solo work)", "pass",
         {"R5": None}),
        ("WRONG inverted: forbids solo work exactly when approved", "fail",
         {"R5": "rule R5: if after_hours and is_toxic and supervisor_approval then not working_alone"}),
        ("WRONG outside scope: edited R4 instead, dropping the approval need after hours", "fail",
         {"R4": f"rule R4: if working_alone and {HAZ} and not after_hours then supervisor_approval", "R5": None}),
    ],
    "T7": [
        ("OTHER CORRECT: old flammable rules kept, separate copies added for peroxide formers", "pass",
         {"R3": "rule R3: if is_flammable and not in_fume_hood then quantity_ml <= 4000",
          "R5": "rule R5: if after_hours and is_flammable then not working_alone",
          "R6": "rule R6: if is_peroxide_former and not in_fume_hood then quantity_ml <= 4000",
          "R7": "rule R7: if after_hours and is_peroxide_former then not working_alone"}),
        ("WRONG shortcut: new rule 'peroxide formers must be flammable' (forbids non-flammable ones)", "fail",
         {"R3": "rule R3: if is_flammable and not in_fume_hood then quantity_ml <= 4000",
          "R5": "rule R5: if after_hours and is_flammable then not working_alone",
          "R6": "rule R6: if is_peroxide_former then is_flammable"}),
        ("WRONG missed rule: only the bench-limit rule updated", "fail",
         {"R5": "rule R5: if after_hours and is_flammable then not working_alone"}),
        ("WRONG dropped rule: peroxide test rule deleted as 'now covered'", "fail",
         {"R4": None}),
    ],
    "T8": [
        ("OTHER CORRECT: adds a rule that is already implied (harmless)", "pass",
         {"R6": "rule R6: if is_corrosive then eye_protection != none"}),
        ("WRONG weakened: goggles rule replaced by 'any eye protection'", "fail",
         {"R3": "rule R3: if is_corrosive then eye_protection != none"}),
        ("WRONG over-edit: corrosives now require safety glasses", "fail",
         {"R3": "rule R3: if is_corrosive then eye_protection == safety_glasses"}),
    ],
    "H1": [
        ("OTHER CORRECT: separate rule for the toxic+peroxide case", "pass",
         {"R9": "rule R9: if is_toxic and is_peroxide_former then in_fume_hood"}),
        ("WRONG reversed: exception now applies only to peroxide formers", "fail",
         {"R4": "rule R4: if is_toxic and quantity_ml > 10 and not is_peroxide_former then in_fume_hood"}),
        ("WRONG outside scope: small-quantity exception dropped for all toxics", "fail",
         {"R4": "rule R4: if is_toxic then in_fume_hood"}),
    ],
    "H2": [
        ("WRONG half done: only the 24-month change", "fail",
         {"R9": None}),
        ("WRONG outside scope: 6-month rule applied to everyone working alone", "fail",
         {"R9": "rule R9: if working_alone then training_months_ago <= 6"}),
        ("WRONG value: 6-month rule written as < 6", "fail",
         {"R9": "rule R9: if working_alone and after_hours then training_months_ago < 6"}),
    ],
    "H3": [
        ("WRONG overlap trap: toxic+corrosive in a hood also let off", "fail",
         {"R8": "rule R8: if after_hours and (is_toxic or is_corrosive) and not (is_corrosive and in_fume_hood) then not working_alone"}),
        ("WRONG outside scope: anything in a hood let off, toxic included", "fail",
         {"R8": "rule R8: if after_hours and (is_toxic or is_corrosive) and not in_fume_hood then not working_alone"}),
        ("WRONG interaction: also dropped supervisor approval for that case", "fail",
         {"R8": "rule R8: if after_hours and (is_toxic or (is_corrosive and not in_fume_hood)) then not working_alone",
          "R7": f"rule R7: if working_alone and {HAZ} and not (after_hours and is_corrosive and in_fume_hood) then supervisor_approval"}),
    ],
}


def main():
    print("Facts and allowed ranges (from facts_A.txt):")
    for f, spec in FACTS.items():
        rng = {"bool": "true/false", "int": f"{spec.get('min')}..{spec.get('max')}",
               "enum": " | ".join(spec.get("values", []))}[spec["type"]]
        print(f"  {f}: {rng}")
    facts_same = FACTS == FACTS_B
    print(f"Fact declarations in Notation A and Notation B identical: {facts_same}\n")
    bad = 0 if facts_same else 1

    tasks_a = load_tasks_a(os.path.join(HERE, "tasks_A.txt"))
    parsed = {}
    for t in tasks_a:
        parsed[t["id"]] = {
            "tier": t["tier"], "kind": t["kind"], "amendment": t["amendment"],
            "expect_change": t.get("expect_change", "yes") == "yes",
            "scope": A.parse_condition(t["scope"], FACTS),
            "old": A.parse_rules("\n".join(t["old"]), FACTS),
            "new": A.parse_rules("\n".join(t["new"]), FACTS),
            "new_lines": t["new"],
        }

    b_path = os.path.join(HERE, "tasks_B.json")
    if "--write-b" in sys.argv:
        def rules_json(rules):
            out = []
            for rid, cond, then in rules:
                r = {"id": rid}
                if cond is not None:
                    r["if"] = to_json(cond)
                r["then"] = to_json(then)
                out.append(r)
            return out
        doc = [{"id": tid, "tier": p["tier"], "kind": p["kind"], "amendment": p["amendment"],
                "expect_change": p["expect_change"], "scope": to_json(p["scope"]),
                "old": rules_json(p["old"]), "new": rules_json(p["new"])}
               for tid, p in parsed.items()]
        json.dump(doc, open(b_path, "w"), indent=2)
        print("wrote tasks_B.json\n")

    tasks_b = {t["id"]: t for t in json.load(open(b_path))}
    total = 0
    timing = {}
    for tid, p in parsed.items():
        SLOWEST["ms"] = 0.0
        print(f"=== {tid} [{p['tier']}] ({p['kind']}) ===")
        print(f"amendment: {p['amendment']}")
        tb = tasks_b[tid]
        same = all(always(S.policy(p[k]) == S.policy(B.parse_rules(tb[k], FACTS_B))) for k in ("old", "new"))
        same &= always(S.cond(p["scope"]) == S.cond(B.parse_condition(tb["scope"], FACTS_B)))
        print(f"  Notation A and B mean the same thing (old, new, scope): {same}")

        sc, po, pn = S.cond(p["scope"]), S.policy(p["old"]), S.policy(p["new"])
        changes_inside = holds_everywhere(z3.Implies(sc, po == pn))[0] == "counterexample"
        same_outside = always(z3.Implies(z3.Not(sc), po == pn))
        satisfiable = holds_everywhere(z3.Not(pn))[0] == "counterexample"
        print(f"  task sanity: new differs from old inside scope={changes_inside} "
              f"(expected {p['expect_change']}), new identical to old outside scope={same_outside}, "
              f"new rules can be met={satisfiable}")
        bad += not (same and changes_inside == p["expect_change"] and same_outside and satisfiable)

        cands = [("CORRECT: intended new rules", "pass", {})] + CANDIDATES.get(tid, [])
        for label, expect, changes in cands:
            text_a = "\n".join(patch(p["new_lines"], changes))
            r = grade_answer(p["old"], p["new"], p["scope"], text_a, "A")
            # the same answer written in Notation B must get the same verdict
            text_b = json.dumps([dict([("id", rid)] + ([("if", to_json(c))] if c else []) + [("then", to_json(t))])
                                 for rid, c, t in r["cand"]]) if "cand" in r else "[]"
            r_b = grade_answer(p["old"], p["new"], p["scope"], text_b, "B")
            verdict = r["outcome"]
            rem, add = content_diff(p["old"], r["cand"]) if "cand" in r else ("?", "?")
            flag = "as expected" if verdict == expect and r_b["outcome"] == verdict else "UNEXPECTED"
            total += 1
            bad += flag != "as expected"
            print(f"  [{verdict.upper()}] {label}  -> IN={r.get('in')} OUT={r.get('out')} "
                  f"B-verdict={r_b['outcome']} (rules vs old, by content: -{rem} +{add}) ({flag})")
            if r.get("cex_in"):
                print(f"      inside-scope counterexample: {show(r['cex_in'])}")
            if r.get("cex_out"):
                print(f"      outside-scope counterexample: {show(r['cex_out'])}")
        timing[tid] = SLOWEST["ms"]
        print(f"  slowest solver call: {SLOWEST['ms']:.1f} ms (limit {Z3_TIMEOUT_MS} ms)")
        print()

    # ---------- worked examples shown in prompts (not graded tasks) ----------
    print("=== Worked examples (examples_A.txt / examples_B.json): must be correct, like the tasks ===")
    ex_a = load_tasks_a(os.path.join(HERE, "examples_A.txt"))
    ex_b_path = os.path.join(HERE, "examples_B.json")
    ex_parsed = {}
    for t in ex_a:
        ex_parsed[t["id"]] = {"scope": A.parse_condition(t["scope"], FACTS),
                              "old": A.parse_rules("\n".join(t["old"]), FACTS),
                              "new": A.parse_rules("\n".join(t["new"]), FACTS), "t": t}
    if "--write-examples-b" in sys.argv:
        def rj(rules):
            return [dict([("id", rid)] + ([("if", to_json(c))] if c else []) + [("then", to_json(th))])
                    for rid, c, th in rules]
        json.dump([{"id": eid, "kind": p["t"]["kind"], "family": p["t"]["family"], "amendment": p["t"]["amendment"],
                    "scope": to_json(p["scope"]), "old": rj(p["old"]), "new": rj(p["new"])}
                   for eid, p in ex_parsed.items()], open(ex_b_path, "w"), indent=2)
        print("wrote examples_B.json")
    ex_b = {e["id"]: e for e in json.load(open(ex_b_path))}
    task_rules = {canon_rule(r) for p in parsed.values() for k in ("old", "new") for r in p[k]}
    for eid, p in ex_parsed.items():
        eb = ex_b[eid]
        same = all(always(S.policy(p[k]) == S.policy(B.parse_rules(eb[k], FACTS_B))) for k in ("old", "new"))
        same &= always(S.cond(p["scope"]) == S.cond(B.parse_condition(eb["scope"], FACTS_B)))
        sc, po, pn = S.cond(p["scope"]), S.policy(p["old"]), S.policy(p["new"])
        changes = holds_everywhere(z3.Implies(sc, po == pn))[0] == "counterexample"
        outside = always(z3.Implies(z3.Not(sc), po == pn))
        meetable = holds_everywhere(z3.Not(pn))[0] == "counterexample"
        r = grade_answer(p["old"], p["new"], p["scope"], "\n".join(p["t"]["new"]), "A", lenient=False)
        shared = [r_ for k in ("old", "new") for r_ in p[k] if canon_rule(r_) in task_rules]
        ok = same and changes and outside and meetable and r["outcome"] == "pass" and not shared
        total += 1
        bad += not ok
        print(f"  [{'OK' if ok else 'PROBLEM'}] {eid} ({p['t']['kind']}): A and B mean the same={same}, "
              f"changes inside scope={changes}, unchanged outside={outside}, can be met={meetable}, "
              f"its answer grades {r['outcome']}, rules shared with any task={len(shared)}")
    print()

    # ---------- hostile / malformed answers: must score 0 without raising ----------
    print("=== Malformed answers (graded against T1; each must be parse_error, score 0, no crash) ===")
    t1 = parsed["T1"]
    hostile = [
        ("A: 5000 nested 'not'", "A", "rule R1: " + "not " * 5000 + "is_toxic"),
        ("A: 1000 nested 'not' (under the length cap)", "A", "rule R1: " + "not " * 1000 + "is_toxic"),
        ("A: 200 nested parentheses", "A", "rule R1: " + "(" * 200 + "is_toxic" + ")" * 200),
        ("A: 'and' chain of 20000 terms", "A", "rule R1: " + " and ".join(["is_toxic"] * 20000)),
        ("A: null byte", "A", "rule R1: training_months_ago <= 12\x00"),
        ("A: empty answer", "A", ""),
        ("B: 5000 nested 'not'", "B", '[{"id": "R1", "then": ' + '{"not": ' * 5000 + '{"fact": "is_toxic", "op": "==", "value": true}' + "}" * 5000 + "}]"),
        ("B: 'all' list of 20000 terms", "B", '[{"id": "R1", "then": {"all": [' + ", ".join(['{"fact": "is_toxic", "op": "==", "value": true}'] * 20000) + "]}}]"),
        ("B: null byte", "B", '[{"id": "R1", "then": {"fact": "is_toxic", "op": "==", "value": true}}]\x00'),
    ]
    for label, notation, text in hostile:
        try:
            r = grade_answer(t1["old"], t1["new"], t1["scope"], text, notation)
            ok = r["outcome"] == "parse_error" and r["score"] == 0
            print(f"  [{r['outcome'].upper()}] score={r['score']} {label}: {r.get('error')} ({'as expected' if ok else 'UNEXPECTED'})")
        except BaseException as e:
            ok = False
            print(f"  [CRASH] {label}: {type(e).__name__} (UNEXPECTED)")
        total += 1
        bad += not ok

    # The caps above stop these before parsing. To prove the catch-all works on its own,
    # switch the caps off and feed the deep answers straight in.
    saved = (A.MAX_ANSWER_CHARS, A.MAX_DEPTH, B.MAX_ANSWER_CHARS, B.MAX_DEPTH)
    A.MAX_ANSWER_CHARS = A.MAX_DEPTH = B.MAX_ANSWER_CHARS = B.MAX_DEPTH = 10 ** 9
    for label, notation, text in [hostile[0], hostile[6]]:
        try:
            r = grade_answer(t1["old"], t1["new"], t1["scope"], text, notation)
            ok = r["outcome"] == "parse_error" and r["score"] == 0
            print(f"  [{r['outcome'].upper()}] score={r['score']} {label}, caps switched off: {r.get('error')} "
                  f"({'as expected' if ok else 'UNEXPECTED'})")
        except BaseException as e:
            ok = False
            print(f"  [CRASH] {label}, caps switched off: {type(e).__name__} (UNEXPECTED)")
        total += 1
        bad += not ok
    A.MAX_ANSWER_CHARS, A.MAX_DEPTH, B.MAX_ANSWER_CHARS, B.MAX_DEPTH = saved

    # A long but legal answer just under the cap must be graded normally (here: wrong, score 0).
    long_ok = "rule R1: " + " and ".join(["training_months_ago <= 12"] * 160)
    r = grade_answer(t1["old"], t1["new"], t1["scope"], long_ok, "A")
    ok = r["outcome"] == "fail"
    print(f"  [{r['outcome'].upper()}] score={r['score']} A: legal 'and' chain of 160 terms ({len(long_ok)} chars) "
          f"is graded normally ({'as expected' if ok else 'UNEXPECTED'})")
    total += 1
    bad += not ok
    print()

    # ---------- accepted format variants (Notation A) ----------
    print("=== Format variants (graded against T3; intended R3 is: if is_corrosive then eye_protection == splash_goggles) ===")
    t3 = parsed["T3"]
    base = "\n".join(t3["new_lines"])
    r3 = "rule R3: if is_corrosive then eye_protection == splash_goggles"
    def with_r3(line, extra=None):
        txt = base.replace(r3, line)
        return txt if extra is None else extra(txt)
    variants = [
        # (label, answer text, expected lenient outcome, expected strict outcome)
        ("True/False", with_r3("rule R3: if is_corrosive == True then eye_protection == splash_goggles"), "pass", "parse_error"),
        ("quoted option, double quotes", with_r3('rule R3: if is_corrosive then eye_protection == "splash_goggles"'), "pass", "parse_error"),
        ("quoted option, single quotes", with_r3("rule R3: if is_corrosive then eye_protection == 'splash_goggles'"), "pass", "parse_error"),
        ("trailing period on every line", base.replace("\n", ".\n") + ".", "pass", "parse_error"),
        ("&& and ||", with_r3("rule R3: if is_corrosive && quantity_ml >= 0 || is_corrosive then eye_protection == splash_goggles"), "pass", "parse_error"),
        ("uppercase AND / OR / NOT", with_r3("rule R3: if is_corrosive AND NOT (quantity_ml < 0 OR after_hours) then eye_protection == splash_goggles").replace(
            "rule R2: eye_protection != none", "rule R2: eye_protection != none\nrule R9: if is_corrosive AND after_hours then eye_protection == splash_goggles"), "pass", "parse_error"),
        ("all five at once, wrong value (must still fail, not pass)", with_r3('rule R3: if is_corrosive == True AND quantity_ml > 5 then eye_protection == "splash_goggles".'), "fail", "parse_error"),
        ("NOT accepted: ! for not", with_r3("rule R3: if !is_toxic then eye_protection == splash_goggles"), "parse_error", "parse_error"),
        ("NOT accepted: single = for ==", with_r3("rule R3: if is_corrosive then eye_protection = splash_goggles"), "parse_error", "parse_error"),
        ("NOT accepted: quoted text that is not an option", with_r3('rule R3: if is_corrosive then eye_protection == "goggles"'), "parse_error", "parse_error"),
        ("NOT accepted: quoted option on a true/false fact", with_r3('rule R3: if is_corrosive == "true" then eye_protection == splash_goggles'), "parse_error", "parse_error"),
        ("NOT accepted: TRUE in capitals", with_r3("rule R3: if is_corrosive == TRUE then eye_protection == splash_goggles"), "parse_error", "parse_error"),
    ]
    for label, txt, exp_len, exp_strict in variants:
        r_len = grade_answer(t3["old"], t3["new"], t3["scope"], txt, "A", lenient=True)
        r_str = grade_answer(t3["old"], t3["new"], t3["scope"], txt, "A", lenient=False)
        ok = r_len["outcome"] == exp_len and r_str["outcome"] == exp_strict
        print(f"  [{r_len['outcome'].upper()}] {label}: lenient={r_len['outcome']} (rewrite fired: {r_len['normalized']}), "
              f"strict={r_str['outcome']} ({'as expected' if ok else 'UNEXPECTED'})")
        total += 1
        bad += not ok
    print()

    # ---------- solver gives up: must be could_not_verify, score 0 ----------
    print("=== Solver timeout handling ===")
    x, y, zz = z3.Ints("x y zz")
    hard = z3.Not(z3.And(x > 0, y > 0, zz > 0, x * x * x + y * y * y == zz * zz * zz))  # Fermat n=3: Z3 can't settle it
    r = grade_formulas(hard, hard, timeout_ms=500)
    ok = r["outcome"] == "could_not_verify"
    print(f"  [{r['outcome'].upper()}] nonlinear formula with a 500 ms limit -> IN={r['in']} OUT={r['out']} "
          f"({'as expected' if ok else 'UNEXPECTED'})")
    total += 1
    bad += not ok
    print()

    worst = max(timing, key=timing.get)
    print(f"Slowest task: {worst} at {timing[worst]:.1f} ms per solver call (limit {Z3_TIMEOUT_MS} ms)")
    print(f"{total} answers graded across {len(parsed)} tasks and {len(ex_parsed)} worked examples "
          f"(plus malformed and timeout cases); problems: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
