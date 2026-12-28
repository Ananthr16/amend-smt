"""Harbor grader vs training grader: on extra candidate answers (reference, old rules, reference with the last
rule dropped, reference with a rule duplicated, reference with its rules reversed) both must give the same 0/1.
Usage: python3 check_harbor_matches_training.py harbor_tasks/"""
import json, os, subprocess, sys
import harness

root = sys.argv[1] if len(sys.argv) > 1 else "harbor_tasks"
SRC = {"train/lab_safety": "tasks_train_lab_safety.jsonl", "train/library_lending": "tasks_train_library_lending.jsonl",
       "train/club_membership": "tasks_train_club_membership.jsonl",
       "eval/building_access": "tasks_heldout_building_access.jsonl", "eval/expense_policy": "tasks_heldout_expense_policy.jsonl"}
bad = n = 0
for folder, fname in SRC.items():
    harness.load_tasks_file(fname)
    for tid in sorted(os.listdir(os.path.join(root, folder))):
        d = os.path.join(root, folder, tid)
        task = json.load(open(os.path.join(d, "tests", "task.json")))
        new, old = task["new"], task["old"]
        cands = {"reference": new, "old": old, "drop_last": new[:-1] or new, "dup_first": new + new[:1], "reversed": new[::-1]}
        for label, rules in cands.items():
            text = "<rules>\n" + "\n".join(rules) + "\n</rules>"
            open("/tmp/ans.txt", "w").write(text)
            h = subprocess.run([sys.executable, os.path.join(d, "tests", "grade.py")], capture_output=True, text=True,
                               env={**os.environ, "AMEND_ANSWER": "/tmp/ans.txt"}).stdout.strip()
            t = harness.grade_output(tid, "A", text, lenient=True)["score"]
            n += 1
            if str(int(t)) != h:
                bad += 1
                print("MISMATCH", tid, label, "harbor", h, "training", t)
print(f"{n} comparisons, {bad} mismatches")
sys.exit(1 if bad else 0)
