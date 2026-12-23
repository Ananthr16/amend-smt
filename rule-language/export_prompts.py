"""Write every prompt to its own file, one combined file, and a results template.

Run:  python export_prompts.py
Makes:
  prompts/T1_A.txt, prompts/T1_B.txt, ...   one prompt per task and notation
                                            (B prompts are .txt too: they mix English and JSON)
  prompts/all_prompts.md                    all 22 prompts in one file, for copying
  results/results_template.txt              paste each model reply under its header, then run
                                            python grade_results.py results/<your file>.txt
"""
import os
import harness

HERE = os.path.dirname(os.path.abspath(__file__))


def results_template():
    lines = ["model: <write the model name here, e.g. frontier-model-x>",
             "# Paste each full model reply under its header. Leave a section empty to skip it.",
             "# To add more samples of the same prompt, repeat the header (e.g. a second '=== T1 A ===').",
             ""]
    for tid in harness.TASK_IDS:
        for n in harness.NOTATIONS:
            lines += [f"=== {tid} {n} ===", "", ""]
    return "\n".join(lines)


def main():
    pdir, rdir = os.path.join(HERE, "prompts"), os.path.join(HERE, "results")
    os.makedirs(pdir, exist_ok=True)
    os.makedirs(rdir, exist_ok=True)
    combined = [f"# AMEND-SMT baseline prompts ({harness.PROMPT_VERSION}, fingerprint {harness.prompt_set_hash()})", "",
                "Paste each prompt into a fresh chat. Copy the full reply into results/results_template.txt "
                "(save it under a new name) under the matching header.", ""]
    for tid in harness.TASK_IDS:
        for n in harness.NOTATIONS:
            p = harness.build_prompt(tid, n)
            with open(os.path.join(pdir, f"{tid}_{n}.txt"), "w") as f:
                f.write(p)
            combined += [f"## {tid} {n} (worked example {harness.example_task_for(tid)}, prompt fingerprint "
                         f"{harness.prompt_hash(tid, n)})", "", "````text", p.rstrip("\n"), "````", ""]
    with open(os.path.join(pdir, "all_prompts.md"), "w") as f:
        f.write("\n".join(combined))
    with open(os.path.join(rdir, "results_template.txt"), "w") as f:
        f.write(results_template())
    print(f"wrote {2 * len(harness.TASK_IDS)} prompts ({harness.PROMPT_VERSION}, fingerprint {harness.prompt_set_hash()}) "
          f"to prompts/, prompts/all_prompts.md, results/results_template.txt")
    print("worked example per task: " + ", ".join(f"{t}->{e}" for t, e in harness.EXAMPLE_FOR.items()))


if __name__ == "__main__":
    main()
