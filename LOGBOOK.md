# Logbook

Daily record of progress on AMEND-SMT. Newest entries at the bottom. Entries for days missed are backfilled later and marked as such.

## 2026-12-05 (Sat) (written 12-17)
- Joined the program Slack workspace and posted an introduction in the team channel.

## 2026-12-11 (Fri) — pilot start (written 12-17)
- Pilot period began (30 days, due 2027-01-10). Funding: $500 grant.
- Read the track instructions. Chose the capabilities track: post-train a small open model with GRPO to improve one capability and show the gain on a custom evaluation.
- Noted the requirements: 10+ training and 10+ evaluation environments in Harbor format, statistically significant gain (> 5%), public MIT-licensed repository, report and logbook.
- Reviewed the reference example project (Connect 4 tactics with GRPO): exact solver-based grader, task generator, held-out test set and comparison against a frontier model.
- Decided on the idea: AMEND-SMT. The model gets formal rules and a plain-English amendment and must update the rules correctly without changing unrelated behavior.
- Identified Z3 as the solver for grading correctness inside the amendment's scope and preservation outside it.
- Posted the preliminary idea in the team channel.
- Discussed the idea with Prof. Ranjit Jhala (UCSD). He had no specific suggestions.

## 2026-12-12 (Sat) (backfilled 12-28)
- Investigated related work to check the novelty of AMEND-SMT.
- Found close neighbors: RL for writing access-control policies from scratch (RAISE, arXiv 2609.33796), AutoCedar (arXiv 2607.03656) and counterexample-based policy repair (CloudFix, arXiv 2512.09957).
- Proposed distinguishing feature: formally verified natural-language policy amendments that preserve existing behavior outside the requested scope.
- The references still need to be verified and cited properly.

## 2026-12-13 (Sun) (written 12-17)
- Emailed Ivan Chub (program contact) with the idea and three questions: fit for the track, what to change, and related work.

## 2026-12-14 (Mon) (written 12-17)
- Ivan replied in the team channel: the idea sounds interesting and he sees no red flags.
- Ivan's email: limited capacity for detailed support during the pilot. He recommended in-depth progress updates in Slack, and starting with sample tasks and evaluating frontier models and the chosen base model.

## 2026-12-15 (Tue) (written 12-17)
- Replied to Ivan to say thanks and that I would start with sample tasks and baselines.
- Outlined the first project milestones based on his recommendations.

## 2026-12-16 (Wed) (backfilled 12-28)
- Planned the first implementation: the formal rule language and the Z3-based grader.
- Selected lab safety as the first policy domain.
- Outlined the evaluation plan: 10 to 20 sample tasks, a small base model and a frontier model, and use the results to calibrate difficulty.

## 2026-12-17 (Thu) (written 12-17)
- Requested the $500 funded project card in the team channel.
- Created this repository, the README, the MIT license and this logbook.
- Next: implement the rule language and grader, create sample tasks, run baseline evaluations.

## 2026-12-18 (Fri) (backfilled 12-28)
- Planned the structure of the rule language and the solver-based grader.
- Considered how to represent the intended scope of an amendment and how to check that behavior outside it is unchanged.

## 2026-12-19 (Sat) (backfilled 12-28)
- Spoke with professors about which kinds of tasks give a useful learning signal for reinforcement learning.
- Key point: build tasks the base model sometimes solves and sometimes fails, not tasks it always solves or always fails.
- Planned to include different difficulty levels in the first task set.

## 2026-12-20 (Sun)
- Implemented the rule language: 13 facts, two notations (custom text and JSON), parsers for both and a shared translation to Z3.
- Implemented the solver-based checker: correct inside the amendment's scope, unchanged outside it.
- Created 11 sample lab-safety tasks: 8 basic and 3 hard.
- Pushed the rule-language folder to the repo.
- Posted a progress update in the team channel.

## 2026-12-21 (Mon) (backfilled 12-28)
- Reviewed the first parser and grader.
- Planned robustness checks for malformed model outputs, harmless formatting differences and solver behavior.
- Prepared the sample tasks for baseline evaluation.

## 2026-12-22 (Tue)
- Hardened the parser and grader: input limits, solver timeouts and support for harmless formatting variants.
- Built a test harness of 105 checks, all passing. Cross-checked the grader against Z3 over 49,500 evaluations with no mismatches.
- Ran the base model (Qwen3.5-4B, locally): 44% overall on the first prompts. Found the worked example leaking into answers, rebuilt the prompts with three separate examples, and reran: 47% overall.
- Ran a frontier model (ChatGPT 6.3 Astra, Extra High): 11 of 11 tasks pass, including the three the small model always fails. The grader accepted a correct answer written differently from the reference.
- Posted the baseline results in the team channel. Received the $500 funded project card.
- Next: task generator, held-out domains, small GRPO pilot.

## 2026-12-23 (Wed) (backfilled 12-28)
- Implemented a task generator for lab safety. Each task comes from one structured spec, so the English amendment, the formal scope and the reference answer agree. 15 task kinds, 300 tasks.
- Added automated fairness checks, following Ivan's guidance that tasks must have no false positives or false negatives.
- Reference answers, equivalent rewrites and harmless format variants must pass. Wrong and near-miss answers (unchanged rules, wrong changes, partial changes, off-by-one) must fail.
- The generator drops any task that fails a check.

## 2026-12-24 (Thu)
- Generated three additional lab-safety task sets: 99 easier tasks, 30 no-change tasks and 15 plain add-a-rule tasks.
- Evaluated Qwen3.5-4B using eight samples per task:
  - Original set (first 60 tasks): 21% overall, 15 of 60 tasks with mixed outcomes and 38 consistently failed.
  - Easy set: 39% overall, with 35 of 99 tasks mixed.
  - Plain add-a-rule set: 46%.
  - No-change set: 86%.
- Decided to keep no-change tasks at about 10% of the training mix.
- Frontier model spot check on 12 tasks the base model always failed: 12 of 12 pass, so the tasks are solvable and the grader accepts correct answers.
- Built two held-out evaluation domains, building access and expense policy (215 tasks each, same fairness checks).
- Committed the lab-safety generator, the task sets, the baseline results and both held-out domains.

## 2026-12-25 (Fri) (reconstructed on 2026-12-28 from the Dec 26 commit; no commits on this day)
- Added two more training domains, library lending and club membership, so the model sees the same skill in different vocabulary and policy structures.
- Built an airline baggage dev domain (100 tasks) for monitoring training and deciding when to stop.
- Kept the dev domain and both held-out domains separate from all training data.
- Expanded the amendment templates to reduce the risk of overfitting to repeated sentence shapes.
- Worked on generating and validating a larger training set across the three training domains.

## 2026-12-26 (Sat)
- Finished and committed the 3,000-task training set in the early hours of the morning (1,000 each from lab safety, library lending and club membership: 250 main, 550 easy, 100 plain-wording, 100 no-change per domain). No task repeats or closely repeats an earlier one, no amendment pattern appears more than twice, every task passes the fairness checks, and regenerating from the same seeds gives identical files. Earlier task files are unchanged.
- Known limits: each task kind rests on a modest number of hand-written sentence shapes, and a few kinds (for example easy delete-rule in lab safety) have few distinct edits.
- Set up my GitHub account so commits link to my profile, and removed a co-author line from an early commit.
- Read the example project's page and repo (Connect 4+ GRPO) and built a Harbor exporter: 24 starter task folders (12 train, 12 held-out eval) using the same Z3 grader. Reference answers score 1 and wrong answers score 0 on all 24 (168 checks, no problems), and Harbor's own loader accepts every folder.
- Posted a follow-up in the team channel asking whether single-turn tasks count as environments and whether to run a frontier comparison.
- Set up Tinker (account, $100 credit, API key kept out of the repo) and confirmed it connects and samples from Qwen3.5-4B.
- Wrote the GRPO training script. Tested it with a fake sampler, then ran a 3-step real pilot for $0.43.
- Baselines for base Qwen3.5-4B (8 replies per task, temperature 0.7): dev 0.331, building access 0.315, expense policy 0.297.
- Ran training run 1 (100 steps, about $18.64). Dev score rose from 0.357 to 0.843.
- Tested run 1 once on the two held-out domains: building access 0.844, expense policy 0.819.

## 2026-12-27 (Sun) (written 12-28)
- Studied run 1's replies on building access. 5.7% were cut off by the 1,024-token limit, but only 10 of those 68 would have passed otherwise, so the cap costs under 1 point. The weakest task kind is replace_exception (0.07): the model keeps the old exemption and adds the new one instead of swapping.
- Added an option to save every evaluation reply, a restart script that resumes from the last checkpoint, and resume support in the training script.
- Ran training run 2 with a different seed (100 steps, $17.92). Held-out: building access 0.847, expense policy 0.818, matching run 1 within noise. The paired gain over the base model is about +0.52 on both domains (95% interval about +/- 0.06).
- Ivan replied: single-turn tasks count, a frontier comparison is optional but useful, and any materially different task counts as its own environment.
- Read the program's requirements document and the portal, and listed what is left: the report, the public repo and README, a model snapshot, the logbook as a PDF, receipts, and 20+ environments.

## 2026-12-28 (Mon)
- Tested Harbor in Docker on tasks from all five domains. The oracle agent scored 1.0 and a do-nothing agent scored 0 (BA028 failed once only because Docker was still starting).
- Exported 600 Harbor tasks: 300 train and 300 eval, where the eval set is exactly the 300 held-out tasks behind the reported results. All 4,200 checks passed. Made a zip and a checksum manifest.
- Committed and pushed the training code, the run logs and results for both seeds, 24 starter Harbor tasks and the manifest.
- Published run 1's trained weights as a public LoRA adapter on Hugging Face, with a model card stating the MIT license.
- Next: README and reproduction steps, receipts, the report, and asking how to submit.

## 2026-12-30 (Wed)
- Added a bigger-model comparison. Checked Tinker's model list and prices, then added `--base-model` and `--limit` options to the evaluation script (the first run of a larger model was a 10-task trial).
- Ran untrained Qwen3.5-9B and Qwen3.5-397B-A17B once each on the two held-out domains (150 tasks, 8 replies, temperature 0.7, same as the 4B evals). Building access / expense policy: 9B 0.395 / 0.334; 397B 0.700 / 0.661. Trained 4B: 0.844 / 0.819 (run 1) and 0.847 / 0.818 (run 2).
- The trained 4B model beats the 397B model by about +0.14 to +0.16 (paired 95% interval about +/- 0.07). The 397B model does better on replace_exception tasks (0.40 against 0.06 and 0.24 on building access). Thinking was off for all models. Cost about $3.
- Committed the script change, the four result files and the README update.

- Looked at why replace_exception never improved. On training tasks the model also almost never solved them (reward 0.02 to 0.09 across runs 1 and 2), so most 8-reply groups were all zeros and were dropped, leaving almost no learning signal.
- Added a "focus" slot to the training script (extra groups drawn only from one task kind, with bigger groups) and ran training run 3 with it: 4 of 16 groups per step were replace_exception, 16 replies each, otherwise the run 1 recipe. Cost about $12.
- Result: training reward on replace_exception rose from 0.00 to 0.27, but the final dev score was 0.693 (run 1: 0.843, run 2: 0.873). Tested once on the held-out domains: 0.662 (building access) and 0.643 (expense policy), about 0.18 below runs 1 and 2. replace_exception improved (0.34 and 0.45 against 0.06 and 0.21 for run 1) but exception_to_exception and hazard_overrides_exemption dropped sharply and 7% to 8% of replies were cut off. Recorded as a negative result; run 3 is not the headline model.

- Run 4 (same idea as run 3, paused and resumed once from its own step-30 checkpoint, retries set to 2): final dev score 0.757. Not tested on held-out. Both run 3 and run 4 used 2 retries per slot instead of the default 4, and run 4 resumed, so they differ from run 1 in more than the focus groups.
- Run 5 as a clean control: run 1 recipe (default retries, no resume) plus 4 replace_exception groups of 16 replies, 20 groups per step. About 2 hours. Final dev score 0.787 (dev trajectory 0.347, 0.455, 0.517, 0.600, 0.625, 0.642, 0.685, 0.713, 0.725, 0.745, 0.787). The script's cost estimate was $24.78 (real billing is lower).
- Tested run 5 once on the held-out domains: 0.761 (building access) and 0.752 (expense policy), below runs 1 and 2 (0.844 / 0.819 and 0.847 / 0.818). replace_exception 0.66 / 0.64 (run 1: 0.06 / 0.21), but priority_swap 0.15 / 0.41 and two_coordinated_changes 0.28 / 0.35 dropped sharply.
- Run 5 shows the same damage as runs 3 and 4 with the default retries and no resume, so the cause is the extra focus groups. Compared run 5's training replies (steps 81 to 100) with run 1's by task kind: 132 of 135 failed priority_swap replies made one edit where the reference needs two, and 58 of 98 failed two_coordinated_changes replies did the same. Hazard_overrides_exemption failures are not explained by edit count. Runs 1 and 2 stay the headline models; runs 3 to 5 are reported as a negative result with a diagnosis.
- Looked at wrong replace_exception replies from run 1 on building access: the model leaves the old exemption in and adds the new condition (BA020), or adds a new rule and leaves the old one unchanged (BA006).

