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
