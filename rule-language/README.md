# Rule-language design (AMEND-SMT)

Start with language.md (the facts and the language), then recommendation.md.

To rerun the checks: `pip install z3-solver`, then `python check.py` (the output is in check_output.txt). Add `--write-b` to regenerate tasks_B.json from tasks_A.txt.

Last run (2026-12-20): 68 answers graded across 11 tasks, plus malformed-answer, format-variant and timeout cases; problems: 0. The slowest solver call took under 20 ms, against a 5000 ms limit.

| File | Contents |
|---|---|
| facts_A.txt, facts.json | The 13 facts with their ranges (Notation A and JSON) |
| tasks_A.txt, tasks_B.json | 11 tasks (T1 to T8 basic, H1 to H3 hard) |
| notation_a.py, notation_b.py | Parsers. `parse_answer()` checks the length, depth and character limits first, then turns any failure into ParseError. Notation A also rewrites 5 harmless format variants before parsing (`lenient=False` turns this off) |
| to_z3.py | Shared translation to Z3 |
| check.py | Task checks plus `grade_answer()`, the prototype grading function (never raises; uses a 5 s Z3 timeout) |
| check_output.txt | Output of the last run |

Known and deferred: the base rules repeat across tasks, and H1 to H3 share one base policy. The task generator will deal with that.
