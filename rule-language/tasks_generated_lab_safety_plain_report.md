# Plainly worded add_rule tasks: lab_safety

15 tasks, seed 20261227. 20 candidates were built to get them. Gate runs graded 511 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| add_rule | subject | 3 | 6 | 50% |
| add_rule | required | 2 | 3 | 67% |
| add_rule | person | 2 | 2 | 100% |
| add_rule | leading | 2 | 2 | 100% |
| add_rule | must_when | 3 | 4 | 75% |
| add_rule | when_must | 3 | 3 | 100% |

Rules per task: 3 rules: 4, 4 rules: 4, 5 rules: 4, 6 rules: 3.
Worked example in the prompt: E1: 8, E2: 7.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 1 | 1 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 1 | 0 |  |
| wrong_everywhere | 0 | 0 |  |
| wrong_partial | 1 | 0 |  |
| wrong_off_by_one | 0 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 4 | 4 | same edit as one of the original # tasks |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_partial | duplicate |
|---|---|---|---|---|
| subject | 0 | 0 | 0 | 3 |
| required | 1 | 1 | 1 | 0 |
| person | 0 | 0 | 0 | 0 |
| leading | 0 | 0 | 0 | 0 |
| must_when | 0 | 0 | 0 | 1 |
| when_must | 0 | 0 | 0 | 0 |

## 5 random tasks

### PL004 (must_when, 4 rules)

**Amendment:** The work must be done inside a fume hood when the chemical is corrosive.

**Scope:** `is_corrosive`

```diff
  rule R1: if (is_toxic or is_peroxide_former) and after_hours and not supervisor_approval then not working_alone
  rule R2: if container_opened and working_alone and is_flammable then not after_hours
  rule R3: if after_hours and (is_flammable or is_corrosive or is_toxic or is_peroxide_former) and working_alone then training_months_ago <= 24
  rule R4: if is_toxic and training_months_ago > 3 then quantity_ml <= 4000
+ rule R5: if is_corrosive then in_fume_hood
```

### PL005 (subject, 4 rules)

**Amendment:** Peroxide formers in opened containers must have had their last peroxide test at most 12 months ago.

**Scope:** `container_opened and is_peroxide_former`

```diff
  rule R1: if is_peroxide_former then quantity_ml <= 8000
  rule R2: if is_flammable or is_corrosive or is_toxic or is_peroxide_former then supervisor_approval
  rule R3: if is_toxic or is_peroxide_former then not after_hours
  rule R4: if is_toxic then quantity_ml <= 1000
+ rule R5: if container_opened and is_peroxide_former then months_since_peroxide_test <= 12
```

### PL007 (required, 6 rules)

**Amendment:** Advance approval from the supervisor is required for chemicals handled alone that are toxic or a peroxide former.

**Scope:** `working_alone and (is_toxic or is_peroxide_former)`

```diff
  rule R1: if is_flammable then eye_protection == splash_goggles
  rule R2: if is_corrosive then not container_opened
  rule R3: if is_toxic then quantity_ml <= 2500
  rule R4: if working_alone and is_flammable then quantity_ml <= 250
  rule R5: if (is_toxic or is_peroxide_former) and working_alone and container_opened and not supervisor_approval then not after_hours
  rule R6: if is_peroxide_former and after_hours then not container_opened
+ rule R7: if working_alone and (is_toxic or is_peroxide_former) then supervisor_approval
```

### PL009 (leading, 6 rules)

**Amendment:** When the person is working alone, peroxide formers must not be handled after hours.

**Scope:** `is_peroxide_former and working_alone`

```diff
  rule R1: if is_flammable and working_alone then training_months_ago <= 18
  rule R2: if is_corrosive and working_alone and container_opened then quantity_ml <= 2500
  rule R3: if after_hours and (is_toxic or is_peroxide_former) and quantity_ml > 250 then in_fume_hood
  rule R4: if working_alone and container_opened and is_toxic and training_months_ago > 3 then quantity_ml <= 2500
  rule R5: if is_peroxide_former then months_since_peroxide_test <= 12
  rule R6: if after_hours and container_opened and (is_toxic or is_peroxide_former) then not working_alone
+ rule R7: if is_peroxide_former and working_alone then not after_hours
```

### PL011 (required, 3 rules)

**Amendment:** A fume hood is required for toxic chemicals handled after hours, unless the container has not been opened.

**Scope:** `is_toxic and after_hours and container_opened`

```diff
  rule R1: if is_flammable and working_alone and container_opened then not after_hours
  rule R2: if is_corrosive and container_opened then supervisor_approval
  rule R3: if is_flammable then not working_alone
+ rule R4: if is_toxic and after_hours and container_opened then in_fume_hood
```
