"""Export AMEND-SMT tasks as Harbor task folders.

One task = one Harbor task folder = one RL environment:

    <task>/
      instruction.md        the exact prompt the model sees in training, plus where to save the reply
      task.toml             Harbor settings and metadata (domain, split, kind, tier)
      environment/Dockerfile  python image with z3-solver; the model writes /workspace/answer.txt
      tests/test.sh         runs grade.py and writes the reward to /logs/verifier/reward.txt
      tests/grade.py        the Z3 grader (same code and same lenient-format rules as training)
      tests/task.json       the task, including the scope and the intended new rules (hidden from the model)
      tests/<grader files>  check.py, notation_a.py, notation_b.py, to_z3.py and the domain's facts
      solution/solve.sh     writes the reference answer

The model's reply is graded exactly as in training: the last <rules>...</rules> block, a <think> section
ignored, Z3 checks (a) correct inside the amendment's scope, (b) unchanged outside it. Reward is 1 for a
verified pass, 0 otherwise (wrong, unparsable, or not verifiable within the 5 s Z3 limit).

Usage:
    python3 export_harbor.py --out harbor_tasks --starter          # 12 train + 12 eval starter set
    python3 export_harbor.py --out harbor_tasks --file F.jsonl --count N --split-name train|eval
"""
import argparse, hashlib, json, os, random, shutil, stat, sys

import harness

HERE = os.path.dirname(os.path.abspath(__file__))
GRADER_FILES = ["check.py", "notation_a.py", "notation_b.py", "to_z3.py"]

DOCKERFILE = """FROM python:3.13-slim
RUN pip install --no-cache-dir z3-solver==5.5.0.0
WORKDIR /workspace
"""

TEST_SH = """#!/bin/sh
mkdir -p /logs/verifier
python3 /tests/grade.py > /logs/verifier/reward.txt 2>/dev/null || echo 0 > /logs/verifier/reward.txt
"""

GRADE_PY = '''"""Grade /workspace/answer.txt for this task. Prints the reward (1 or 0) and nothing else.
Same grading as training: last <rules> block, <think> ignored, Z3 with the lenient format rules."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check

HERE = os.path.dirname(os.path.abspath(__file__))
ANSWER = os.environ.get("AMEND_ANSWER", "/workspace/answer.txt")
THINK_RE = re.compile(r"<think>.*?(</think>|\\Z)", re.S | re.I)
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
    old = check.A.parse_rules("\\n".join(task["old"]), check.FACTS)
    new = check.A.parse_rules("\\n".join(task["new"]), check.FACTS)
    scope = check.A.parse_condition(task["scope"], check.FACTS)
    r = check.grade_answer(old, new, scope, blocks[-1].strip(), "A", lenient=True)
    return 1 if r["score"] == 1 else 0


if __name__ == "__main__":
    print(reward())
'''

ADDENDUM = """

HOW TO ANSWER IN THIS ENVIRONMENT
Write your complete reply, exactly as described above (the full updated rule list between <rules> and </rules>, nothing else), to the file /workspace/answer.txt. Only that file is graded.
"""


def toml(task, split_name):
    return f"""version = "1.0"

[task]
name = "amend-smt/{task['id'].lower()}"
version = "1"

[metadata]
difficulty = "{task.get('tier', 'basic')}"
category = "formal-rules"
tags = ["amend-smt", "{split_name}", "{task['domain']}", "{task['kind']}", "{task.get('variant', 'main')}"]
domain = "{task['domain']}"
split = "{task.get('split', '')}"
kind = "{task['kind']}"

[agent]
timeout_sec = 600.0

[verifier]
timeout_sec = 120.0
environment_mode = "shared"
"""


def write(path, text, executable=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    if executable:
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def build_task(task, out_dir, split_name):
    tid = task["id"]
    d = os.path.join(out_dir, tid)
    if os.path.exists(d):
        shutil.rmtree(d)
    prompt = harness.build_prompt(tid, "A")
    write(os.path.join(d, "instruction.md"), prompt.rstrip("\n") + "\n" + ADDENDUM)
    write(os.path.join(d, "task.toml"), toml(task, split_name))
    write(os.path.join(d, "environment", "Dockerfile"), DOCKERFILE)
    write(os.path.join(d, "tests", "test.sh"), TEST_SH, executable=True)
    write(os.path.join(d, "tests", "grade.py"), GRADE_PY)
    keep = {k: task[k] for k in ("id", "domain", "split", "kind", "tier", "variant", "amendment", "scope", "old", "new")
            if k in task}
    write(os.path.join(d, "tests", "task.json"), json.dumps(keep, indent=1, ensure_ascii=False) + "\n")
    for f in GRADER_FILES:
        shutil.copyfile(os.path.join(HERE, f), os.path.join(d, "tests", f))
    # check.py reads facts_A.txt and facts.json next to itself: use this domain's facts under those names
    shutil.copyfile(harness.DOMAIN_IN_USE["facts_file"], os.path.join(d, "tests", "facts_A.txt"))
    shutil.copyfile(harness.DOMAIN_IN_USE["facts_json"], os.path.join(d, "tests", "facts.json"))
    reference = "<rules>\n" + harness.rules_text(tid, "new", "A") + "\n</rules>\n"
    write(os.path.join(d, "solution", "solve.sh"),
          "#!/bin/sh\nmkdir -p /workspace\ncat > /workspace/answer.txt <<'AMEND_SMT_EOF'\n" + reference + "AMEND_SMT_EOF\n",
          executable=True)
    return d


def pick(tasks, count, seed):
    """count tasks spread over kinds (round robin), fixed by seed."""
    rng = random.Random(seed)
    by_kind = {}
    for t in tasks:
        by_kind.setdefault(t["kind"], []).append(t)
    kinds = sorted(by_kind)
    rng.shuffle(kinds)
    for k in kinds:
        rng.shuffle(by_kind[k])
    chosen, i = [], 0
    while len(chosen) < count and any(by_kind.values()):
        k = kinds[i % len(kinds)]
        if by_kind[k]:
            chosen.append(by_kind[k].pop())
        i += 1
    return chosen


def manifest(root):
    rows = []
    for task_dir in sorted(p for p in (os.path.join(r, n) for r, ds, _ in os.walk(root) for n in ds)
                           if os.path.exists(os.path.join(p, "task.toml"))):
        h, n, size = hashlib.sha256(), 0, 0
        for dp, ds, fs in sorted(os.walk(task_dir)):
            ds[:] = sorted(x for x in ds if x != "__pycache__")
            for f in sorted(fs):
                p = os.path.join(dp, f)
                data = open(p, "rb").read()
                h.update(os.path.relpath(p, task_dir).encode() + b"\0" + data)
                n += 1
                size += len(data)
        rows.append({"task": os.path.relpath(task_dir, root), "files": n, "bytes": size, "sha256": h.hexdigest()})
    return rows


STARTER = [  # (jsonl file, split name, folder, count)
    ("tasks_train_lab_safety.jsonl", "train", "train/lab_safety", 4),
    ("tasks_train_library_lending.jsonl", "train", "train/library_lending", 4),
    ("tasks_train_club_membership.jsonl", "train", "train/club_membership", 4),
    ("tasks_heldout_building_access.jsonl", "eval", "eval/building_access", 6),
    ("tasks_heldout_expense_policy.jsonl", "eval", "eval/expense_policy", 6),
]


FULL = [  # whole held-out test sets, and 100 training tasks per domain spread over all four variants
    ("tasks_heldout_building_access.jsonl", "eval", "eval/building_access", 150),
    ("tasks_heldout_expense_policy.jsonl", "eval", "eval/expense_policy", 150),
] + [(f"tasks_train_{d}{suf}.jsonl", "train", f"train/{d}", n)
     for d in ("lab_safety", "library_lending", "club_membership")
     for suf, n in (("", 70), ("_easy", 20), ("_plain", 5), ("_nochange", 5))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="harbor_tasks")
    ap.add_argument("--starter", action="store_true")
    ap.add_argument("--full", action="store_true", help="whole held-out test sets plus 300 training tasks")
    ap.add_argument("--file")
    ap.add_argument("--count", type=int, default=10)
    ap.add_argument("--split-name", default="train")
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    jobs = FULL if a.full else STARTER if a.starter else [(a.file, a.split_name, f"{a.split_name}/{os.path.basename(a.file)[:-6]}", a.count)]
    out = os.path.join(HERE, a.out) if not os.path.isabs(a.out) else a.out
    n = 0
    for fname, split_name, folder, count in jobs:
        tasks = harness.load_tasks_file(os.path.join(HERE, fname))
        for t in pick(tasks, count, a.seed):
            build_task(t, os.path.join(out, folder), split_name)
            n += 1
    json.dump(manifest(out), open(os.path.join(out, "MANIFEST.json"), "w"), indent=1)
    print(f"wrote {n} task folders under {out}")


if __name__ == "__main__":
    main()
