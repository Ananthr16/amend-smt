# Baseline results

Failures can be both wrong inside the scope and changed outside it, so those two columns can overlap.
Flags: ALL PASS or ALL FAIL means every sample of that task got the same score, which gives a training run nothing to learn from.
Strict mode accepts the exact syntax only; lenient mode also accepts the six format variants (a code fence around the answer, in both notations, plus five Notation A rewrites).

## qwen3.5:4b

| Notation | Mode | Task | Samples | Parse errors | Pass | Wrong inside scope | Changed outside scope | Could not verify | Flag |
|---|---|---|---|---|---|---|---|---|---|
| A | strict | T1 | 8 | 0% | 100% | 0 | 0 | 0 | ALL PASS |
| A | strict | T2 | 8 | 0% | 0% | 8 | 0 | 0 | ALL FAIL |
| A | strict | T3 | 8 | 0% | 88% | 0 | 1 | 0 |  |
| A | strict | T4 | 8 | 0% | 100% | 0 | 0 | 0 | ALL PASS |
| A | strict | T5 | 8 | 0% | 0% | 8 | 0 | 0 | ALL FAIL |
| A | strict | T6 | 8 | 0% | 12% | 7 | 1 | 0 |  |
| A | strict | T7 | 8 | 0% | 0% | 8 | 4 | 0 | ALL FAIL |
| A | strict | T8 | 8 | 0% | 100% | 0 | 0 | 0 | ALL PASS |
| A | strict | H1 | 8 | 0% | 0% | 8 | 8 | 0 | ALL FAIL |
| A | strict | H2 | 8 | 0% | 88% | 1 | 0 | 0 |  |
| A | strict | H3 | 8 | 0% | 0% | 1 | 7 | 0 | ALL FAIL |
| A | lenient | T1 | 8 | 0% | 100% | 0 | 0 | 0 | ALL PASS |
| A | lenient | T2 | 8 | 0% | 0% | 8 | 0 | 0 | ALL FAIL |
| A | lenient | T3 | 8 | 0% | 88% | 0 | 1 | 0 |  |
| A | lenient | T4 | 8 | 0% | 100% | 0 | 0 | 0 | ALL PASS |
| A | lenient | T5 | 8 | 0% | 0% | 8 | 0 | 0 | ALL FAIL |
| A | lenient | T6 | 8 | 0% | 12% | 7 | 1 | 0 |  |
| A | lenient | T7 | 8 | 0% | 0% | 8 | 4 | 0 | ALL FAIL |
| A | lenient | T8 | 8 | 0% | 100% | 0 | 0 | 0 | ALL PASS |
| A | lenient | H1 | 8 | 0% | 0% | 8 | 8 | 0 | ALL FAIL |
| A | lenient | H2 | 8 | 0% | 88% | 1 | 0 | 0 |  |
| A | lenient | H3 | 8 | 0% | 0% | 1 | 7 | 0 | ALL FAIL |
| B | strict | T1 | 8 | 0% | 100% | 0 | 0 | 0 | ALL PASS |
| B | strict | T2 | 8 | 12% | 62% | 1 | 1 | 0 |  |
| B | strict | T3 | 8 | 0% | 25% | 6 | 6 | 0 |  |
| B | strict | T4 | 8 | 12% | 0% | 7 | 7 | 0 | ALL FAIL |
| B | strict | T5 | 8 | 0% | 25% | 6 | 0 | 0 |  |
| B | strict | T6 | 8 | 25% | 0% | 6 | 4 | 0 | ALL FAIL |
| B | strict | T7 | 8 | 50% | 25% | 1 | 1 | 0 |  |
| B | strict | T8 | 8 | 0% | 100% | 0 | 0 | 0 | ALL PASS |
| B | strict | H1 | 8 | 12% | 0% | 7 | 7 | 0 | ALL FAIL |
| B | strict | H2 | 8 | 12% | 38% | 4 | 2 | 0 |  |
| B | strict | H3 | 8 | 25% | 0% | 5 | 2 | 0 | ALL FAIL |
| B | lenient | T1 | 8 | 0% | 100% | 0 | 0 | 0 | ALL PASS |
| B | lenient | T2 | 8 | 12% | 62% | 1 | 1 | 0 |  |
| B | lenient | T3 | 8 | 0% | 25% | 6 | 6 | 0 |  |
| B | lenient | T4 | 8 | 12% | 0% | 7 | 7 | 0 | ALL FAIL |
| B | lenient | T5 | 8 | 0% | 25% | 6 | 0 | 0 |  |
| B | lenient | T6 | 8 | 25% | 0% | 6 | 4 | 0 | ALL FAIL |
| B | lenient | T7 | 8 | 50% | 25% | 1 | 1 | 0 |  |
| B | lenient | T8 | 8 | 0% | 100% | 0 | 0 | 0 | ALL PASS |
| B | lenient | H1 | 8 | 12% | 0% | 7 | 7 | 0 | ALL FAIL |
| B | lenient | H2 | 8 | 12% | 38% | 4 | 2 | 0 |  |
| B | lenient | H3 | 8 | 25% | 0% | 5 | 2 | 0 | ALL FAIL |

| Notation | Mode | Samples | Parse errors | Overall pass rate | Tasks flagged ALL PASS / ALL FAIL |
|---|---|---|---|---|---|
| A | strict | 88 | 0% | 44% | 3 / 5 |
| A | lenient | 88 | 0% | 44% | 3 / 5 |
| B | strict | 88 | 14% | 34% | 2 / 4 |
| B | lenient | 88 | 14% | 34% | 2 / 4 |
