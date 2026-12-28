"""Grade /workspace/answer.txt for this task. Prints the reward (1 or 0) and nothing else.
Same grading as training: last <rules> block, <think> ignored, Z3 with the lenient format rules."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check

HERE = os.path.dirname(os.path.abspath(__file__))
ANSWER = os.environ.get("AMEND_ANSWER", "/workspace/answer.txt")
THINK_RE = re.compile(r"<think>.*?(</think>|\Z)", re.S | re.I)
RULES_RE = re.compile(r"<rules>(.*?)</rules>", re.S | re.I)


def reward():
    task = json.load(open(os.path.join(HERE, "task.json"), encoding="utf-8"))
    try:
        output = open(ANSWER, encoding="utf-8", errors="replace").read()
    except OSError:
        return 0
    blocks = RULES_RE.findall(THINK_RE.sub("", output))
    if not blocks or not blocks[-1].strip():
        return 0
    old = check.A.parse_rules("\n".join(task["old"]), check.FACTS)
    new = check.A.parse_rules("\n".join(task["new"]), check.FACTS)
    scope = check.A.parse_condition(task["scope"], check.FACTS)
    r = check.grade_answer(old, new, scope, blocks[-1].strip(), "A", lenient=True)
    return 1 if r["score"] == 1 else 0


if __name__ == "__main__":
    print(reward())
