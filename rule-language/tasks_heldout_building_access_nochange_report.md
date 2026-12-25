# Held-out no-change tasks: building_access

**Held out: for evaluation only.** Don't train on this file, and don't use it to filter or tune anything. Its tasks were chosen by the gates alone, which use a solver; no model has seen them.

20 tasks, seed 20270103. 55 candidates were built to get them. Gate runs graded 4348 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| no_change | restated | 6 | 12 | 50% |
| no_change | narrower | 5 | 20 | 25% |
| no_change | one_group | 5 | 10 | 50% |
| no_change | weaker_badge | 4 | 13 | 31% |

Rules per task: 3 rules: 5, 4 rules: 5, 5 rules: 5, 6 rules: 5.
Worked example in the prompt: BE1: 7, BE2: 7, BE3: 6.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| implied | 0 | 0 |  |
| statement | 1 | 1 | the case it describes can't happen under the rules |
| no_dead_end | 0 | 0 |  |
| wrong_added_rule | 5 | 4 | a rule added for is_journalist too: pass |
| wrong_deleted_rule | 13 | 10 | # deleted: pass |
| wrong_number | 10 | 3 | nothing to test |
| wrong_condition | 32 | 16 | 'host_confirmed' added to #: pass |
| wrong_replaced_rule | 1 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 6 | 1 | same edit as another generated task |

By kind ("any" counts):

| Kind | statement | wrong_added_rule | wrong_deleted_rule | wrong_number | wrong_condition | wrong_replaced_rule | duplicate |
|---|---|---|---|---|---|---|---|
| restated | 0 | 1 | 2 | 1 | 6 | 0 | 0 |
| narrower | 0 | 2 | 6 | 7 | 12 | 0 | 1 |
| one_group | 0 | 0 | 2 | 1 | 5 | 0 | 0 |
| weaker_badge | 1 | 2 | 3 | 1 | 9 | 1 | 5 |

## 5 random tasks

### BAN002 (narrower, 5 rules)

**Amendment:** If the visitor is a courier and a lockdown is in effect, the group must have 8 people or fewer.

**Scope:** `is_courier and lockdown_active`

```diff
  rule R1: if (is_journalist or is_courier) and lockdown_active then has_escort
  rule R2: if is_journalist then group_size <= 2
  rule R3: if is_courier then visit_minutes <= 90
  rule R4: if is_courier then group_size <= 8
  rule R5: if is_job_applicant and side_entrance then has_escort
```

### BAN005 (one_group, 3 rules)

**Amendment:** The group must have 8 people or fewer if the visitor is a journalist and a lockdown is in effect.

**Scope:** `is_journalist and lockdown_active`

```diff
  rule R1: if is_contractor and lockdown_active and not has_escort then not carrying_camera
  rule R2: if (is_contractor or is_journalist) and lockdown_active then group_size <= 8
  rule R3: if is_job_applicant and lockdown_active and carrying_camera and not host_confirmed then group_size <= 8
```

### BAN009 (one_group, 6 rules)

**Amendment:** The group must have 2 people or fewer if the visitor is a job applicant.

**Scope:** `is_job_applicant`

```diff
  rule R1: if is_courier and not host_confirmed then days_since_screening <= 365
  rule R2: if is_job_applicant then days_since_screening <= 30
  rule R3: if is_journalist and lockdown_active then not carrying_camera
  rule R4: if is_courier then badge_type == photo_badge
  rule R5: if is_job_applicant and lockdown_active then not side_entrance
  rule R6: if is_contractor or is_job_applicant then group_size <= 2
```

### BAN012 (weaker_badge, 3 rules)

**Amendment:** Some kind of badge must be on display if the visitor is a journalist.

**Scope:** `is_journalist`

```diff
  rule R1: if is_job_applicant and lockdown_active and carrying_camera and visit_minutes > 10 then host_confirmed
  rule R2: if is_journalist then badge_type == photo_badge
  rule R3: if is_journalist and side_entrance then host_confirmed
```

### BAN014 (restated, 3 rules)

**Amendment:** If the visitor is a job applicant, the visitor must not carry a camera.

**Scope:** `is_job_applicant`

```diff
  rule R1: if is_job_applicant then not carrying_camera
  rule R2: if lockdown_active and is_courier and visit_minutes > 20 then group_size <= 4
  rule R3: if carrying_camera then days_since_screening <= 90
```

