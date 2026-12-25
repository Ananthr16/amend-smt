# Baseline results

Failures can be both wrong inside the scope and changed outside it, so those two columns can overlap.
Flags: ALL PASS or ALL FAIL means every sample of that task got the same score, which gives a training run nothing to learn from.
Strict mode accepts the exact syntax only; lenient mode also accepts the six format variants (a code fence around the answer, in both notations, plus five Notation A rewrites).
Example: the worked example shown in that task's prompt (E1 to E3 are the dedicated examples; a task id means the v1 prompts, which used graded tasks).
Copied example rule: answers containing a rule that appears only in the example's changed rules and that the task does not need (exact content match, so near-copies are not counted).

## qwen3.5:4b

| Notation | Mode | Task | Example | Samples | Parse errors | Pass | Wrong inside scope | Changed outside scope | Could not verify | Copied example rule | Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | strict | PL001 | E1 | 8 | 12% | 38% | 4 | 0 | 0 | 0 |  |
| A | strict | PL002 | E2 | 8 | 0% | 38% | 5 | 0 | 0 | 0 |  |
| A | strict | PL003 | E1 | 8 | 38% | 38% | 2 | 0 | 0 | 0 |  |
| A | strict | PL004 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | PL005 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | PL006 | E2 | 8 | 0% | 12% | 7 | 2 | 0 | 0 |  |
| A | strict | PL007 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | PL008 | E2 | 8 | 38% | 0% | 5 | 0 | 0 | 0 | ALL FAIL |
| A | strict | PL009 | E1 | 8 | 12% | 0% | 6 | 1 | 0 | 0 | ALL FAIL |
| A | strict | PL010 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | PL011 | E1 | 8 | 38% | 25% | 0 | 3 | 0 | 0 |  |
| A | strict | PL012 | E2 | 8 | 12% | 25% | 5 | 0 | 0 | 0 |  |
| A | strict | PL013 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | PL014 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | PL015 | E1 | 8 | 0% | 12% | 7 | 0 | 0 | 0 |  |
| A | lenient | PL001 | E1 | 8 | 12% | 38% | 4 | 0 | 0 | 0 |  |
| A | lenient | PL002 | E2 | 8 | 0% | 38% | 5 | 0 | 0 | 0 |  |
| A | lenient | PL003 | E1 | 8 | 38% | 38% | 2 | 0 | 0 | 0 |  |
| A | lenient | PL004 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | PL005 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | PL006 | E2 | 8 | 0% | 12% | 7 | 2 | 0 | 0 |  |
| A | lenient | PL007 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | PL008 | E2 | 8 | 38% | 0% | 5 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | PL009 | E1 | 8 | 12% | 0% | 6 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | PL010 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | PL011 | E1 | 8 | 38% | 25% | 0 | 3 | 0 | 0 |  |
| A | lenient | PL012 | E2 | 8 | 12% | 25% | 5 | 0 | 0 | 0 |  |
| A | lenient | PL013 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | PL014 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | PL015 | E1 | 8 | 0% | 12% | 7 | 0 | 0 | 0 |  |

| Notation | Mode | Samples | Parse errors | Overall pass rate | Answers with a copied example rule | Tasks flagged ALL PASS / ALL FAIL |
|---|---|---|---|---|---|---|
| A | strict | 120 | 10% | 46% | 0 | 5 / 3 |
| A | lenient | 120 | 10% | 46% | 0 | 5 / 3 |

| Notation | Mode | Kind of change | Tasks | Samples | Parse errors | Pass |
|---|---|---|---|---|---|---|
| A | lenient | add_rule | 15 | 120 | 10% | 46% |
| A | strict | add_rule | 15 | 120 | 10% | 46% |
