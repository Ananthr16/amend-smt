# AMEND-SMT

Training a small language model with reinforcement learning (GRPO) to **amend formal rules from a plain-English change, without breaking anything else**, graded by an SMT solver.

**Status: early work in progress (started December 2026).** Nothing here is a result yet.

## The task

The model is given:

1. a working set of formal rules (for example, lab-safety testing rules written as logic formulas), and
2. a plain-English amendment, such as: *"Peroxide-forming solvents must now be tested every 3 months instead of 6, except in sealed ampoules."*

It must output the updated rules.

## How answers are graded

An SMT solver (Z3) checks two things over **all possible inputs**, not a handful of test cases:

- **In scope:** the new rules do what the amendment says wherever the amendment applies.
- **Out of scope:** the new rules are logically identical to the old rules everywhere the amendment does not apply.

Both checks must pass for full credit. Keeping them separate lets us measure collateral damage on its own.

## Plan

- Build a task generator that produces rule sets and amendments with a known correct answer.
- Create 10+ training and 10+ evaluation tasks in [Harbor](https://www.harborframework.com/) format, with held-out rule domains for evaluation.
- Measure baselines (a small open model and a frontier model) before training.
- Train a small open model with GRPO and evaluate it on held-out tasks.
- Report the results, the spend, and everything needed to reproduce them.

## Repository layout (planned)

```
LOGBOOK.md     daily progress log
tasks/         Harbor-format training and evaluation tasks
generator/     task generator and ground-truth builder
grader/        solver-based checker
training/      GRPO training scripts and settings
results/       baselines, evaluations, and the final report
```

## License

MIT. See [LICENSE](LICENSE).
