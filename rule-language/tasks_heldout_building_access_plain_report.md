# Held-out plainly worded add_rule tasks: building_access

**Held out: for evaluation only.** Don't train on this file, and don't use it to filter or tune anything. Its tasks were chosen by the gates alone, which use a solver; no model has seen them.

15 tasks, seed 20270104. 30 candidates were built to get them. Gate runs graded 1151 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| add_rule | subject | 3 | 3 | 100% |
| add_rule | required | 2 | 3 | 67% |
| add_rule | person | 2 | 6 | 33% |
| add_rule | leading | 2 | 5 | 40% |
| add_rule | must_first | 3 | 7 | 43% |
| add_rule | case_first | 3 | 6 | 50% |

Rules per task: 3 rules: 4, 4 rules: 4, 5 rules: 4, 6 rules: 3.
Worked example in the prompt: BE1: 8, BE2: 7.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 1 | 1 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 1 | 0 |  |
| wrong_everywhere | 0 | 0 |  |
| wrong_partial | 15 | 14 | the change made only when host_confirmed: pass |
| wrong_off_by_one | 0 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 1 | 0 |  |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_partial | duplicate |
|---|---|---|---|---|
| subject | 0 | 0 | 0 | 0 |
| required | 0 | 0 | 1 | 0 |
| person | 0 | 0 | 4 | 0 |
| leading | 1 | 1 | 3 | 1 |
| must_first | 0 | 0 | 4 | 0 |
| case_first | 0 | 0 | 3 | 0 |

## 5 random tasks

### BAP005 (required, 3 rules)

**Amendment:** Confirmation from the host is mandatory for contractors or job applicants, unless the visitor has a photo badge on display.

**Scope:** `(is_contractor or is_job_applicant) and badge_type != photo_badge`

```diff
  rule R1: if is_journalist and lockdown_active then has_escort
  rule R2: if carrying_camera and is_job_applicant then not lockdown_active
  rule R3: if is_contractor and side_entrance and lockdown_active and carrying_camera then visit_minutes <= 50
+ rule R4: if (is_contractor or is_job_applicant) and badge_type != photo_badge then host_confirmed
```

### BAP011 (leading, 6 rules)

**Amendment:** If the visitor comes in through the side entrance, contractors or couriers must leave cameras outside.

**Scope:** `side_entrance and (is_contractor or is_courier)`

```diff
  rule R1: if is_courier then not side_entrance
  rule R2: if is_job_applicant then group_size <= 12
  rule R3: if (is_contractor or is_job_applicant) and not has_escort then not lockdown_active
  rule R4: if carrying_camera and visit_minutes > 10 then days_since_screening <= 30
  rule R5: if (is_journalist or is_job_applicant) and lockdown_active then badge_type == photo_badge
  rule R6: if is_job_applicant and lockdown_active then not side_entrance
+ rule R7: if side_entrance and (is_contractor or is_courier) then not carrying_camera
```

### BAP012 (case_first, 3 rules)

**Amendment:** If the visitor is a journalist, a photo badge must be on display.

**Scope:** `is_journalist`

```diff
  rule R1: if is_courier and carrying_camera and days_since_screening > 60 then visit_minutes <= 90
  rule R2: if is_courier and lockdown_active then group_size <= 6
  rule R3: if is_job_applicant and carrying_camera and lockdown_active then badge_type == photo_badge
+ rule R4: if is_journalist then badge_type == photo_badge
```

### BAP013 (case_first, 5 rules)

**Amendment:** If the visitor is a job applicant, the visit must not take place during a lockdown.

**Scope:** `is_job_applicant`

```diff
  rule R1: if lockdown_active and carrying_camera and is_journalist then badge_type == photo_badge
  rule R2: if is_courier then not side_entrance
  rule R3: if side_entrance and (is_journalist or is_courier) and visit_minutes > 30 then not carrying_camera
  rule R4: if is_courier and side_entrance and lockdown_active then visit_minutes <= 150
  rule R5: if is_courier and side_entrance and carrying_camera then badge_type == photo_badge
+ rule R6: if is_job_applicant then not lockdown_active
```

### BAP014 (subject, 4 rules)

**Amendment:** Journalists or job applicants may stay for at most 40 minutes.

**Scope:** `is_journalist or is_job_applicant`

```diff
  rule R1: if carrying_camera and (is_contractor or is_job_applicant) then not lockdown_active
  rule R2: if is_courier and carrying_camera then not side_entrance
  rule R3: if is_job_applicant and lockdown_active then has_escort
  rule R4: if is_journalist and lockdown_active and carrying_camera then group_size <= 12
+ rule R5: if is_journalist or is_job_applicant then visit_minutes <= 40
```

