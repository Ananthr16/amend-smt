# Rule-language design (AMEND-SMT)

Start with language.md (the facts and the language), then recommendation.md.

To rerun the checks: `pip install z3-solver`, then `python check.py` (the output is in check_output.txt). Add `--write-b` to regenerate tasks_B.json from tasks_A.txt, or `--write-examples-b` to regenerate examples_B.json.

Last run (2026-12-22, prompts v2): 71 answers graded across 11 tasks and 3 worked examples, plus malformed-answer, format-variant and timeout cases; problems: 0. The slowest solver call took under 20 ms, against a 5000 ms limit.

| File | Contents |
|---|---|
| facts_A.txt, facts.json | The 13 facts with their ranges (Notation A and JSON) |
| tasks_A.txt, tasks_B.json | 11 tasks (T1 to T8 basic, H1 to H3 hard) |
| examples_A.txt, examples_B.json | 3 worked examples (E1 to E3) shown in prompts. They aren't graded, and they share no rule with any task. check.py proves them correct |
| notation_a.py, notation_b.py | Parsers. `parse_answer()` checks the length, depth and character limits first, then turns any failure into ParseError. The grader accepts 6 harmless format variants in lenient mode (see language.md); `lenient=False` turns them off |
| to_z3.py | Shared translation to Z3 |
| check.py | Task checks plus `grade_answer()`, the prototype grading function (never raises; uses a 5 s Z3 timeout). `strip_code_fence()` (variant 6) lives here, so the harness and the grader share it |
| check_output.txt | Output of the last run |
| harness.py | Baseline harness core: worked-example selection, `build_prompt(task, notation)`, prompt fingerprints, `extract_rules()` (text in the last `<rules>` block, ignoring `<think>`; a missing or empty block is a parse error), `grade_output()`, the example-copy check, and the report table |
| export_prompts.py | Writes prompts/T1_A.txt ... prompts/H3_B.txt, prompts/all_prompts.md and results/results_template.txt |
| grade_results.py | Grades a filled-in results template (.txt) or a run_local.py output (.json) and prints and saves the report |
| run_local.py | Sends every prompt to a local Ollama model (k samples, default 8, temperature 0.7), saves raw outputs as it goes, grades them and writes the report. Records when a reply was cut off at --max-tokens. Standard library only |
| check_ollama.py | Preflight check to run before run_local.py: is Ollama answering, which models are installed, is yours one of them, and does one prompt (T1, Notation A) work. Every failure prints a next step. Standard library only |
| test_harness.py, test_harness_output.txt | Tests the harness with known answers, malformed replies and a fake Ollama server (no real model needed) |
| generator.py | Makes new tasks (old rules, amendment, scope, reference answer) from a structured spec and keeps only those that pass every fairness gate |
| domain_lab_safety.py | Everything generator.py knows about lab safety: rule templates, number ranges and English wording. Marked split="train" |
| tasks_generated_lab_safety.jsonl | 300 generated tasks (seed 20261224) |
| tasks_generated_lab_safety_report.md | Counts per type, rejections per gate, 5 random tasks |
| generator_easy.py | Easier variants of the 11 kinds the 4B model scored 0% to 25% on: 3 or 4 rules, a scope with at most 2 conditions, one short sentence. Same gates as generator.py |
| tasks_generated_lab_safety_easy.jsonl, ..._easy_report.md | 99 easy tasks (EZ001 to EZ099, 9 per kind, seed 20261225), and counts per kind and per gate |
| generator_nochange.py | Tasks where the amendment says something the rules already require, so the right answer is the old rules. Has its own gate list |
| tasks_generated_lab_safety_nochange.jsonl, ..._nochange_report.md | 30 no-change tasks (NC001 to NC030, seed 20261226), and counts per form and per gate |
| make_spot_check.py | Writes the three spot-check files below, after checking that the 4B model really failed those tasks 8 out of 8 times |
| spot_check_prompts.md, spot_check_tasks.jsonl, results/spot_check_replies_template.txt | 12 of the 300 tasks to paste into another model by hand, their task lines for grading (these contain the answers), and a file to paste the replies into |
| test_generator.py, test_generator_output.txt | Tests for the three generators, their gates, all the task files and the spot-check files |
| generator_plain.py, tasks_generated_lab_safety_plain.jsonl, ..._plain_report.md | 15 add_rule tasks (PL001 to PL015) whose wording doesn't announce a change |
| check_nochange.py, tasks_generated_lab_safety_nochange_check_report.md | Checks that adding a redundant rule passes in the no-change tasks, and that edits which change behavior fail |
| test_generator_plain.py, test_generator_plain_output.txt | Tests for the two rows above |
| domain_building_access.py, domain_expense_policy.py | The two held-out domains, marked split="heldout" |
| facts_D.txt, facts_D.json, examples_D.txt | Facts and worked examples of held-out domain D (building_access or expense_policy) |
| heldout_wording.py | The English writer the held-out domains share |
| generator_heldout.py | Makes the held-out tasks |
| tasks_heldout_D.jsonl, ..._easy, ..._nochange, ..._plain, and a _report.md for each | 150, 30, 20 and 15 held-out tasks per domain. **For evaluation only** |
| make_spot_check_heldout.py, spot_check_heldout_D_prompts.md, spot_check_heldout_D_tasks.jsonl | 12 held-out tasks per domain to paste by hand. The tasks file holds the answers |
| test_generator_heldout.py, test_generator_heldout_output.txt | Tests for the held-out domains, the split, and that lab safety is unchanged |
| domain_library_lending.py, domain_club_membership.py, domain_airline_baggage.py | Two more training domains (split="train") and the dev domain (split="dev"). Their facts and worked examples are in facts_D.txt, facts_D.json and examples_D.txt |
| generator_newdomains.py | Makes the tasks for those three domains, with the same gates as the held-out ones |
| tasks_dev_airline_baggage.jsonl, ..._report.md | The dev set: 100 tasks, 10 of them no-change (seed 20270601). For deciding when to stop training, **never for training** |
| tasks_trainsample_D.jsonl, ..._report.md | 60 tasks per new training domain, a sample to read (seeds 20270401 and 20270501) |
| make_spot_check_newdomains.py, spot_check_train_D_..., spot_check_dev_airline_baggage_... | 12 tasks per new domain to paste by hand. The _tasks.jsonl file holds the answers |
| measure_capacity.py, capacity_report.md | How many different tasks each domain can give before it repeats itself |
| test_generator_newdomains.py, test_generator_newdomains_output.txt | Tests for the three new domains and the splits, and hashes that show the older files are unchanged |
| generator_train.py | Makes the big training set: about 1,000 tasks for each of the three training domains. The strict wrong_partial gate everywhere, a cap on repeated sentences, and no overlap with any earlier task file |
| train_wording.py, train_domains.py | The extra wording for the training set, and the code that puts it on top of the domain files, which stay as they were |
| tasks_train_D.jsonl, _easy, _plain, _nochange, each with a _report.md | The training set, for D = lab_safety, library_lending and club_membership (ids TL, TB, TC) |
| train_manifest.json | Every training file with its seed, count and kinds |
| variety_report.md | How many different sentences each kind has, near-duplicates, and the words the three domains share |
| test_generator_train.py, test_generator_train_output.txt | Tests for the training set, and hashes that show the older files are unchanged |

## Generated tasks: how to run

```
python generator.py                                                       # remakes the 300 tasks (about a minute)
python test_generator.py                                                  # add --full to also check the file is reproducible
python export_prompts.py --tasks-file tasks_generated_lab_safety.jsonl    # writes prompts/tasks_generated_lab_safety/
python run_local.py qwen3.5:4b --notations A --think off --tasks-file tasks_generated_lab_safety.jsonl --per-kind 4
```

run_local.py builds the prompts itself, so the export step is only needed for reading or pasting them. The easy and no-change files work the same way: pass them to `--tasks-file`. To remake them, run `python generator_easy.py` and `python generator_nochange.py` (under a minute each).

Spot check: `cp results/spot_check_replies_template.txt results/spot_check_replies.txt`, paste the replies in, then `python grade_results.py results/spot_check_replies.txt --tasks-file spot_check_tasks.jsonl`.

`--per-kind 4` runs 60 tasks (4 of each kind); leave it out to run all 300. Generated tasks use the v2 prompt and the worked examples E1 to E3.

generator.py loads a domain only for the purpose its split allows: `train` for lab safety, library lending and club membership, `dev` for airline baggage, `heldout_eval` for the held-out domains. It writes lab-safety tasks only; the other domains have their own generators.

### Held-out domains

The building_access and expense_policy tasks test whether a model trained on lab safety follows amendments in general. **Never train on them, and never use them to filter or tune anything.** generator.py refuses to make tasks from them, and the harness refuses a file that mixes them with training tasks.

```
python generator_heldout.py                                               # remakes all 8 files (a few minutes)
python test_generator_heldout.py                                          # several minutes; --part lab, building_access or expense_policy runs one part
python run_local.py qwen3.5:4b --notations A --think off --tasks-file tasks_heldout_building_access.jsonl
```

The harness reads the domain from the task file and uses that domain's facts, worked examples and opening lines in the prompt. The grading code is the same for every domain.

### More training domains and the dev domain

```
python generator_newdomains.py                                            # remakes the dev set and both samples (a few minutes)
python test_generator_newdomains.py                                       # several minutes; --part files or --part <domain> runs one part
python measure_capacity.py --out <folder> draws                           # then build, exhaust and report (about an hour in all)
python generator_train.py                                                 # remakes the training set, the manifest and variety_report.md (about 15 minutes)
python test_generator_train.py                                            # about an hour; --part files or --part <domain> runs one part, --quick skips remaking the files
```

A task file holds one domain and one split (train, dev or heldout). The harness refuses anything else.

## Baseline harness: how to run

All commands run from this folder. Python 3.9 or newer, plus `pip install z3-solver`.

1. **Prompts for manual runs:** `python export_prompts.py`. Paste each `prompts/<task>_<A|B>.txt` into a fresh chat (or copy from `prompts/all_prompts.md`).
2. **Record the replies:** copy `results/results_template.txt` to a new name (for example `results/frontier_x.txt`), put the model name on the first line, and paste each full reply under its `=== T1 A ===` header. Empty sections are skipped. Repeat a header to add more samples.
3. **Grade them:** `python grade_results.py results/frontier_x.txt`. This prints the report and saves `results/frontier_x_report.md`. Pass several files to put several models in one report.
4. **Local model (on your Mac):** see "Running qwen3.5:4b locally" below. Options: `--k 8 --temperature 0.7 --max-tokens 4096 --think on|off --tasks T1,H2 --notations A,B`. Raw outputs go to `results/<model>_k8_t0.7_think-<on|off|default>_p<prompt fingerprint>.json`, and the report goes next to that file. Re-running the same command resumes an interrupted run, but only reuses samples whose prompt fingerprint matches the current prompts.
5. **Check the harness itself:** `python test_harness.py`.

The report gives, per model, notation, mode (strict and lenient) and task: samples, parse-error rate, pass rate, failures wrong inside the scope, failures that changed things outside the scope, and could-not-verify. It also names the worked example each task's prompt showed, and counts answers that copied a rule only the example needed. Finally it gives an overall pass rate per notation, and flags ALL PASS / ALL FAIL tasks, which give a training run nothing to learn from.

Each prompt holds the facts with their ranges, the rule syntax, one worked example (E1, E2 or E3, named in the prompt), the current rules, the amendment and the answer format. It never holds the intended answer, the scope or anything about grading. A and B prompts are worded the same apart from the syntax and the one A-only precedence sentence; test_harness.py checks this.

### Prompt versions

- **v1** (2026-12-22, first qwen3.5:4b run): this version used graded tasks as worked examples, mostly T1. **`results/qwen3.5_4b_k8_t0.7_think-off.json` was made with the v1 prompts.** It is kept unchanged as the v1 baseline. grade_results.py labels it "(v1 prompts)", so it is never pooled with newer results.
- **v2** (current, fingerprint 794e1325): two changes, both because of what the v1 run showed.
  1. **Dedicated worked examples.** In v1, T1's change (peroxide test every 6 months becomes every 3) leaked into answers: in H1, 4 of 8 Notation A answers copied it into an unrelated rule. v2 shows one of three dedicated examples, E1 to E3, chosen by code (`harness.example_problems`). The rule the example edits must not appear in the task's current rules. The example's changed or added rules must not appear in the task's rules or its answer. The task's needed rules must not appear in the example. The example must show a different kind of change than the task. No example is used more than 4 times. The graded tasks couldn't meet these rules for every task (no graded task qualifies as H2's example), so I wrote the dedicated examples. Each one uses rules and thresholds that appear in no task.
  2. **Precedence sentence** (Notation A only): "and binds tighter than or; when you mix them, use parentheses." In v1, a T7 answer wrote `is_flammable or is_peroxide_former and not in_fume_hood`, which doesn't mean what the model intended.

## Running qwen3.5:4b locally

1. **Preflight:** `python check_ollama.py qwen3.5:4b --think off`. It checks that Ollama answers at localhost:11434, lists your models, confirms qwen3.5:4b is installed, and sends the T1 prompt once. It then shows the reply, whether the model thought first, the time taken and whether the reply was cut off. If anything fails, it says what to do next.
2. **Small first run:** `python run_local.py qwen3.5:4b --tasks T1 --notations A --k 2 --think off`. This makes 2 calls; check that the report looks sensible.
3. **Full run:** `python run_local.py qwen3.5:4b --think off`. That's 11 tasks × 2 notations × 8 samples = 176 calls.
4. **Optional thinking run:** `python run_local.py qwen3.5:4b --think on --max-tokens 8192`. It goes to its own results file, because the thinking setting is part of the file name.
5. **A-only rerun with the v2 prompts:** `python run_local.py qwen3.5:4b --notations A --k 8 --think off`. This writes `results/qwen3.5_4b_k8_t0.7_think-off_p794e1325.json` and leaves the v1 file alone.

**Thinking mode:** qwen3.5:4b thinks by default. Ollama returns the thinking separately from the answer, and the harness only ever grades the answer: text after any `<think>` section, including one that was cut off before `</think>`. Thinking tokens count toward `--max-tokens`. A reply cut off while still thinking has no answer, so it scores as a parse error, and run_local.py marks it `CUT OFF` and counts these at the end. If that happens, rerun with a larger `--max-tokens` (8192 or 16384) and a new `--out`, or use `--think off`.

Last harness test (2026-12-22, prompts v2): ALL HARNESS CHECKS PASSED (see test_harness_output.txt).

Known and deferred: the base rules repeat across tasks, and H1 to H3 share one base policy. The task generator will deal with that.
