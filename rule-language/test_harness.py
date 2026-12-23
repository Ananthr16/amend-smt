"""Test the baseline harness without a real model.

Run:  python test_harness.py      (output saved in test_harness_output.txt by convention)

Feeds known answers through the same extract-and-grade path a model's reply takes:
  1. the prompts: no intended answer, no scope, no grader detail; A and B worded the same
  2. intended answers, alternative correct answers and known wrong answers from check.py,
     wrapped like model replies, in both notations, strict and lenient
  3. malformed replies (missing/empty/unclosed tags, tags only inside <think>, a cut-off
     <think>, ...) and code fences inside <rules> (accepted in lenient mode only)
  4. the results-template reader used for manual runs
  5. run_local.py end to end, against a fake Ollama server on this machine
  6. the report table, with its ALL PASS / ALL FAIL flags
"""
import http.server, json, os, sys, tempfile, threading
import check, harness, grade_results, run_local
from to_z3 import to_json

PROBLEMS = []


def expect(ok, label):
    print(f"  [{'ok' if ok else 'PROBLEM'}] {label}")
    if not ok:
        PROBLEMS.append(label)


def as_b(rule_lines):
    """Notation A rule lines -> the same rules as a Notation B JSON answer."""
    rules = check.A.parse_rules("\n".join(rule_lines), check.FACTS)
    return json.dumps([dict([("id", rid)] + ([("if", to_json(c))] if c else []) + [("then", to_json(t))])
                       for rid, c, t in rules], indent=1)


def reply(body):
    return f"Here is the updated policy.\n<rules>\n{body}\n</rules>\n"


def answer_text(rule_lines, notation):
    return "\n".join(rule_lines) if notation == "A" else as_b(rule_lines)


print("=== 1. Prompts and worked examples ===")
for tid in harness.TASK_IDS:
    t = harness.TASKS_A[tid]
    ex = harness.example_task_for(tid)
    old = set(t["old"])
    added_a = [l for l in t["new"] if l not in old]                      # rules only in the answer
    added_b = [r for r in harness.TASKS_B[tid]["new"] if r not in harness.TASKS_B[tid]["old"]]
    ok = ex in harness.EXAMPLE_IDS and not harness.example_problems(tid, ex)
    for n in harness.NOTATIONS:
        p = harness.build_prompt(tid, n)
        ok &= f"WORKED EXAMPLE ({ex}," in p
        # (the scope's text itself can't be tested for: it often equals an existing rule's condition)
        ok &= all(w not in p.lower() for w in ("scope", "grade", "z3", "counterexample", "intended"))
        leaked = [l for l in added_a if l.split(":", 1)[1] in p] if n == "A" else \
                 [r for r in added_b if json.dumps({k: v for k, v in r.items() if k != "id"})[1:-1] in p]
        ok &= not leaked
    # Wording: A and B must match exactly once the notation-specific blocks are masked,
    # except for the single A-only precedence sentence.
    skel = {}
    for n in harness.NOTATIONS:
        p = harness.build_prompt(tid, n)
        pieces = (harness.facts_text(n), harness.GRAMMAR[n], harness.rules_text(ex, "old", n),
                  harness.rules_text(ex, "new", n), harness.rules_text(tid, "old", n))
        for piece in sorted(pieces, key=len, reverse=True):    # longest first: one block can contain another
            p = p.replace(piece, "<NOTATION-SPECIFIC>")
        skel[n] = p
    pa, pb = harness.build_prompt(tid, "A"), harness.build_prompt(tid, "B")
    ok &= pa.count(harness.PRECEDENCE_A) == 1 and harness.PRECEDENCE_A not in pb and "binds tighter" not in pb
    ok &= skel["A"].replace("\n" + harness.PRECEDENCE_A, "", 1) == skel["B"]
    expect(ok, f"{tid} ({harness.family(tid)}): example {ex} ({harness.family(ex)}) passes the overlap and "
               f"different-kind rules; no scope, intended changes or grader detail in either prompt; "
               f"A and B worded the same except the A-only precedence sentence")

uses = {e: list(harness.EXAMPLE_FOR.values()).count(e) for e in harness.EXAMPLE_IDS}
expect(max(uses.values()) <= -(-len(harness.TASK_IDS) // len(harness.EXAMPLE_IDS)),
       f"examples spread out: {uses} (none used more than ceil(11/3) = 4 times)")
probs = harness.example_problems("H1", "T1")
expect(any("edits appears" in p_ for p_ in probs),
       f"the overlap rule rejects the v1 collision (T1 shown for H1): {probs}")
no_task_ok = [t for t in harness.TASK_IDS if not [e for e in harness.TASK_IDS if not harness.example_problems(t, e)]]
expect(no_task_ok == ["H2"], f"no graded task is an allowed example for {no_task_ok}, "
                             f"which is why the dedicated examples E1 to E3 exist")
mutated = harness.build_prompt("T1", "A").replace("Change only", "Change just")
expect(mutated != harness.build_prompt("T1", "A") and harness.prompt_hash("T1", "A") != harness.hashlib.sha256(
       mutated.encode()).hexdigest()[:12], "a one-word change to a prompt changes its fingerprint")

print("\n=== 2. Known answers through extract + grade (both notations, strict and lenient) ===")
counts = {"pass": 0, "fail": 0}
for tid in harness.TASK_IDS:
    t = harness.TASKS_A[tid]
    cands = [("intended answer", "pass", {})] + check.CANDIDATES.get(tid, [])
    for label, exp, changes in cands:
        lines = check.patch(t["new"], changes)
        res = {}
        for n in harness.NOTATIONS:
            for lenient in (False, True):
                res[(n, lenient)] = harness.grade_output(tid, n, reply(answer_text(lines, n)), lenient=lenient)
        outcomes = {r["outcome"] for r in res.values()}
        g = res[("A", True)]
        split = ("wrong inside" if g["wrong_inside"] else "") + \
                (" + " if g["wrong_inside"] and g["changed_outside"] else "") + \
                ("changed outside" if g["changed_outside"] else "")
        expect(outcomes == {exp}, f"{tid} {label}: {exp} in A/B strict/lenient" + (f" ({split})" if split else ""))
        counts[exp] += 1
print(f"  ({counts['pass']} correct and {counts['fail']} wrong answers, each graded 4 ways)")

print("\n=== 3. Malformed and unusual replies (graded against T2) ===")
good_a = "\n".join(harness.TASKS_A["T2"]["new"])
wrong_a = "\n".join(harness.TASKS_A["T2"]["old"])
cases = [
    ("no <rules> block", "A", "I would change R3 to allow 10 mL.", "parse_error"),
    ("empty <rules> block", "A", "<rules>\n   \n</rules>", "parse_error"),
    ("unclosed <rules>", "A", "<rules>\n" + good_a, "parse_error"),
    ("answer only inside <think>", "A", "<think><rules>\n" + good_a + "\n</rules></think>The end.", "parse_error"),
    ("draft in <think>, final answer after it", "A", "<think><rules>\n" + wrong_a + "\n</rules></think>\n<rules>\n" + good_a + "\n</rules>", "pass"),
    ("two blocks, last one counts (last is correct)", "A", "<rules>\n" + wrong_a + "\n</rules>\nCorrection:\n<rules>\n" + good_a + "\n</rules>", "pass"),
    ("two blocks, last one counts (last is wrong)", "A", "<rules>\n" + good_a + "\n</rules>\nCorrection:\n<rules>\n" + wrong_a + "\n</rules>", "fail"),
    ("tags in capitals <RULES>", "A", "<RULES>\n" + good_a + "\n</RULES>", "pass"),
    ("prose inside the tags", "A", "<rules>\nHere are the rules:\n" + good_a + "\n</rules>", "parse_error"),
    ("5000 nested 'not' inside tags", "A", "<rules>\nrule R1: " + "not " * 5000 + "is_toxic\n</rules>", "parse_error"),
    ("null byte inside tags", "A", "<rules>\n" + good_a + "\x00\n</rules>", "parse_error"),
    ("Notation B: JSON object instead of a list", "B", "<rules>\n{\"id\": \"R1\"}\n</rules>", "parse_error"),
    ("Notation B: correct answer, compact JSON", "B", "<rules>" + json.dumps(json.loads(as_b(harness.TASKS_A["T2"]["new"]))) + "</rules>", "pass"),
    ("not text at all (None)", "A", None, "parse_error"),
    ("cut off while thinking: unclosed <think> holding a draft", "A", "<think>Let me draft:\n<rules>\n" + good_a + "\n</rules>\nHmm, wait", "parse_error"),
]
for label, n, out, exp in cases:
    try:
        g = harness.grade_output("T2", n, out)
        expect(g["outcome"] == exp, f"{label}: {g['outcome']}" + (f" ({g['error']})" if g.get("error") else ""))
    except BaseException as e:
        expect(False, f"{label}: CRASH {type(e).__name__}")
good_b = as_b(harness.TASKS_A["T2"]["new"])
wrong_b = as_b(harness.TASKS_A["T2"]["old"])
fence_cases = [
    # (label, notation, reply, expected lenient outcome, expected strict outcome)
    ("fenced A answer", "A", "<rules>\n```\n" + good_a + "\n```\n</rules>", "pass", "parse_error"),
    ("fenced B answer", "B", "<rules>\n```\n" + good_b + "\n```\n</rules>", "pass", "parse_error"),
    ("fence with language tag ```rules", "A", "<rules>\n```rules\n" + good_a + "\n```\n</rules>", "pass", "parse_error"),
    ("fence with language tag ```text", "A", "<rules>\n```text\n" + good_a + "\n```\n</rules>", "pass", "parse_error"),
    ("fence with language tag ```json (B)", "B", "<rules>\n```json\n" + good_b + "\n```\n</rules>", "pass", "parse_error"),
    ("fence on the opening side only", "A", "<rules>\n```\n" + good_a + "\n</rules>", "parse_error", "parse_error"),
    ("fence on the closing side only", "B", "<rules>\n" + good_b + "\n```\n</rules>", "parse_error", "parse_error"),
    ("other language tag ```python (not accepted)", "A", "<rules>\n```python\n" + good_a + "\n```\n</rules>", "parse_error", "parse_error"),
    ("prose inside the fence", "A", "<rules>\n```\nHere you go:\n" + good_a + "\n```\n</rules>", "parse_error", "parse_error"),
    ("prose before the fence, inside the tags", "A", "<rules>\nHere you go:\n```\n" + good_a + "\n```\n</rules>", "parse_error", "parse_error"),
    ("fence outside the tags", "A", "```\n<rules>\n" + good_a + "\n</rules>\n```", "pass", "pass"),
    ("fenced wrong answer, A (must fail, not pass)", "A", "<rules>\n```\n" + wrong_a + "\n```\n</rules>", "fail", "parse_error"),
    ("fenced wrong answer, B (must fail, not pass)", "B", "<rules>\n```json\n" + wrong_b + "\n```\n</rules>", "fail", "parse_error"),
    ("fence plus a Notation A rewrite (True)", "A", "<rules>\n```\n" + good_a.replace("then in_fume_hood", "then in_fume_hood == True") + "\n```\n</rules>", "pass", "parse_error"),
]
print("  code fences inside <rules> (variant 6):")
for label, n, out, exp_l, exp_s in fence_cases:
    gl = harness.grade_output("T2", n, out, lenient=True)
    gs = harness.grade_output("T2", n, out, lenient=False)
    expect(gl["outcome"] == exp_l and gs["outcome"] == exp_s, f"{label}: lenient={gl['outcome']}, strict={gs['outcome']}")
variant = good_a.replace("rule R3: if is_toxic and quantity_ml > 10 then in_fume_hood",
                         "rule R3: if is_toxic AND quantity_ml > 10 then in_fume_hood == True.")
s, l = harness.grade_output("T2", "A", reply(variant), lenient=False), harness.grade_output("T2", "A", reply(variant), lenient=True)
expect(s["outcome"] == "parse_error" and l["outcome"] == "pass",
       f"format variants (AND, True, trailing period): strict={s['outcome']}, lenient={l['outcome']}")

print("\n=== 4. Results template for manual runs ===")
tmp = tempfile.mkdtemp()
path = os.path.join(tmp, "manual.txt")
with open(path, "w") as f:
    f.write("model: test-model\n# comment line\n")
    f.write("=== T1 A ===\n" + reply("\n".join(harness.TASKS_A["T1"]["new"])))
    f.write("=== T1 B ===\n" + reply(as_b(harness.TASKS_A["T1"]["old"])))       # wrong: unchanged
    f.write("=== T2 A ===\n\n")                                                    # left empty: skipped
    f.write("=== T1 A ===\nno tags here\n")                                       # second sample
recs = grade_results.load_txt(path)
expect(len(recs) == 3 and recs[0]["model"] == "test-model", f"reads 3 filled sections, skips the empty one (got {len(recs)})")
outs = [harness.grade_output(r["task"], r["notation"], r["output"])["outcome"] for r in recs]
expect(outs == ["pass", "fail", "parse_error"], f"grades them pass / fail / parse_error (got {outs})")


print("\n=== 5. run_local.py against a fake Ollama server ===")
AMEND = {t["amendment"]: tid for tid, t in harness.TASKS_A.items()}


class FakeOllama(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        prompt = body["messages"][0]["content"]
        mine = prompt.split("YOUR TASK")[1]
        tid = next(v for k, v in AMEND.items() if k in mine)
        n = "B" if '"fact"' in mine else "A"
        seed = body["options"]["seed"]
        lines = harness.TASKS_A[tid]["new"] if seed % 2 else harness.TASKS_A[tid]["old"]   # alternate right/unchanged
        content = reply(answer_text(lines, n))
        out = json.dumps({"message": {"role": "assistant", "content": content, "thinking": "hmm"}, "eval_count": 42})
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(out.encode())

    def log_message(self, *a):
        pass


srv = http.server.HTTPServer(("127.0.0.1", 0), FakeOllama)
threading.Thread(target=srv.serve_forever, daemon=True).start()
out_json = os.path.join(tmp, "fake.json")
import contextlib, io
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    run_local.main(["fake-model", "--k", "2", "--tasks", "T1,T8", "--host", f"http://127.0.0.1:{srv.server_port}",
                    "--out", out_json])
    run_local.main(["fake-model", "--k", "2", "--tasks", "T1,T8", "--host", f"http://127.0.0.1:{srv.server_port}",
                    "--out", out_json])                                        # second run: resumes, nothing to do

    # A results file made with other prompts: one v1-style sample (no fingerprint) and
    # one current sample. It must not be reused or changed; the current one may be kept.
    stale = os.path.join(tmp, "stale.json")
    good = json.load(open(out_json))["samples"][0]
    json.dump({"model": "fake-model", "samples": [
        {"task": "T1", "notation": "A", "sample": 0, "output": "<rules>old</rules>"}, good]}, open(stale, "w"))
    before = open(stale, "rb").read()
    run_local.main(["fake-model", "--k", "2", "--tasks", "T1", "--notations", "A",
                    "--host", f"http://127.0.0.1:{srv.server_port}", "--out", stale])
srv.shutdown()
log5 = buf.getvalue()
new_files = [f for f in os.listdir(tmp) if f.startswith("stale_p") and f.endswith(".json")]
expect(open(stale, "rb").read() == before, "a results file from other prompts is left byte-for-byte unchanged")
expect("Prompts changed since stale.json was made" in log5 and len(new_files) == 1
       and f"Starting fresh in {new_files[0]}" in log5,
       f"the run says so in plain English and writes to a new file ({new_files})")
nd = json.load(open(os.path.join(tmp, new_files[0]))) if new_files else {"samples": []}
expect(len(nd["samples"]) == 2 and all(x.get("prompt_hash") == harness.prompt_hash("T1", "A") for x in nd["samples"])
       and all(x.get("output") != "<rules>old</rules>" for x in nd["samples"]),
       "only the sample with a matching fingerprint is carried over; the stale one is redone")
data = json.load(open(out_json))
log = buf.getvalue()
expect(len(data["samples"]) == 8 and all(s.get("tokens") == 42 for s in data["samples"]),
       f"8 samples saved with raw output and token counts (got {len(data['samples'])})")
expect(all(s.get("prompt_hash") == harness.prompt_hash(s["task"], s["notation"])
           and s.get("example") == harness.example_task_for(s["task"]) for s in data["samples"]),
       "each sample stores its prompt fingerprint and the example its prompt showed")
expect("0 samples to run (8 already in" in log, "re-running the same command resumes and skips finished samples")
g = {(s["task"], s["notation"], s["sample"]): harness.grade_output(s["task"], s["notation"], s["output"])["outcome"]
     for s in data["samples"]}
# the fake server answers correctly for odd seeds; run_local uses seeds 1 and 1001, so every reply is right
expect(all(v == "pass" for v in g.values()), f"all fake replies graded pass (got {sorted(set(g.values()))})")
expect(os.path.exists(os.path.splitext(out_json)[0] + "_report.md"), "report saved next to the raw outputs")
jr = grade_results.load_json(out_json)
expect(len(jr) == 8 and jr[0]["model"] == "fake-model", "grade_results.py reads run_local's JSON file (8 samples)")
v1 = os.path.join(tmp, "v1.json")
json.dump({"model": "fake-model", "samples": [{"task": "H1", "notation": "A", "sample": 0, "output": "x"}]}, open(v1, "w"))
jv = grade_results.load_json(v1)
expect(jv[0]["model"] == "fake-model (v1 prompts)" and jv[0]["example"] == "T1",
       "a v1 results file is labelled 'v1 prompts' (never pooled with new results) and its example is known")

print("\n=== 6. Report on a synthetic run ===")
recs = []
for tid in ("T1", "T2", "T8"):
    for n in harness.NOTATIONS:
        for i in range(4):
            if tid == "T1":
                lines = harness.TASKS_A[tid]["new"]                              # always right
            elif tid == "T2":
                lines = harness.TASKS_A[tid]["new"] if i < 2 else harness.TASKS_A[tid]["old"]
            else:
                lines = check.patch(harness.TASKS_A[tid]["new"], {"R3": "rule R3: if is_corrosive then eye_protection != none"})
            body = answer_text(lines, n)
            if tid == "T2" and n == "A" and i == 3:
                body = body.replace(" and ", " AND ", 1)                         # lenient-only pass/fail
            recs.append({"model": "synthetic", "task": tid, "notation": n, "output": reply(body)})
# Example-copy check: H1's example is E3, which adds a corrosive/fume-hood rule H1 doesn't need.
ex_rule = "rule R9: if is_corrosive and container_opened then in_fume_hood"
for i in range(4):
    lines = harness.TASKS_A["H1"]["new"] + ([ex_rule] if i == 0 else [])
    recs.append({"model": "synthetic", "task": "H1", "notation": "A", "output": reply("\n".join(lines))})
    recs.append({"model": "synthetic", "task": "H1", "notation": "B", "output": reply(as_b(lines))})
# The v1 contamination: T1's changed rule (peroxide test every 3 months) copied into H1.
v1_copy = check.patch(harness.TASKS_A["H1"]["new"], {"R6": "rule R6: if is_peroxide_former and container_opened then months_since_peroxide_test <= 3"})
recs.append({"model": "synthetic (v1 prompts)", "task": "H1", "notation": "A", "output": reply("\n".join(v1_copy)), "example": "T1"})
text = harness.report(recs)
print(text)
expect(f"| A | strict | T1 | {harness.example_task_for('T1')} | 4 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |" in text, "T1 flagged ALL PASS, with its example named")
expect(f"| A | strict | T8 | {harness.example_task_for('T8')} | 4 | 0% | 0% | 4 | 0 | 0 | 0 | ALL FAIL |" in text,
       "T8 flagged ALL FAIL, failures counted as wrong inside scope")
expect(f"| A | strict | T2 | {harness.example_task_for('T2')} | 4 | 25% | 50% |" in text
       and f"| A | lenient | T2 | {harness.example_task_for('T2')} | 4 | 0% | 50% |" in text,
       "strict and lenient reported separately (uppercase AND is a parse error only in strict)")
expect("| A | lenient | H1 | E3 | 4 | 0% | 75% | 0 | 1 | 0 | 1 |" in text
       and "| B | lenient | H1 | E3 | 4 | 0% | 75% | 0 | 1 | 0 | 1 |" in text,
       "an answer that copies the example's added rule is counted in both notations (and fails as a change outside the scope)")
expect("| A | lenient | H1 | T1 | 1 | 0% | 0% | 1 | 1 | 0 | 1 | ALL FAIL |" in text,
       "the v1 contamination (T1's 3-month change copied into H1) is counted")

print(f"\n{'ALL HARNESS CHECKS PASSED' if not PROBLEMS else str(len(PROBLEMS)) + ' PROBLEMS'}")
sys.exit(1 if PROBLEMS else 0)
