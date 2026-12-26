# Training set: lab_safety, easy tasks

**Training split.** Made by generator_train.py. The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, both ways round. The gates use a solver; no model has seen these tasks.

550 tasks, seed 20271002. 806 candidates were built to get them. Gate runs graded 31468 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| interaction | overlap_relaxation | 68 | 110 | 62% |
| precedence | hazard_overrides_exemption | 66 | 87 | 76% |
| change_exception | remove_exception | 66 | 102 | 65% |
| interaction | two_coordinated_changes | 66 | 76 | 87% |
| interaction | cross_cutting_extension | 66 | 101 | 65% |
| precedence | priority_swap | 16 | 39 | 41% |
| interaction | shared_exemption | 66 | 89 | 74% |
| change_exception | exception_to_exception | 58 | 70 | 83% |
| change_exception | replace_exception | 31 | 31 | 100% |
| delete_rule | delete_rule | 12 | 16 | 75% |
| interaction | linked_rule_exception | 35 | 85 | 41% |

Rules per task: 3 rules: 315, 4 rules: 235.
Worked example in the prompt: E1: 184, E2: 183, E3: 183.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 0 | 0 |  |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 0 | 0 |  |
| wrong_everywhere | 2 | 2 | both rules dropped altogether: pass |
| wrong_partial | 254 | 254 | the change made only when supervisor_approval: pass |
| wrong_off_by_one | 5 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 0 | 0 |  |

By kind ("any" counts):

| Kind | wrong_everywhere | wrong_partial | wrong_off_by_one |
|---|---|---|---|
| overlap_relaxation | 0 | 42 | 0 |
| hazard_overrides_exemption | 0 | 21 | 0 |
| remove_exception | 0 | 36 | 0 |
| two_coordinated_changes | 0 | 10 | 0 |
| cross_cutting_extension | 0 | 35 | 3 |
| priority_swap | 0 | 23 | 0 |
| shared_exemption | 2 | 21 | 2 |
| exception_to_exception | 0 | 12 | 0 |
| replace_exception | 0 | 0 | 0 |
| delete_rule | 0 | 4 | 0 |
| linked_rule_exception | 0 | 50 | 0 |

## Dropped before the gates

These candidates never reached the gates. Repeat cap: 2 tasks already had this amendment, numbers and rule names aside. Same edit: the duplicate gate, over this set and every task saved before. Like a saved task: the old rules or the amendment match a task saved before, numbers aside (and rule names, for the amendment).

| Kind | Planned | Made | Repeat cap | Same edit | Like a saved task | Same old rules | Failed 6 times |
|---|---|---|---|---|---|---|---|
| overlap_relaxation | 50 | 68 | 0 | 150 | 0 | 0 | 0 |
| hazard_overrides_exemption | 50 | 66 | 0 | 136 | 0 | 0 | 0 |
| remove_exception | 50 | 66 | 3 | 283 | 0 | 0 | 0 |
| two_coordinated_changes | 50 | 66 | 0 | 712 | 0 | 0 | 0 |
| cross_cutting_extension | 50 | 66 | 0 | 125 | 0 | 0 | 0 |
| priority_swap | 50 | 16 | 0 | 2799 | 0 | 0 | 136 |
| shared_exemption | 50 | 66 | 0 | 152 | 0 | 0 | 0 |
| exception_to_exception | 50 | 58 | 0 | 2039 | 0 | 0 | 0 |
| replace_exception | 50 | 31 | 0 | 722 | 0 | 0 | 0 |
| delete_rule | 50 | 12 | 4 | 2621 | 3 | 0 | 0 |
| linked_rule_exception | 50 | 35 | 0 | 2973 | 1 | 1 | 187 |
| **all** | 550 | 550 | 7 | 12712 | 4 | 1 | 323 |

## 5 random tasks

### TL0039 (shared_exemption, 3 rules)

**Amendment:** If the person is not working alone, the lab waives the fume-hood requirement for peroxide formers and also the fume-hood rule for flammable chemicals.

**Scope:** `not working_alone`

```diff
- rule R1: if is_flammable then in_fume_hood
  rule R2: if is_flammable and not in_fume_hood then eye_protection == splash_goggles
- rule R3: if is_peroxide_former then in_fume_hood
+ rule R1: if is_flammable and working_alone then in_fume_hood
+ rule R3: if is_peroxide_former and working_alone then in_fume_hood
```

### TL0289 (two_coordinated_changes, 4 rules)

**Amendment:** The maximum in the safety-training requirement for flammable chemicals grows from 24 months to 36 months, except that it is only 3 months if the person is working alone.

**Scope:** `is_flammable and training_months_ago > 3`

```diff
  rule R1: if is_peroxide_former then not container_opened
- rule R2: if is_flammable then training_months_ago <= 24
  rule R3: eye_protection != none
  rule R4: if is_toxic and container_opened then quantity_ml <= 8000
+ rule R2: if is_flammable then training_months_ago <= 36
+ rule R5: if is_flammable and working_alone then training_months_ago <= 3
```

### TL0481 (two_coordinated_changes, 3 rules)

**Amendment:** The lab allows 500 mL under the quantity limit for flammable chemicals where it allowed 1000 mL, but keeps 1000 mL whenever the chemical is toxic.

**Scope:** `is_flammable and quantity_ml > 500`

```diff
  rule R1: eye_protection != none
- rule R2: if is_flammable then quantity_ml <= 1000
  rule R3: if is_corrosive then training_months_ago <= 18
+ rule R2: if is_flammable and not is_toxic then quantity_ml <= 500
+ rule R4: if is_flammable and is_toxic then quantity_ml <= 1000
```

### TL0581 (remove_exception, 3 rules)

**Amendment:** The lab insists on the fume-hood requirement for corrosive chemicals if the person is not working alone, too.

**Scope:** `is_corrosive and not working_alone`

```diff
- rule R1: if is_corrosive and working_alone then in_fume_hood
  rule R2: if is_corrosive then not working_alone
  rule R3: if is_peroxide_former and after_hours then supervisor_approval
+ rule R1: if is_corrosive then in_fume_hood
```

### TL0778 (overlap_relaxation, 3 rules)

**Amendment:** After last week's incident review, every time the supervisor has given advance approval, the only chemicals still under the quantity limit for chemicals that are corrosive or peroxide formers are peroxide formers, whether or not they are also corrosive.

**Scope:** `supervisor_approval and not is_peroxide_former`

```diff
- rule R1: if is_corrosive or is_peroxide_former then quantity_ml <= 500
  rule R2: if is_toxic and training_months_ago > 12 then supervisor_approval
  rule R3: if is_peroxide_former and not supervisor_approval then months_since_peroxide_test <= 6
+ rule R1: if is_peroxide_former or (is_corrosive and not supervisor_approval) then quantity_ml <= 500
```

