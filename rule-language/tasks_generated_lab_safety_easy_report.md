# Easy variants: lab_safety

99 tasks, seed 20261225. 120 candidates were built to get them. Gate runs graded 3154 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| interaction | overlap_relaxation | 9 | 9 | 100% |
| precedence | hazard_overrides_exemption | 9 | 9 | 100% |
| change_exception | remove_exception | 9 | 10 | 90% |
| interaction | two_coordinated_changes | 9 | 9 | 100% |
| interaction | cross_cutting_extension | 9 | 10 | 90% |
| precedence | priority_swap | 9 | 17 | 53% |
| interaction | shared_exemption | 9 | 11 | 82% |
| change_exception | exception_to_exception | 9 | 10 | 90% |
| change_exception | replace_exception | 9 | 10 | 90% |
| delete_rule | delete_rule | 9 | 11 | 82% |
| interaction | linked_rule_exception | 9 | 14 | 64% |

Rules per task: 3 rules: 50, 4 rules: 49.
Worked example in the prompt: E1: 33, E2: 33, E3: 33.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 0 | 0 |  |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 0 | 0 |  |
| wrong_everywhere | 1 | 1 | the rule dropped altogether: pass |
| wrong_partial | 9 | 9 | the new winner extended but the old winner not cut back: pass |
| wrong_off_by_one | 1 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 11 | 11 | same edit as another generated task |

By kind ("any" counts):

| Kind | wrong_everywhere | wrong_partial | wrong_off_by_one | duplicate |
|---|---|---|---|---|
| overlap_relaxation | 0 | 0 | 0 | 0 |
| hazard_overrides_exemption | 0 | 0 | 0 | 0 |
| remove_exception | 0 | 0 | 0 | 1 |
| two_coordinated_changes | 0 | 0 | 0 | 0 |
| cross_cutting_extension | 0 | 1 | 0 | 0 |
| priority_swap | 0 | 7 | 0 | 1 |
| shared_exemption | 0 | 0 | 0 | 2 |
| exception_to_exception | 0 | 0 | 0 | 1 |
| replace_exception | 0 | 0 | 0 | 1 |
| delete_rule | 0 | 0 | 0 | 2 |
| linked_rule_exception | 1 | 1 | 1 | 3 |

## 5 random tasks

### EZ015 (two_coordinated_changes, 4 rules)

**Amendment:** The quantity limit for corrosive chemicals is now 2500 mL instead of 1000 mL, but only 500 mL when the chemical is toxic.

**Scope:** `is_corrosive and quantity_ml > 500`

```diff
  rule R1: eye_protection != none
- rule R2: if is_corrosive then quantity_ml <= 1000
  rule R3: if is_flammable then eye_protection == splash_goggles
  rule R4: if is_peroxide_former then in_fume_hood
+ rule R2: if is_corrosive then quantity_ml <= 2500
+ rule R5: if is_toxic and is_corrosive then quantity_ml <= 500
```

### EZ022 (linked_rule_exception, 3 rules)

**Amendment:** The fume-hood rule for peroxide formers no longer applies when the container has not been opened, but the quantity limit for peroxide formers still applies.

**Scope:** `is_peroxide_former and not container_opened`

```diff
  rule R1: if is_peroxide_former and not in_fume_hood then quantity_ml <= 250
- rule R2: if is_peroxide_former then in_fume_hood
  rule R3: if is_toxic and container_opened then eye_protection == splash_goggles
+ rule R2: if is_peroxide_former and container_opened then in_fume_hood
```

### EZ049 (delete_rule, 4 rules)

**Amendment:** The safety-training rule for toxic chemicals is removed from this policy.

**Scope:** `is_toxic and training_months_ago > 12`

```diff
  rule R1: if is_toxic and container_opened then not working_alone
  rule R2: if is_peroxide_former and container_opened then months_since_peroxide_test <= 6
  rule R3: if is_corrosive then not after_hours
- rule R4: if is_toxic then training_months_ago <= 12
```

### EZ074 (shared_exemption, 3 rules)

**Amendment:** The splash-goggles rule for flammable chemicals and the splash-goggles rule for peroxide formers no longer apply when the amount is 100 mL or less.

**Scope:** `quantity_ml <= 100`

```diff
  rule R1: eye_protection != none
- rule R2: if is_flammable then eye_protection == splash_goggles
- rule R3: if is_peroxide_former then eye_protection == splash_goggles
+ rule R2: if is_flammable and quantity_ml > 100 then eye_protection == splash_goggles
+ rule R3: if is_peroxide_former and quantity_ml > 100 then eye_protection == splash_goggles
```

### EZ095 (two_coordinated_changes, 4 rules)

**Amendment:** The maximum in the peroxide-testing rule for peroxide formers is now 2 months instead of 12 months, but stays at 12 months when the person is working alone.

**Scope:** `is_peroxide_former and months_since_peroxide_test > 2`

```diff
  rule R1: if is_toxic and after_hours then training_months_ago <= 18
- rule R2: if is_peroxide_former then months_since_peroxide_test <= 12
  rule R3: if is_corrosive then not working_alone
  rule R4: if is_toxic and not supervisor_approval then in_fume_hood
+ rule R2: if is_peroxide_former and not working_alone then months_since_peroxide_test <= 2
+ rule R5: if is_peroxide_former and working_alone then months_since_peroxide_test <= 12
```
