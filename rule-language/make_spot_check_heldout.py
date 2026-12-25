"""Pick 12 held-out tasks per domain and lay them out for pasting by hand.

Run:  python make_spot_check_heldout.py
Reads:  tasks_heldout_D.jsonl, for each held-out domain D
Makes, for each domain D:
  spot_check_heldout_D_prompts.md                     the 12 prompts
  spot_check_heldout_D_tasks.jsonl                    the same 12 task lines, for grading (holds the answers: don't paste it)
  results/spot_check_heldout_D_replies_template.txt   paste each reply under its header

No model has a say in the choice: it is one random task (fixed seed) of each of the 12 kinds other than
the three simplest (change_number, add_rule, delete_rule).
"""
import json, os, random
import generator as g
import generator_heldout as held
import harness

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20270301
KINDS = [k for k in g.KIND_TYPE if k not in ("change_number", "add_rule", "delete_rule")]


def choose(domain):
    """{task id: its line in the file}, in file order."""
    lines = open(held.path(domain, "main"), encoding="utf-8").read().splitlines(True)
    tasks = [json.loads(l) for l in lines]
    rng = random.Random(f"{SEED}/{domain}")
    ids = {rng.choice([t["id"] for t in tasks if t["kind"] == k]) for k in KINDS}
    return {t["id"]: l for t, l in zip(tasks, lines) if t["id"] in ids}


def files(domain):
    """{file name: text} for one domain."""
    chosen, base = choose(domain), f"spot_check_heldout_{domain}"
    harness.load_tasks_file(held.path(domain, "main"))
    md = [f"# Held-out spot-check prompts: {domain} ({harness.PROMPT_VERSION}, Notation A)", "",
          f"12 held-out tasks, one of each harder kind, picked at random (seed {SEED}). For evaluation only.", "",
          f"1. Copy results/{base}_replies_template.txt to results/{base}_replies.txt and put the model name on its first line.",
          "2. Paste each prompt below into a fresh chat (only the text inside the box).",
          f"3. Copy the full reply under the matching header in results/{base}_replies.txt.",
          f"4. Run `python grade_results.py results/{base}_replies.txt --tasks-file {base}_tasks.jsonl`.", ""]
    for i in chosen:
        md += [f"## {i} A (prompt fingerprint {harness.prompt_hash(i, 'A')})", "", "````text",
               harness.build_prompt(i, "A").rstrip("\n"), "````", ""]
    replies = ["model: <write the model name here>",
               "# Paste each full model reply under its header. Leave a section empty to skip it.", ""] + [f"=== {i} A ===\n\n" for i in chosen]
    return {f"{base}_prompts.md": "\n".join(md), f"{base}_tasks.jsonl": "".join(chosen.values()),
            os.path.join("results", f"{base}_replies_template.txt"): "\n".join(replies)}


def main():
    for domain in held.DOMAINS:
        for name, body in files(domain).items():
            with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
                f.write(body)
        print(f"{domain}: wrote 12 prompts: {', '.join(choose(domain))}")


if __name__ == "__main__":
    main()
