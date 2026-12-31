# AMEND-SMT

Training a small language model with reinforcement learning (GRPO) to **amend formal rules from a plain-English change, without breaking anything else**, graded by an SMT solver.

**Status (2026-12-28):** two training runs finished. Held-out accuracy of Qwen3.5-4B rose from about 0.30 to about 0.83 on two policy domains it never saw in training. The report is still being written.

## The task

The model is given:

1. a working set of formal rules (for example, building-access rules written as logic formulas), and
2. a plain-English amendment, such as: *"Visitors with a staff escort lose their exemption."*

It must output the complete updated rules inside a `<rules>` block.

## How answers are graded

An SMT solver (Z3) checks two things over **all possible inputs**, not a handful of test cases:

- **In scope:** the new rules do what the amendment says wherever the amendment applies.
- **Out of scope:** the new rules are logically identical to the old rules everywhere the amendment does not apply.

A reply scores 1 only if both checks pass, otherwise 0. A reply cut off at the length cap scores 0. Answers that are logically correct but written differently from the reference are accepted. Keeping the two checks separate lets us measure collateral damage on its own.

## Results

Qwen3.5-4B, LoRA rank 32, trained with GRPO on Tinker for 100 steps per run. Trained on three domains (lab safety, library lending, club membership); one more domain (airline baggage) was used only to monitor training. The two held-out domains were never used for training, filtering or choosing a checkpoint, and each was tested once per run: 150 tasks, 8 replies per task, temperature 0.7. Intervals are 95%.

| Held-out domain | Base model | Run 1 | Run 2 (different seed) |
|---|---|---|---|
| Building access | 0.315 (+/- 0.062) | **0.844** (+/- 0.049) | **0.847** (+/- 0.046) |
| Expense policy | 0.297 (+/- 0.059) | **0.819** (+/- 0.052) | **0.818** (+/- 0.048) |

Larger untrained models from the same family, on the same tasks and settings (thinking off for all models):

| Held-out domain | Qwen3.5-9B | Qwen3.5-397B-A17B | Trained 4B (run 1 / run 2) |
|---|---|---|---|
| Building access | 0.395 (+/- 0.066) | 0.700 (+/- 0.069) | 0.844 / 0.847 |
| Expense policy | 0.334 (+/- 0.063) | 0.661 (+/- 0.072) | 0.819 / 0.818 |

The trained 4B model beats the untrained 397B model by about +0.14 to +0.16 (paired 95% interval about +/- 0.07). The 397B model does better than our runs on `replace_exception` tasks (0.40 against 0.06 and 0.24 on building access). Models were run with thinking off, so larger models with thinking on may score higher. No frontier API model was tested.

**Run 3 (targeted at `replace_exception`, a negative result overall).** Same recipe as run 1, except 4 of the 16 groups per step came only from `replace_exception` tasks, with 16 replies each. It learned that kind (training reward 0.00 to 0.27, against 0.06 to 0.09 in runs 1 and 2), and on the held-out domains `replace_exception` rose to 0.34 / 0.45 (run 1: 0.06 / 0.21). But everything else got worse: overall 0.662 (building access) and 0.643 (expense policy), about 0.18 below runs 1 and 2 (paired 95% interval about +/- 0.06), with `exception_to_exception` and `hazard_overrides_exemption` dropping sharply and 7% to 8% of replies cut off. Final dev score 0.693 against 0.843 and 0.873. Run 3 is not used as the headline model.

**Runs 4 and 5 (the same idea again, to find out why run 3 was worse).** Run 4 repeated run 3 with a different seed and was paused and resumed once from its own step-30 checkpoint; its final dev score was 0.757 and it was not tested on the held-out domains. Run 5 used the run 1 recipe plus 4 `replace_exception` groups of 16 replies per step (20 groups per step, default retries, no resume). Final dev score 0.787. Tested once on the held-out domains: 0.761 (+/- 0.055) on building access and 0.752 (+/- 0.053) on expense policy, below runs 1 and 2. `replace_exception` rose to 0.66 / 0.64 (run 1: 0.06 / 0.21; untrained 397B: 0.40 / 0.51), but `priority_swap` fell to 0.15 / 0.41 (run 1: 0.99 / 0.94) and `two_coordinated_changes` to 0.28 / 0.35 (run 1: 0.84 / 0.66). Runs 3, 4 and 5 all show the same damage, so it comes from the extra focus groups and not from run 3's retry setting or run 4's resume.

Failure analysis on run 5's training replies (steps 81 to 100, training tasks only): 132 of 135 failed `priority_swap` replies changed one rule where the reference changes two (the winning rule is loosened, and the losing rule needs "and not" the other condition). 58 of 98 failed `two_coordinated_changes` replies also made only one edit. `replace_exception` is a one-edit task, so the extra practice appears to have taught the model to make one edit and stop. This is an inference from the pattern, not a tested cause. Failures on `hazard_overrides_exemption` are not explained by edit count. Run 1 and run 2 remain the headline models.

The paired gain over the base 4B model is about +0.52 on both domains in both runs (95% interval about +/- 0.06). Each run cost about $18 on Tinker.

Known weaknesses:

- Tasks where an exemption passes from one condition to another (`replace_exception`) are still mostly failed. The model tends to keep the old exemption and add the new one.
- 5% to 8% of replies run past the 1,024-token cap and score 0. Most of them contain a correct-looking answer followed by extra text.
- The tasks are synthetic and built from a modest number of hand-written sentence shapes. The adapter has not been tested on real policy documents.

Trained adapter (run 1): https://huggingface.co/A-ramkumar-16/amend-smt-qwen3.5-4b-run1

## Repository layout

Everything lives in `rule-language/`.

| Path | What it is |
|---|---|
| `language.md`, `notation_a.py`, `notation_b.py`, `to_z3.py`, `check.py` | The rule language, parsers, translation to Z3, and the grader |
| `domain_*.py`, `generator*.py` | Five policy domains and the task generators. Each task comes from one structured spec, so the amendment, the scope and the reference answer agree. Every task passes fairness gates (reference passes; wrong and near-miss answers fail; harmless rewrites pass) |
| `tasks_*.jsonl` | Task files: 3,000 training tasks, the dev set, and the held-out sets (`tasks_heldout_*`, **for evaluation only**) |
| `train_grpo.py`, `keep_running.sh` | GRPO training and evaluation on Tinker, with resume support |
| `runs/` | Logs and results of every run: per-step training logs, dev scores, rollouts, held-out evaluations |
| `export_harbor.py`, `verify_harbor.py`, `harbor_tasks/` | Export to [Harbor](https://www.harborframework.com/) format. `harbor_tasks/` holds 24 starter tasks; `export_harbor.py --full` writes all 600 (300 train, 300 eval) |
| `harbor_manifest_full.json` | A SHA-256 for every one of the 600 Harbor tasks |
| `test_*.py`, `test_*_output.txt` | Tests and their last output |
| `README.md` (in that folder) | File-by-file guide |

`LOGBOOK.md` in this folder's parent is the daily log.

## Reproduce

Requires Python 3.12, a Tinker account, and `z3-solver` (the exact version is pinned in `setup_mac.sh`). Run from `rule-language/`.

```
./setup_mac.sh                      # makes .venv and installs dependencies
# put your key in tinker_key.env as TINKER_API_KEY=...   (this file is gitignored; never commit it)
.venv/bin/python check_tinker.py    # confirms the connection

# tests (no network needed)
.venv/bin/python test_generator_train.py --quick
.venv/bin/python train_grpo.py train --name test --steps 2 --dry-run

# baseline and held-out evaluation
.venv/bin/python train_grpo.py eval --name base-building --file tasks_heldout_building_access.jsonl --k 8

# training (about $18)
./keep_running.sh run1 100
.venv/bin/python train_grpo.py eval --name run1-building --file tasks_heldout_building_access.jsonl --k 8 --model-path <tinker:// sampler path from runs/run1/checkpoint_final.json>
```

Settings used: learning rate 1e-5, LoRA rank 32, training temperature 1.0, up to 1,024 new tokens, 16 kept groups of 8 replies per step, task mix main 5 / easy 7 / plain 3 / no-change 1, seeds 20261226 (run 1) and 20261227 (run 2). Training data is regenerated deterministically from fixed seeds; `train_manifest.json` lists every file with its seed and count.

## Held-out rule

Held-out tasks must never be used to train, filter, or tune anything. The generators and the harness refuse to mix a held-out task file with training tasks.

## License

MIT. See [LICENSE](LICENSE). The base model Qwen3.5-4B is not covered by this license and is used under its own terms.
