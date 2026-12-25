"""Pick 12 generated tasks that the 4B model never got right and lay them out for pasting by hand.

Run:  python make_spot_check.py
Reads:  tasks_generated_lab_safety.jsonl and the 4B results file (RESULTS below)
Makes:
  spot_check_prompts.md                       the 12 prompts, exactly the ones the 4B model got
  spot_check_tasks.jsonl                      the same 12 task lines, for grading (holds the answers: don't paste it)
  results/spot_check_replies_template.txt     paste each reply under its header, then run
      python grade_results.py results/spot_check_replies.txt --tasks-file spot_check_tasks.jsonl
"""
import json, os
import harness

HERE = os.path.dirname(os.path.abspath(__file__))
TASKS = os.path.join(HERE, "tasks_generated_lab_safety.jsonl")
RESULTS = os.path.join(HERE, "results", "qwen3.5_4b_k8_t0.7_think-off_tasks_generated_lab_safety_pf0de7cee.json")
CHOSEN = {"overlap_relaxation": ("G026", "G072", "G074"), "hazard_overrides_exemption": ("G055", "G082", "G127"),
          "remove_exception": ("G009", "G023"), "two_coordinated_changes": ("G012", "G094"),
          "cross_cutting_extension": ("G018", "G042")}


def check_choice(tasks, samples):
    """Every chosen task must have failed all 8 samples, on the prompt we are about to write out."""
    for kind, ids in CHOSEN.items():
        for tid in ids:
            mine = [s for s in samples if s["task"] == tid and s["notation"] == "A"]
            got = [harness.grade_output(tid, "A", s["output"])["outcome"] for s in mine]
            if tasks[tid]["kind"] != kind or len(got) != 8 or "pass" in got:
                raise SystemExit(f"{tid}: not an ALL FAIL {kind} task ({got})")
            if any(s["prompt_hash"] != harness.prompt_hash(tid, "A") for s in mine):
                raise SystemExit(f"{tid}: the prompt has changed since the 4B run")


def main():
    lines = {json.loads(l)["id"]: l for l in open(TASKS, encoding="utf-8")}
    tasks = {t["id"]: t for t in harness.load_tasks_file(TASKS)}
    check_choice(tasks, json.load(open(RESULTS, encoding="utf-8"))["samples"])
    ids = sorted(i for group in CHOSEN.values() for i in group)
    with open(os.path.join(HERE, "spot_check_tasks.jsonl"), "w", encoding="utf-8") as f:
        f.writelines(lines[i] for i in ids)
    md = [f"# Spot-check prompts ({harness.PROMPT_VERSION}, Notation A)", "",
          "12 of the generated lab-safety tasks. The 4B model failed all 8 tries on each of them.", "",
          "1. Copy results/spot_check_replies_template.txt to results/spot_check_replies.txt and put the model name on its first line.",
          "2. Paste each prompt below into a fresh chat (only the text inside the box).",
          "3. Copy the full reply under the matching header in results/spot_check_replies.txt.",
          "4. Run `python grade_results.py results/spot_check_replies.txt --tasks-file spot_check_tasks.jsonl`.", ""]
    for i in ids:
        md += [f"## {i} A (prompt fingerprint {harness.prompt_hash(i, 'A')})", "", "````text",
               harness.build_prompt(i, "A").rstrip("\n"), "````", ""]
    with open(os.path.join(HERE, "spot_check_prompts.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    with open(os.path.join(HERE, "results", "spot_check_replies_template.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(["model: <write the model name here>",
                           "# Paste each full model reply under its header. Leave a section empty to skip it.", ""]
                          + [f"=== {i} A ===\n\n" for i in ids]))
    print(f"wrote {len(ids)} prompts to spot_check_prompts.md: {', '.join(ids)}")


if __name__ == "__main__":
    main()
