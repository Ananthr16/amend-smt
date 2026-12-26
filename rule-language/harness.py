"""Baseline harness: prompts, answer extraction, grading and the report.

Shared by export_prompts.py, grade_results.py, run_local.py and test_harness.py.
Standard library only (plus z3-solver, which the grader already needs).

The prompt never contains the intended answer, the scope, or anything about
how answers are graded. Notation A and B prompts use the same wording; only
the facts block, the syntax description and the rules themselves differ, plus
one A-only sentence on and/or precedence (B's all/any make grouping explicit).

Prompt versions: v1 (first qwen3.5:4b run, 2026-12-22) used graded tasks as worked
examples (mostly T1). v2 (this version) uses the three dedicated worked examples in
examples_A.txt and adds the precedence sentence. Every results file stores a hash of
each prompt, so results from one prompt version are never mixed with another.
"""
import hashlib, json, math, os, re
import check                     # tasks, facts and grade_answer() live there

HERE = os.path.dirname(os.path.abspath(__file__))
TASKS_A = {t["id"]: t for t in check.load_tasks_a(os.path.join(HERE, "tasks_A.txt"))}
TASKS_B = {t["id"]: t for t in json.load(open(os.path.join(HERE, "tasks_B.json")))}
EXAMPLES_A = {t["id"]: t for t in check.load_tasks_a(os.path.join(HERE, "examples_A.txt"))}
EXAMPLES_B = {t["id"]: t for t in json.load(open(os.path.join(HERE, "examples_B.json")))}
SOURCES_A = {**TASKS_A, **EXAMPLES_A}          # anything a prompt can show as its example
SOURCES_B = {**TASKS_B, **EXAMPLES_B}
TASK_IDS = list(TASKS_A)
HANDWRITTEN_IDS = tuple(TASK_IDS)              # TASK_IDS changes if load_tasks_file() is used; this doesn't
EXAMPLE_IDS = list(EXAMPLES_A)
NOTATIONS = ("A", "B")
PROMPT_VERSION = "v2"

# The example used by the v1 prompts, kept so old results files can still be analysed.
LEGACY_V1_EXAMPLES = {"T1": "T5", "T2": "T1", "T3": "T5", "T4": "T3"}   # every other task used T1

# ---------------------------------------------------------------- choosing the worked example
# Kinds of change, grouped into families. An example never shows the same family
# as the tested task, so it teaches the answer format, not the method.
KIND_FAMILY = {
    "change_number": "number",
    "add_exception": "exception", "remove_exception": "exception",
    "exception_to_exception": "exception", "narrow_relaxation_with_overlap": "exception",
    "add_rule": "rule_set", "delete_rule": "rule_set",
    "change_with_interaction": "other", "cross_cutting_extension": "other",
    "two_coordinated_changes": "other", "no_change": "other",
}


def family(src_id):
    src = SOURCES_A[src_id]
    return src.get("family") or KIND_FAMILY[src["kind"]]


_RULESETS = {}


def ruleset(src_id, which):
    """Rule contents (ID and and/or order ignored) of a task's or example's old/new rules."""
    key = (src_id, which)
    if key not in _RULESETS:
        rules = check.A.parse_rules("\n".join(SOURCES_A[src_id][which]), check.FACTS)
        _RULESETS[key] = {check.canon_rule(r) for r in rules}
    return _RULESETS[key]


def changed_rules(src_id):
    """(old forms the change removes or edits, new forms it adds or creates)."""
    old, new = ruleset(src_id, "old"), ruleset(src_id, "new")
    return old - new, new - old


def example_problems(task_id, ex_id):
    """Reasons ex_id may not be the worked example for task_id (empty list = allowed)."""
    probs = []
    if ex_id == task_id:
        return ["it is the task itself"]
    if family(ex_id) == family(task_id):
        probs.append(f"same kind of change ({family(task_id)})")
    ex_old_changed, ex_new_changed = changed_rules(ex_id)
    t_old, t_new = ruleset(task_id, "old"), ruleset(task_id, "new")
    if ex_old_changed & t_old:
        probs.append("the rule the example edits appears in the task's current rules")
    if ex_new_changed & (t_old | t_new):
        probs.append("the example's changed rule appears in the task's rules or answer")
    if (t_new - t_old) & (ruleset(ex_id, "old") | ruleset(ex_id, "new")):
        probs.append("the example shows a rule the task's answer has to add")
    return probs


def assign_examples(task_ids, pool):
    """Pick an allowed example for every task, spreading use as evenly as possible:
    each task gets the allowed example used least so far, and no example is used more
    than ceil(tasks / examples) times. Raises if some task has no allowed example."""
    cap = math.ceil(len(task_ids) / len(pool))
    used, out = {e: 0 for e in pool}, {}
    for tid in task_ids:
        ok = [e for e in pool if not example_problems(tid, e) and used[e] < cap]
        if not ok:
            raise ValueError(f"no allowed worked example for {tid}")
        best = min(ok, key=lambda e: (used[e], pool.index(e)))
        out[tid] = best
        used[best] += 1
    return out


EXAMPLE_FOR = assign_examples(TASK_IDS, EXAMPLE_IDS)


def example_task_for(task_id):
    return EXAMPLE_FOR[task_id]


# ---------------------------------------------------------------- which rule domain is in use
# Lab safety is the default. Another domain brings its own facts, worked examples and first
# prompt lines. The grader's code is the same for all; it is only pointed at other facts.
LAB = {"facts_file": os.path.join(HERE, "facts_A.txt"), "facts_json": os.path.join(HERE, "facts.json"),
       "facts": check.FACTS, "facts_b": check.FACTS_B, "solver": check.S, "wording": ()}
DOMAIN_IN_USE = dict(LAB)
_LOADED = {os.path.realpath(LAB["facts_file"]): dict(LAB, examples_a=dict(EXAMPLES_A), examples_b=dict(EXAMPLES_B))}


def use_domain(dom):
    """Point the grader and the prompts at a domain's facts. dom: a generator.Domain. Does nothing
    if its facts are already in use."""
    key = os.path.realpath(dom.facts_file)
    if key == os.path.realpath(DOMAIN_IN_USE["facts_file"]):
        return
    if key not in _LOADED:
        facts = check.A.parse_facts(open(dom.facts_file, encoding="utf-8").read())
        facts_b = json.load(open(dom.facts_json, encoding="utf-8"))
        if facts != facts_b:
            raise ValueError(f"{dom.name}: the two facts files differ")
        examples = {t["id"]: t for t in check.load_tasks_a(dom.examples_file)}
        in_b = {i: {**t, **{w: _rules_as_json(t[w], facts) for w in ("old", "new")}} for i, t in examples.items()}
        _LOADED[key] = {"facts_file": dom.facts_file, "facts_json": dom.facts_json, "facts": facts, "facts_b": facts_b,
                        "solver": check.Situation(facts), "wording": dom.prompt_wording,
                        "examples_a": examples, "examples_b": in_b}
    now = _LOADED[key]
    DOMAIN_IN_USE.update(now)
    check.FACTS, check.FACTS_B, check.S = now["facts"], now["facts_b"], now["solver"]
    for sources, examples in ((SOURCES_A, now["examples_a"]), (SOURCES_B, now["examples_b"])):
        for i in EXAMPLE_IDS:
            sources.pop(i, None)
        sources.update(examples)
    EXAMPLE_IDS[:] = list(now["examples_a"])
    _RULESETS.clear()
    _PARSED.clear()


def _rules_as_json(ls, facts):
    return [dict([("id", rid)] + ([("if", check.to_json(c))] if c else []) + [("then", check.to_json(th))])
            for rid, c, th in check.A.parse_rules("\n".join(ls), facts)]


def load_tasks_file(path):
    """Switch this module from the 11 hand-written tasks to the tasks in a generator.py
    .jsonl file. The prompt template and the grading stay the same; the facts and worked
    examples are those of the file's domain. A file may hold one domain and one split only."""
    tasks = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    if not tasks or len({t["id"] for t in tasks}) != len(tasks):
        raise ValueError(f"{path}: no tasks, or repeated ids")
    if len({(t.get("domain", "lab_safety"), t.get("split", "train")) for t in tasks}) != 1:
        raise ValueError(f"{path}: mixes domains, or training, dev and held-out tasks")
    purposes = {"train": "train", "dev": "dev", "heldout": "heldout_eval"}
    split = tasks[0].get("split", "train")
    if split not in purposes:
        raise ValueError(f"{path}: unknown split {split!r}")
    import generator                                   # it imports this module, so not at the top
    generator.load_domain(tasks[0].get("domain", "lab_safety"), purposes[split])
    as_json = lambda ls: _rules_as_json(ls, check.FACTS)
    for d in (TASKS_A, TASKS_B, EXAMPLE_FOR, _RULESETS, _PARSED):
        d.clear()
    for t in tasks:
        TASKS_A[t["id"]] = SOURCES_A[t["id"]] = t
        TASKS_B[t["id"]] = SOURCES_B[t["id"]] = {**t, "old": as_json(t["old"]), "new": as_json(t["new"])}
        EXAMPLE_FOR[t["id"]] = t["example"]
    TASK_IDS[:] = [t["id"] for t in tasks]
    return tasks


# ---------------------------------------------------------------- notation pieces
def facts_text(notation):
    if notation == "A":
        lines = open(DOMAIN_IN_USE["facts_file"]).read().splitlines()
        return "\n".join(l for l in lines if l.strip() and not l.startswith("#"))
    facts = json.load(open(DOMAIN_IN_USE["facts_json"]))
    return "{\n" + ",\n".join(f'  "{k}": {json.dumps(v)}' for k, v in facts.items()) + "\n}"


GRAMMAR = {
    "A": """Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example in_fume_hood), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example eye_protection != none)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example quantity_ml > 10)
  - and, or, not, and parentheses""",
    "B": """The rules are a JSON list. Each rule is an object:
  {"id": <ID>, "if": <condition>, "then": <condition>}   ("if" may be left out)
A condition is one of:
  - a comparison {"fact": <fact>, "op": <op>, "value": <value>}
      true/false facts: op "==" or "!=" with value true or false
      one-of facts: op "==" or "!=" with one of the listed options (a string)
      whole-number facts: op "==", "!=", "<", "<=", ">" or ">=" with a whole number
  - {"all": [<condition>, ...]} (all must hold), {"any": [<condition>, ...]} (at least one holds),
    or {"not": <condition>}""",
}
PRECEDENCE_A = "and binds tighter than or; when you mix them, use parentheses."   # the one A-only sentence
SYNTAX = {"A": GRAMMAR["A"] + "\n" + PRECEDENCE_A, "B": GRAMMAR["B"]}


def rules_text(src_id, which, notation):
    """A task's or example's old or new rules, written in the given notation."""
    if notation == "A":
        return "\n".join(SOURCES_A[src_id][which])
    rules = SOURCES_B[src_id][which]
    return "[\n" + ",\n".join("  " + json.dumps(r) for r in rules) + "\n]"


# ---------------------------------------------------------------- the prompt
TEMPLATE = """You are updating a laboratory safety policy that is written as formal rules.

FACTS
Each situation (one person doing one piece of lab work) is described by these facts, with their allowed values:
{facts}

RULE LANGUAGE
{syntax}
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE ({ex_id}, a practice example that is separate from your task)
Current rules:
{ex_old}
Amendment: {ex_amendment}
Answer:
<rules>
{ex_new}
</rules>

YOUR TASK
Current rules:
{old}
Amendment: {amendment}

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
"""


def build_prompt(task_id, notation):
    ex = example_task_for(task_id)
    template, syntax = TEMPLATE, SYNTAX[notation]
    for lab_words, words in DOMAIN_IN_USE["wording"]:        # empty for lab safety
        template, syntax = template.replace(lab_words, words), syntax.replace(lab_words, words)
    return template.format(
        facts=facts_text(notation), syntax=syntax,
        ex_id=ex, ex_old=rules_text(ex, "old", notation),
        ex_amendment=SOURCES_A[ex]["amendment"], ex_new=rules_text(ex, "new", notation),
        old=rules_text(task_id, "old", notation), amendment=TASKS_A[task_id]["amendment"])


def prompt_hash(task_id, notation):
    """Short fingerprint of the exact prompt text."""
    return hashlib.sha256(build_prompt(task_id, notation).encode("utf-8")).hexdigest()[:12]


def prompt_set_hash():
    """Fingerprint of all prompts together; part of run_local.py's default file name."""
    allp = "".join(prompt_hash(t, n) for t in TASK_IDS for n in NOTATIONS)
    return hashlib.sha256(allp.encode()).hexdigest()[:8]


# ---------------------------------------------------------------- extraction
THINK_RE = re.compile(r"<think>.*?(</think>|\Z)", re.S | re.I)   # an unclosed <think> runs to the end
RULES_RE = re.compile(r"<rules>(.*?)</rules>", re.S | re.I)


class ExtractError(Exception):
    pass


def extract_rules(output):
    """Text inside the LAST <rules>...</rules> block, ignoring any <think> section
    (including one that was cut off before </think>, so a draft there is never taken).
    A missing, unclosed or empty block raises ExtractError (graded as a parse error)."""
    if not isinstance(output, str):
        raise ExtractError("output is not text")
    blocks = RULES_RE.findall(THINK_RE.sub("", output))
    if not blocks:
        raise ExtractError("no <rules>...</rules> block")
    text = blocks[-1].strip()
    if not text:
        raise ExtractError("empty <rules> block")
    return text


# ---------------------------------------------------------------- grading one output
_PARSED = {}


def _task_trees(task_id):
    if task_id not in _PARSED:
        t = TASKS_A[task_id]
        _PARSED[task_id] = (check.A.parse_rules("\n".join(t["old"]), check.FACTS),
                            check.A.parse_rules("\n".join(t["new"]), check.FACTS),
                            check.A.parse_condition(t["scope"], check.FACTS))
    return _PARSED[task_id]


def grade_output(task_id, notation, output, lenient=True):
    """Extract + grade one raw model output. Never raises.
    Returns {"outcome": pass|fail|could_not_verify|parse_error, "score", "wrong_inside",
             "changed_outside", "error"}."""
    try:
        text = extract_rules(output)
    except ExtractError as e:
        return {"outcome": "parse_error", "score": 0, "wrong_inside": False,
                "changed_outside": False, "error": str(e)}
    old, new, scope = _task_trees(task_id)
    r = check.grade_answer(old, new, scope, text, notation, lenient=lenient)
    return {"outcome": r["outcome"], "score": r["score"],
            "wrong_inside": r.get("in") == "counterexample",
            "changed_outside": r.get("out") == "counterexample",
            "error": r.get("error")}


# ---------------------------------------------------------------- example-copy check
def example_only_rules(task_id, ex_id):
    """Rules the example changes or adds that the task neither has nor needs."""
    _, ex_new_changed = changed_rules(ex_id)
    return ex_new_changed - ruleset(task_id, "old") - ruleset(task_id, "new")


def copied_example_rule(task_id, notation, output, ex_id, lenient=True):
    """True if the answer contains a rule that appears only in the example's changed
    rules and is not needed by the task (compared by content, ignoring IDs).
    Answers that can't be parsed count as False. Near-copies (an example rule
    rewritten a little) are not detected."""
    try:
        text = extract_rules(output)
        if lenient:
            text = check.strip_code_fence(text)
        parser = check.A if notation == "A" else check.B
        rules = parser.parse_answer(text, check.FACTS, lenient=lenient) if notation == "A" \
            else parser.parse_answer(text, check.FACTS)
    except Exception:
        return False
    return bool({check.canon_rule(r) for r in rules} & example_only_rules(task_id, ex_id))


def example_of(rec):
    """Which worked example a record's prompt showed."""
    return rec.get("example") or example_task_for(rec["task"])


# ---------------------------------------------------------------- report
def report(records):
    """records: dicts with model, task, notation, output and (optionally) example.
    Grades each in strict and lenient mode and returns the report as markdown text."""
    rows = {}
    for rec in records:
        for mode in ("strict", "lenient"):
            g = grade_output(rec["task"], rec["notation"], rec["output"], lenient=(mode == "lenient"))
            key = (rec["model"], rec["notation"], mode, rec["task"])
            c = rows.setdefault(key, {"n": 0, "parse_error": 0, "pass": 0, "wrong_inside": 0,
                                      "changed_outside": 0, "could_not_verify": 0, "copied": 0,
                                      "examples": set()})
            ex = example_of(rec)
            c["examples"].add(ex)
            c["copied"] += copied_example_rule(rec["task"], rec["notation"], rec["output"], ex,
                                               lenient=(mode == "lenient"))
            c["n"] += 1
            c["parse_error"] += g["outcome"] == "parse_error"
            c["pass"] += g["outcome"] == "pass"
            c["wrong_inside"] += g["wrong_inside"]
            c["changed_outside"] += g["changed_outside"]
            c["could_not_verify"] += g["outcome"] == "could_not_verify"

    pct = lambda a, n: f"{100 * a / n:.0f}%" if n else "-"
    out = ["# Baseline results", "",
           "Failures can be both wrong inside the scope and changed outside it, so those two columns can overlap.",
           "Flags: ALL PASS or ALL FAIL means every sample of that task got the same score, which gives a training run nothing to learn from.",
           "Strict mode accepts the exact syntax only; lenient mode also accepts the six format variants (a code fence around the answer, in both notations, plus five Notation A rewrites).",
           "Example: the worked example shown in that task's prompt (E1 to E3 are the dedicated examples; a task id means the v1 prompts, which used graded tasks).",
           "Copied example rule: answers containing a rule that appears only in the example's changed rules and that the task does not need (exact content match, so near-copies are not counted).", ""]
    order = {t: i for i, t in enumerate(TASK_IDS)}
    for model in sorted({k[0] for k in rows}):
        out += [f"## {model}", "",
                "| Notation | Mode | Task | Example | Samples | Parse errors | Pass | Wrong inside scope | Changed outside scope | Could not verify | Copied example rule | Flag |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        keys = sorted((k for k in rows if k[0] == model), key=lambda k: (k[1], k[2] != "strict", order.get(k[3], 99)))
        for k in keys:
            c = rows[k]
            flag = "ALL PASS" if c["pass"] == c["n"] else ("ALL FAIL" if c["pass"] == 0 else "")
            out.append(f"| {k[1]} | {k[2]} | {k[3]} | {', '.join(sorted(c['examples']))} | {c['n']} | "
                       f"{pct(c['parse_error'], c['n'])} | {pct(c['pass'], c['n'])} | "
                       f"{c['wrong_inside']} | {c['changed_outside']} | {c['could_not_verify']} | {c['copied']} | {flag} |")
        out += ["", "| Notation | Mode | Samples | Parse errors | Overall pass rate | Answers with a copied example rule | Tasks flagged ALL PASS / ALL FAIL |",
                "|---|---|---|---|---|---|---|"]
        for notation in NOTATIONS:
            for mode in ("strict", "lenient"):
                ks = [k for k in keys if k[1] == notation and k[2] == mode]
                if not ks:
                    continue
                n = sum(rows[k]["n"] for k in ks)
                pe = sum(rows[k]["parse_error"] for k in ks)
                ps = sum(rows[k]["pass"] for k in ks)
                ap = sum(rows[k]["pass"] == rows[k]["n"] for k in ks)
                af = sum(rows[k]["pass"] == 0 for k in ks)
                cp = sum(rows[k]["copied"] for k in ks)
                out.append(f"| {notation} | {mode} | {n} | {pct(pe, n)} | {pct(ps, n)} | {cp} | {ap} / {af} |")
        out.append("")
        if TASK_IDS != list(HANDWRITTEN_IDS):          # generated tasks: hundreds of rows, so also sum by kind
            out += ["| Notation | Mode | Kind of change | Tasks | Samples | Parse errors | Pass |", "|---|---|---|---|---|---|---|"]
            for notation, mode in sorted({k[1:3] for k in keys}):
                for kind in sorted({TASKS_A[k[3]]["kind"] for k in keys}):
                    cs = [rows[k] for k in keys if k[1:3] == (notation, mode) and TASKS_A[k[3]]["kind"] == kind]
                    n = sum(c["n"] for c in cs)
                    out.append(f"| {notation} | {mode} | {kind} | {len(cs)} | {n} | "
                               f"{pct(sum(c['parse_error'] for c in cs), n)} | {pct(sum(c['pass'] for c in cs), n)} |")
            out.append("")
    return "\n".join(out)
