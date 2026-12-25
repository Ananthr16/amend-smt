"""One explicit test per no-change task: a redundant rule must pass, every behavior-changing edit must fail.

Run:  python check_nochange.py        reads tasks_generated_lab_safety_nochange.jsonl (never writes it)
                                      and writes tasks_generated_lab_safety_nochange_check_report.md

For each task:
  1. The amendment's statement, added as one more rule, must PASS.
  2. Many single edits are made. Whether an edit changes behavior is decided WITHOUT the grader or the
     solver: both rule sets are evaluated in every situation that could tell them apart (all
     combinations of the true/false facts and eye protection, and every number next to a limit in
     the rules). Every edit that changes behavior must FAIL, and every edit that doesn't must PASS.
Grading is strict (no format fixes).
"""
import ast, collections, itertools, json, os, re, sys
import numpy as np
import check
import generator as g
import generator_nochange as nc
from generator import conj, line, parse, rule_line, tree

HERE = os.path.dirname(os.path.abspath(__file__))
TASKS = os.path.join(HERE, "tasks_generated_lab_safety_nochange.jsonl")
REPORT = os.path.join(HERE, "tasks_generated_lab_safety_nochange_check_report.md")
FACTS = json.load(open(os.path.join(HERE, "facts.json"), encoding="utf-8"))
KINDS = ("rule deleted", "number changed", "condition removed", "condition added", "comparison changed",
         "requirement reversed", "hazard swapped", "rule added", "statement made too broad or too tight")


# ---------------------------------------------------------------- does an edit change behavior?
class Situations:
    """Every situation that could tell the given rule texts apart."""

    def __init__(self, rule_lines):
        numbers = collections.defaultdict(set)
        for f, v in re.findall(r"(\w+) (?:<=|>=|<|>|==|!=) (\d+)", "\n".join(rule_lines)):
            numbers[f].update((int(v) - 1, int(v), int(v) + 1))
        axes = []
        for f, spec in FACTS.items():
            if spec["type"] == "bool":
                axes.append(np.array([False, True]))
            elif spec["type"] == "enum":
                axes.append(np.arange(len(spec["values"])))
            else:
                axes.append(np.array(sorted(v for v in numbers[f] | {0, spec["max"]} if 0 <= v <= spec["max"])))
        self.size = int(np.prod([len(a) for a in axes]))
        self.facts = {f: a.reshape([-1 if i == j else 1 for j in range(len(axes))]) for i, (f, a) in enumerate(zip(FACTS, axes))}
        self.options = {v: i for s in FACTS.values() if s["type"] == "enum" for i, v in enumerate(s["values"])}
        self.cache = {}

    def value(self, node):
        if isinstance(node, ast.BoolOp):
            parts = [self.value(v) for v in node.values]
            out = parts[0]
            for p in parts[1:]:
                out = out & p if isinstance(node.op, ast.And) else out | p
            return out
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return ~self.value(node.operand)
        if isinstance(node, ast.Compare):
            a, b = self.value(node.left), self.value(node.comparators[0])
            return {ast.LtE: np.less_equal, ast.Lt: np.less, ast.GtE: np.greater_equal, ast.Gt: np.greater,
                    ast.Eq: np.equal, ast.NotEq: np.not_equal}[type(node.ops[0])](a, b)
        if isinstance(node, ast.Constant):
            return node.value
        if node.id in ("true", "false"):
            return node.id == "true"
        return self.options[node.id] if node.id in self.options else self.facts[node.id]

    def rule(self, text):
        """Where one rule holds. text: the line without 'rule R1: '."""
        if text not in self.cache:
            if text.startswith("if "):
                a, b = (self.value(ast.parse(p, mode="eval").body) for p in text[3:].split(" then "))
                self.cache[text] = ~a | b
            else:
                self.cache[text] = self.value(ast.parse(text, mode="eval").body)
        return self.cache[text]

    def same(self, a, b):
        """Do two rule sets allow exactly the same situations?"""
        a, b = ({l.split(": ", 1)[1] for l in ls} for ls in (a, b))

        def holds(texts):
            out = np.True_
            for t in sorted(texts):
                out = out & self.rule(t)
            return out
        # Rules in both sets only matter where they all hold, so compare the rest there.
        return not np.any(holds(a & b) & (holds(a - b) ^ holds(b - a)))


# ---------------------------------------------------------------- the edits
def variants(c):
    """Copies of a condition with one comparison changed: (kind, copy)."""
    if c is None:
        return []
    if c[0] == "cmp":
        f, op, v = c[1:]
        if type(v) is int:
            swap = {"<=": "<", "<": "<=", ">": ">=", ">=": ">", "==": "!=", "!=": "=="}
            return [("comparison changed", ("cmp", f, swap[op], v))]
        return []
    if c[0] == "not":
        return [(k, ("not", x)) for k, x in variants(c[1])]
    return [(k, (c[0], c[1][:i] + [x] + c[1][i + 1:])) for i, p in enumerate(c[1]) for k, x in variants(p)]


def edits(dom, task):
    """[(kind, label, answer)]: single edits to the old rules, all kinds in KINDS."""
    ls, old, out = task["old"], parse(task["old"]), []
    hazards, bools = list(dom.hazards), [f for f, s in check.FACTS.items() if s["type"] == "bool"]

    def swap(i, rid, new_line, kind, label):
        out.append((kind, f"{rid}: {label}", ls[:i] + [new_line] + ls[i + 1:]))
    for i, (rid, cond, then) in enumerate(old):
        out.append(("rule deleted", f"{rid} deleted", ls[:i] + ls[i + 1:]))
        for what, left in nc.shorter(cond):
            swap(i, rid, line(rid, left, then), "condition removed", f"'{what}' removed")
        used = g.facts_in(cond) | g.facts_in(then)
        for f in [f for f in bools if f not in used]:
            for v in (True, False):
                atom = tree((f, "==", v))
                swap(i, rid, line(rid, conj([cond, atom]), then), "condition added", f"'{g.text(atom)}' added")
        for part, c in (("if", cond), ("then", then)):
            for k in range(g.nudge(c, -1, 0)[1]):
                for d in (-100, -1, 1, 100):
                    x = g.nudge(c, k, d)[0]
                    a, b = (x, then) if part == "if" else (cond, x)
                    if "-" not in line(rid, a, b):
                        swap(i, rid, line(rid, a, b), "number changed", f"number in '{part}' moved by {d:+d}")
            for kind, x in variants(c):
                swap(i, rid, line(rid, *((x, then) if part == "if" else (cond, x))), kind, f"comparison in '{part}' changed")
        swap(i, rid, line(rid, cond, ("not", then)), "requirement reversed", "requirement reversed")
        text = ls[i]
        for h in [h for h in hazards if h in text]:
            for other in [o for o in hazards if o not in text]:
                swap(i, rid, text.replace(h, other), "hazard swapped", f"{h} replaced by {other}")
    for key, t in dom.topics.items():
        needs = [t.then] if t.then[2] is not None else [(t.then[0], "<=", n) for n in (t.ladder[0], t.ladder[-1])]
        for need in needs:
            for h in (t.subjects or hazards):
                l = line("R99", tree((h, "==", True)), tree(need))
                out.append(("rule added", f"added: {l[10:]}", ls + [l]))
    _, cond, then = parse(["rule N1: " + task["spec"]["statement"]])[0]
    broad = [(f"without '{what}'", line("N1", left, then)) for what, left in nc.shorter(cond)]
    if g.nudge(then, -1, 0)[1]:
        broad.append(("with a number 1 lower", line("N1", cond, g.nudge(then, 0, -1)[0])))
    if then == tree(nc.EYE):
        broad.append(("asking for safety glasses", line("N1", cond, ("cmp", "eye_protection", "==", "safety_glasses"))))
    out += [("statement made too broad or too tight", f"statement added {why}", ls + [l]) for why, l in broad]
    return out


def check_task(dom, task):
    """{'added': outcome of adding the statement, 'changing'/'harmless': edits per kind, 'wrong': problems, ...}"""
    old = parse(task["old"])
    scope = check.A.parse_condition(task["scope"], check.FACTS)
    grade = lambda ls: check.grade_answer(old, old, scope, "\n".join(ls), "A", lenient=False)["outcome"]
    with_statement = task["old"] + ["rule N1: " + task["spec"]["statement"]]
    todo = edits(dom, task)
    world = Situations(with_statement + [l for _, _, ls in todo for l in ls])
    out = {"added": grade(with_statement), "added_same": world.same(task["old"], with_statement), "situations": world.size,
           "changing": collections.Counter(), "harmless": collections.Counter(), "wrong": []}
    if out["added"] != "pass" or not out["added_same"]:
        out["wrong"].append(f"statement added: grader says {out['added']}, same behavior is {out['added_same']}")
    for kind, label, ls in todo:
        same = world.same(task["old"], ls)
        out["harmless" if same else "changing"][kind] += 1
        got = grade(ls) if ls else "fail"
        if got != ("pass" if same else "fail"):
            out["wrong"].append(f"{label}: grader says {got}, but behavior is {'the same' if same else 'different'}")
    return out


def report(tasks, results):
    total = lambda key: sum((r[key] for r in results), collections.Counter())
    changing, harmless = total("changing"), total("harmless")
    added = sum(r["added"] == "pass" and r["added_same"] for r in results)
    bad = [(t["id"], w) for t, r in zip(tasks, results) for w in r["wrong"]]
    out = ["# Redundant-rule and edit check for the no-change tasks", "",
           f"- **The amendment's statement added as an extra rule:** passes in {added} of {len(tasks)} tasks.",
           f"- **Edits that change behavior:** {sum(changing.values())} tried, "
           f"{sum(changing.values()) - sum('behavior is different' in w for _, w in bad)} failed as they should.",
           f"- **Edits that turn out not to change behavior:** {sum(harmless.values())} tried, "
           f"{sum(harmless.values()) - sum('behavior is the same' in w for _, w in bad)} passed as they should.",
           f"- **Mismatches:** {len(bad)}.", "",
           "Whether an edit changes behavior was decided without the grader or the solver, by evaluating both rule sets in every "
           f"situation that could tell them apart ({min(r['situations'] for r in results):,} to "
           f"{max(r['situations'] for r in results):,} per task).", "",
           "## By kind of edit", "", "| Edit | Changes behavior (must fail) | Doesn't (must pass) |", "|---|---|---|"]
    out += [f"| {k} | {changing[k]} | {harmless[k]} |" for k in KINDS]
    out += ["", "## By task", "", "| Task | Statement added | Behavior-changing edits | Failed | Harmless edits | Passed | Result |",
            "|---|---|---|---|---|---|---|"]
    for t, r in zip(tasks, results):
        c, h = sum(r["changing"].values()), sum(r["harmless"].values())
        cw, hw = (sum(f"behavior is {s}" in w for w in r["wrong"]) for s in ("different", "the same"))
        out.append(f"| {t['id']} | {r['added']} | {c} | {c - cw} | {h} | {h - hw} | {'PROBLEM' if r['wrong'] else 'ok'} |")
    if bad:
        out += ["", "## Mismatches", ""] + [f"- {i}: {w}" for i, w in bad]
    return "\n".join(out) + "\n"


def main():
    dom = g.load_domain("lab_safety", "train")
    tasks = [json.loads(l) for l in open(TASKS, encoding="utf-8")]
    results = [check_task(dom, t) for t in tasks]
    text = report(tasks, results)
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write(text)
    print("\n".join(text.splitlines()[:7]))
    print(f"wrote {REPORT}")
    return 1 if any(r["wrong"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
