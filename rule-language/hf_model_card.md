---
license: mit
base_model: Qwen/Qwen3.5-4B
library_name: peft
tags:
  - lora
  - reinforcement-learning
  - grpo
  - z3
  - formal-rules
---

# AMEND-SMT run 1: LoRA adapter for Qwen3.5-4B

A LoRA adapter (rank 32) for `Qwen/Qwen3.5-4B`, trained with GRPO to **amend a set of formal rules from a plain-English change without breaking anything else**.

**License:** the adapter weights, the code and the task data are released under the MIT license. The base model `Qwen/Qwen3.5-4B` is not covered by this license and is used under its own terms.

## The task

The model receives a working rule set written in a small rule language, plus a plain-English amendment such as "visitors with a staff escort lose their exemption." It must output the complete updated rule set inside a `<rules>` block.

An SMT solver (Z3) grades each answer over all possible inputs:

1. **In scope:** the new rules do what the amendment says wherever it applies.
2. **Out of scope:** the new rules are logically identical to the old rules everywhere else.

A reply scores 1 only if both checks pass. A reply cut off at the length cap scores 0.

## Results

Held-out domains that were never used for training or for choosing this checkpoint, tested once. 150 tasks per domain, 8 replies per task, temperature 0.7.

| Domain | Base Qwen3.5-4B | This adapter (run 1) |
|---|---|---|
| Building access | 0.315 | **0.844** (+/- 0.049) |
| Expense policy | 0.297 | **0.819** (+/- 0.052) |

A second training run with a different seed scored 0.847 and 0.818 on the same tests. The paired gain over the base model is about +0.52 on both domains (95% interval about +/- 0.06).

Known weakness: `replace_exception` tasks (an exemption that "passes from X to Y") are still mostly failed. About 5 to 8% of replies on hard tasks run past the 1,024-token cap and score 0.

## Training

- Algorithm: GRPO (advantage = reward minus the group mean), run on Tinker.
- 100 steps, 16 kept task groups per step, 8 replies per group, groups where all replies tie are dropped.
- Learning rate 1e-5, LoRA rank 32, sampling temperature 1.0, up to 1,024 new tokens.
- Training data: 3,000 generated tasks over three domains (lab safety, library lending, club membership). A separate dev domain (airline baggage) was used only to monitor training.

## Limitations

The tasks are synthetic and built from a modest number of hand-written sentence shapes. This adapter has not been tested on real-world policy documents.

## Code and reproduction

Task generator, grader, training script, evaluation results and Harbor tasks: https://github.com/Ananthr16/amend-smt

## Use

```python
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

base = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3.5-4B")
model = PeftModel.from_pretrained(base, "A-ramkumar-16/amend-smt-qwen3.5-4b-run1")
tok = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B")
```

The exact prompt format is in `harness.py` in the GitHub repository.
