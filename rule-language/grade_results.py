"""Grade model replies and print the report.

Run:  python grade_results.py results/my_model.txt [more files ...] [--out results/report.md]
      add --tasks-file tasks_generated_lab_safety.jsonl for answers to generated tasks
Accepts:
  .txt  the filled-in results template (from export_prompts.py), for manual runs
  .json the raw-output file written by run_local.py
Each reply goes through the same path as everything else: take the text in the
last <rules> block, then grade it with grade_answer(), in strict and lenient mode.
"""
import json, os, re, sys
import harness

HEADER_RE = re.compile(r"^=== (\w+) ([AB]) ===\s*$")


def load_txt(path):
    """Read the filled-in template. Empty sections are skipped (not graded)."""
    model, records, cur, buf = "unnamed-model", [], None, []

    def flush():
        if cur and "\n".join(buf).strip():
            records.append({"model": model, "task": cur[0], "notation": cur[1], "output": "\n".join(buf)})

    for line in open(path, encoding="utf-8").read().splitlines():
        m = HEADER_RE.match(line)
        if m:
            flush()
            cur, buf = (m.group(1), m.group(2)), []
        elif cur is None:
            if line.startswith("model:"):
                model = line.split(":", 1)[1].strip() or model
        else:
            buf.append(line)
    flush()
    unknown = {r["task"] for r in records} - set(harness.TASK_IDS)
    if unknown:
        sys.exit(f"{path}: unknown task ids {sorted(unknown)}")
    return records


def load_json(path):
    """A run_local.py file. Samples from older prompts are labelled as such, so they are
    never pooled with current ones: v1 files (no prompt fingerprints) get the model name
    plus " (v1 prompts)" and the example the v1 prompts used."""
    data = json.load(open(path, encoding="utf-8"))
    out = []
    for s in data["samples"]:
        if "output" not in s:                  # samples that errored (no output) are skipped
            continue
        if "prompt_hash" not in s:
            model, ex = data["model"] + " (v1 prompts)", harness.LEGACY_V1_EXAMPLES.get(s["task"], "T1")
        elif s["prompt_hash"] != harness.prompt_hash(s["task"], s["notation"]):
            model, ex = f"{data['model']} (prompts {s.get('prompt_version', '?')}, {s['prompt_hash']})", s.get("example")
        else:
            model, ex = data["model"], s.get("example")
        out.append({"model": model, "task": s["task"], "notation": s["notation"],
                    "output": s.get("output") or "", "example": ex})
    return out


def load(path):
    return load_json(path) if path.endswith(".json") else load_txt(path)


def main(argv):
    out = None
    if "--out" in argv:
        i = argv.index("--out")
        out = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if "--tasks-file" in argv:
        i = argv.index("--tasks-file")
        harness.load_tasks_file(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    if not argv:
        sys.exit(__doc__)
    records = [r for p in argv for r in load(p)]
    if not records:
        sys.exit("no filled-in answers found")
    text = harness.report(records)
    print(text)
    out = out or os.path.splitext(argv[0])[0] + "_report.md"
    with open(out, "w") as f:
        f.write(text)
    print(f"\nsaved {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
