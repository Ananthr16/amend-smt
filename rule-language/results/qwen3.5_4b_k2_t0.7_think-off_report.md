# Baseline results

Failures can be both wrong inside the scope and changed outside it, so those two columns can overlap.
Flags: ALL PASS or ALL FAIL means every sample of that task got the same score, which gives a training run nothing to learn from.
Strict mode accepts the exact syntax only; lenient mode also accepts the six format variants (a code fence around the answer, in both notations, plus five Notation A rewrites).

## qwen3.5:4b

| Notation | Mode | Task | Samples | Parse errors | Pass | Wrong inside scope | Changed outside scope | Could not verify | Flag |
|---|---|---|---|---|---|---|---|---|---|
| A | strict | T1 | 2 | 0% | 100% | 0 | 0 | 0 | ALL PASS |
| A | lenient | T1 | 2 | 0% | 100% | 0 | 0 | 0 | ALL PASS |

| Notation | Mode | Samples | Parse errors | Overall pass rate | Tasks flagged ALL PASS / ALL FAIL |
|---|---|---|---|---|---|
| A | strict | 2 | 0% | 100% | 1 / 0 |
| A | lenient | 2 | 0% | 100% | 1 / 0 |
