"""Check exported Harbor task folders without Docker, the way Harbor would run them.

For every task folder under the given path it runs solution/solve.sh (writes /workspace/answer.txt) and then
tests/test.sh (writes /logs/verifier/reward.txt) and checks:
  - the reference solution scores 1
  - the old rules unchanged score 0 (unless the task is a no-change task, where they are the right answer)
  - an empty answer, a missing answer, and an answer with no <rules> block score 0
  - the reference with a wrong draft hidden in a <think> section still scores 1 (the last <rules> block counts)
  - the reference inside a code fence still scores 1 (accepted format variant)
  - the reward file always holds exactly 0 or 1
(Agreement with the training grader, harness.grade_output, is checked by check_harbor_matches_training.py.)

Needs write access to /workspace and /logs (run as root in a throwaway container or VM).
Usage: python3 verify_harbor.py harbor_tasks/
"""
import json, os, shutil, subprocess, sys

REWARD = "/logs/verifier/reward.txt"
ANSWER = "/workspace/answer.txt"


def run(task_dir, answer_text=None, use_solution=False):
    for p in ("/workspace", "/logs"):
        shutil.rmtree(p, ignore_errors=True)
    os.makedirs("/workspace")
    for name in ("tests", "solution"):                       # Harbor copies these to /tests and /solution
        shutil.rmtree("/" + name, ignore_errors=True)
        shutil.copytree(os.path.join(task_dir, name), "/" + name)
    if use_solution:
        subprocess.run(["sh", "/solution/solve.sh"], check=True)
    elif answer_text is not None:
        open(ANSWER, "w", encoding="utf-8").write(answer_text)
    subprocess.run(["sh", "/tests/test.sh"], check=True)
    return open(REWARD).read().strip()


def main(root):
    dirs = sorted(os.path.join(dp) for dp, _, fs in os.walk(root) if "task.toml" in fs)
    bad, n = [], 0
    for d in dirs:
        task = json.load(open(os.path.join(d, "tests", "task.json"), encoding="utf-8"))
        tid = task["id"]
        reference = open(os.path.join(d, "solution", "solve.sh"), encoding="utf-8").read().split("<<'AMEND_SMT_EOF'\n")[1].split("AMEND_SMT_EOF")[0]
        old_block = "<rules>\n" + "\n".join(task["old"]) + "\n</rules>\n"
        no_change = task["old"] == task["new"]
        cases = [
            ("reference via solve.sh", dict(use_solution=True), "1"),
            ("old rules unchanged", dict(answer_text=old_block), "1" if no_change else "0"),
            ("empty answer", dict(answer_text=""), "0"),
            ("missing answer file", dict(answer_text=None), "0"),
            ("no rules block", dict(answer_text="The rules are fine as they are."), "0"),
            ("reference after a wrong draft in <think>",
             dict(answer_text="<think>\n" + old_block + "</think>\n" + reference), "1"),
            ("reference in a code fence", dict(answer_text="```\n" + reference + "```\n"), "1"),
        ]
        for label, kw, want in cases:
            got = run(d, **kw)
            n += 1
            if got != want or got not in ("0", "1"):
                bad.append(f"{tid}: {label}: reward {got!r}, wanted {want!r}")
    print(f"{len(dirs)} tasks, {n} checks, {len(bad)} problems")
    for b in bad:
        print("  ", b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "harbor_tasks"))
