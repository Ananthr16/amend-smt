# Logbook

Daily record of progress on AMEND-SMT. Newest entries at the bottom. Entries for days missed are backfilled later and marked as such.

## 2026-12-05 (Fri)
- Joined the program Slack workspace and posted an introduction in the team channel.

## 2026-12-11 (Thu) — pilot start
- Pilot period began (30 days, due 2027-01-10). Funding: $500 grant.
- Read the track instructions. Chose the **capabilities track**: post-train a small open model with GRPO to improve one capability and show the gain on an evaluation I build. Requirements noted: 10+ training and 10+ evaluation environments in Harbor format, statistically significant gain (> 5%), public MIT-licensed repo, report, logbook.
- Reviewed the reference example project (Connect 4 tactics with GRPO): exact solver-based grader, a task generator, a held-out test set, and a comparison against a frontier model.
- Decided on the idea: **AMEND-SMT**. The model gets formal rules plus a plain-English amendment and must update the rules correctly without breaking anything else. A Z3 solver grades both "correct in scope" and "unchanged out of scope".
- Searched for prior work. Found close neighbors but not this exact combination (to verify and cite properly): RL for writing access-control policies from scratch (RAISE, arXiv 2609.33796), AutoCedar (arXiv 2607.03656), counterexample-based policy repair (CloudFix, arXiv 2512.09957).
- Posted the preliminary idea in the team channel.
- Call with Prof. Ranjit Jhala (UCSD) about the idea. He said he had no ideas or specific advice on it.

## 2026-12-13 (Sun)
- Emailed Ivan Chub (program contact) with the idea and three questions: fit for the track, what to change, related work.

## 2026-12-14 (Mon)
- Ivan replied in the team channel: the idea sounds interesting and he sees no red flags.
- Ivan's email: no capacity for deep support during the pilot; keep posting in-depth updates in Slack; first step is to create a few sample tasks and see how frontier models and the chosen base model do.

## 2026-12-15 (Tue)
- Replied to Ivan to say thanks and that I will start with sample tasks and baselines.

## 2026-12-17 (Thu)
- Requested the $500 funded project card in the team channel (waiting for a reply).
- Created this repository, the README, the MIT license and this logbook.
- Next: define the rule language and the grader; write 10 to 20 sample tasks in one domain (lab safety); run a frontier model and the small base model on them to see how hard they are.

## 2026-12-18 to 2026-12-21 (backfilled on 2026-12-22; days not separately recorded)
- Planned the next phase: rule language, sample tasks and baselines.
- Spoke with professors about which kinds of tasks give a good learning signal for reinforcement learning (neither always solved nor always failed), to guide how I write and filter tasks.

## 2026-12-20 (Sun)
- Built the rule language: 13 facts, two notations (custom text and JSON), parsers and a shared translation to Z3.
- Wrote 11 sample tasks in lab safety (8 basic, 3 hard) and the checker that grades answers with Z3: correct inside the amendment's scope, unchanged outside it.
- Pushed the rule-language folder to the repo.
- Posted a progress update in the team channel.

## 2026-12-22 (Tue)
- Hardened the parser and grader (input limits, solver timeout, harmless format variants) and built a test harness (105 checks, all passing). An independent check of the grader against Z3 over 49,500 evaluations found no mismatches.
- Ran the base model (qwen3.5:4b, locally): 44% overall on the first prompts. Found the worked example was leaking into answers, rebuilt the prompts with three separate examples, and reran: 47% overall.
- Ran a frontier model (ChatGPT 6.3 Astra, Extra High): 11 of 11 tasks pass, including the three the small model always fails. The tasks are solvable, and the grader accepted a correct answer written differently from mine.
- Posted the baseline update in the team channel. Received the $500 funded project card.
- Next: task generator, two held-out rule domains, small GRPO pilot on Qwen3.5-4B.

## 2026-12-23 (Wed) — not separately recorded
- No separate record for this day. The task generator and fairness checks were built over Dec 23 and 24 and are described under Dec 24.

## 2026-12-24 (Thu)
- Built the task generator for lab safety: each task comes from one structured spec, so the English amendment, the scope and the reference answer all agree. Fifteen task kinds, 300 tasks.
- Added fairness checks, following Ivan's reply that tasks must have no false positives or false negatives: the reference answer must pass; near-miss wrong answers (unchanged rules, wrong everywhere, wrong in part, off by one) must fail; equivalent rewrites and harmless format variants must pass. Candidates that fail any check are dropped.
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
