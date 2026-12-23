# AMEND-SMT rule language: facts and notation (one page)

## The situation: 13 facts

A **situation** is one person doing one piece of lab work. A **rule set** is a list of rules, and a situation is **compliant** when every rule holds. A chemical can carry several hazards at once, so each hazard is its own true/false fact.

| Fact | Type | Allowed values | Meaning |
|---|---|---|---|
| is_flammable | true/false | | The chemical is flammable |
| is_corrosive | true/false | | The chemical is corrosive |
| is_toxic | true/false | | The chemical is toxic |
| is_peroxide_former | true/false | | The chemical can form explosive peroxides |
| quantity_ml | whole number | 0 to 20000 | Amount handled, in mL |
| in_fume_hood | true/false | | Work is done inside a fume hood |
| eye_protection | one of | none, safety_glasses, splash_goggles | Eye protection worn |
| working_alone | true/false | | Nobody else is in the lab |
| after_hours | true/false | | Outside normal hours |
| supervisor_approval | true/false | | The supervisor has approved this work in advance |
| training_months_ago | whole number | 0 to 120 | Months since the last safety training |
| container_opened | true/false | | The container has been opened |
| months_since_peroxide_test | whole number | 0 to 120 | Months since the last peroxide test |

"No hazardous chemical" means all four hazard facts are false. The rules are based on common practice (OSHA 29 CFR 1910.1450 and 1910.133, typical university lab manuals). The numbers are typical values, simplified.

## Declaring facts (part of the language)

```
fact is_toxic: bool
fact quantity_ml: int 0..20000
fact eye_protection: one of none, safety_glasses, splash_goggles
```
The ranges are part of the meaning. The checker only considers situations inside them, so nothing can turn on a negative amount or a 500-month gap.

## Writing rules

```
rule R1: training_months_ago <= 12
rule R4: if is_toxic and (quantity_ml > 10 or is_peroxide_former) then in_fume_hood
```
- **Comparisons:** a true/false fact on its own (`in_fume_hood`) or `== true/false`. A one-of fact can use `==` or `!=` with one of its options. A whole-number fact can use `== != < <= > >=` with a whole number.
- **Combining:** `and`, `or`, `not`, and parentheses. A rule is either one condition or `if <condition> then <condition>`.
- **Rule IDs** are only labels. Answers are compared by what the rules mean, never by ID, order or wording.
- **JSON form (Notation B):** the same tree. Each comparison is `{"fact","op","value"}`, and conditions combine with `{"all":[…]}`, `{"any":[…]}` and `{"not":…}`. A rule is `{"id","if","then"}`.

**Limits:** an answer over 5000 characters (20000 for JSON), with more than 30 rules, nested more than 12 deep (40 brackets for JSON), or containing control characters scores 0 before parsing.

**Accepted variants** (lenient mode, rewritten before parsing; decided 2026-12-20 and 2026-12-22). There are six:
1. `True`/`False`
2. A quoted option such as `"splash_goggles"`, only right after `fact ==`/`!=`, and only if it is one of that fact's options
3. One trailing period per line
4. `&&`/`||`
5. Uppercase `AND`/`OR`/`NOT`
6. A code fence around the whole answer inside `<rules>`, in both notations: one opening line (```` ``` ````, ```` ```rules ````, ```` ```text ```` or ```` ```json ````) and one closing ```` ``` ```` line are removed, nothing else.

Everything else outside the grammar scores 0, including a fence on one side only and prose inside the block. Strict mode accepts none of the six.

## What it can and can't say

**Can:** any rule built from and/or/not and if-then over comparisons between one fact and a fixed value. That covers numeric limits, exceptions, exceptions to exceptions, a chemical with several hazards at once, and new or deleted rules.

**Can't:**
- Compare two facts with each other, or do arithmetic (for example `quantity_ml > 2 * limit`)
- Have rules that refer to other rules, or priorities and defaults ("unless another rule says otherwise")
- Handle several chemicals or people in one situation
- Express time order ("tested before opening")
- Use facts that aren't declared. An unknown fact or option makes the answer unparseable.
