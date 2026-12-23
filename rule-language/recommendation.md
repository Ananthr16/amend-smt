# Rule language: recommendation (revised 2026-12-20)

**Use Notation A** (the small custom notation). Its conditions are a subset of Python expression syntax, so Python's own parser does most of the work. The facts and the language are written up in **language.md**.

## Files

| File | What it is |
|---|---|
| language.md | One page: facts, types, ranges, the notation, and what it can and can't say |
| facts_A.txt / facts.json | The 13 facts with ranges, in Notation A and in JSON. The checker confirms the two match |
| tasks_A.txt | 11 tasks: 8 basic (the 6 requested kinds + cross-cutting redefinition + no change) and 3 hard |
| tasks_B.json | The same tasks in JSON. Generated from tasks_A.txt (`check.py --write-b`), then parsed separately and proven equivalent |
| notation_a.py, notation_b.py, to_z3.py | Parsers and the Z3 translation |
| check.py, check_output.txt | The prototype check and its full output |

## Z3 results (check_output.txt)

These hold for all 11 tasks:
- The fact declarations in A and B are identical.
- The old rules, new rules and scope mean the same thing in A and in B.
- The new rules are identical to the old ones outside the scope.
- The new rules differ from the old ones inside the scope. For T8, the no-change task, they correctly do not differ.
- The new rules can be met.

68 answers were graded, and every verdict came out as expected. 43 of them are answers to the 11 tasks:
- All 11 intended answers pass.
- 6 correct answers written differently from mine also pass: an `or` form, renumbered and reordered rules, deleting a rule that's already covered by another, an added rule that's already implied, and (twice) separate rules instead of an edit.
- All 26 deliberately wrong answers fail, each with a counterexample situation.

The other 25 test the grader itself: malformed and oversized answers, formatting variants, and a solver timeout. See `check_output.txt`.

## Comparison

| | Notation A | Notation B (JSON) |
|---|---|---|
| Readability | Reads like the policy | One rule is 4 or more nested objects |
| Expresses all 11 tasks | Yes, no workarounds | Yes, no workarounds |
| Length of an answer | 250 to 660 characters | 2.5 to 2.9 times longer compact, about 5 times longer indented |
| 4B model writing it | Conditions are plain Python boolean expressions; only `rule R1:` and `if … then` are new | The model knows JSON, but this layout is just as new to it; long, deeply nested output means more ways to make mistakes |
| Parser (non-blank lines) | 89, including fact declarations | 46 (fact declarations are plain JSON) |
| Shared Z3 code | 46 lines | same |

Caveats:
- This hasn't been tested on the model yet. Before you commit to A, give the base model 10 prompts in each notation and count parse failures.
- JSON's real advantage is constrained decoding, if Tinker supports it. I haven't checked that.

## What changed in this revision

- **Fact ranges are declared in the language** (`fact quantity_ml: int 0..20000`) and used by the checker.
- **`chemical_class` is replaced by four true/false hazard facts.** This matters: H3's trap (a chemical that is both toxic and corrosive) and T7's trap ("add a rule saying peroxide formers are flammable") only exist because hazards can overlap.
- **Rules are compared by content.** Grading has always been by meaning. Now the output also reports rules removed or added by content, ignoring IDs, and a renumbered, reordered answer is shown to pass.
- **T8 is a no-change amendment.** Its sanity check expects no difference, and the correct answer is the unchanged rules.
- **Hard tier H1 to H3**, each with 8 or 9 rules: an exception to an exception, one sentence that needs two coordinated edits, and a narrow relaxation where overlapping hazards and another rule (supervisor approval) both matter.

## Open decisions (with my recommendation)

1. Rules can't refer to each other. Keep them flat; interactions are already handled by checking meaning (T6, H3).
2. Format strictness: **decided (b)**. Five harmless variants are rewritten before parsing; a code fence inside `<rules>` was added as a sixth on 2026-12-22 (see language.md). The grader logs when a rewrite fires, and strict mode stays available so strict and lenient parse rates can be reported separately.
3. The model writes the full rule list, not a list of edits.
4. Rule IDs must be unique but aren't graded.
5. Don't require minimal edits. Log the content diff (`-x +y`) as a diagnostic.
6. No `in` operator for the pilot; `or` covers it.
7. The task generator must pass the three sanity checks. A no-change task flips the "differs inside scope" check.
8. One chemical per situation for the pilot.
9. The fact list is fixed per domain and shown in every prompt, with its ranges.
10. Tier mix for training: mostly basic tasks, with hard tasks held back for evaluation or added later in training. Include roughly 1 no-change task in 10.
