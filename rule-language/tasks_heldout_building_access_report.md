# Held-out tasks: building_access

**Held out: for evaluation only.** Don't train on this file, and don't use it to filter or tune anything. Its tasks were chosen by the gates alone, which use a solver; no model has seen them.

150 tasks, seed 20270101. 297 candidates were built to get them. Gate runs graded 10962 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| change_number | change_number | 10 | 15 | 67% |
| add_rule | add_rule | 10 | 22 | 45% |
| delete_rule | delete_rule | 10 | 15 | 67% |
| add_exception | add_exception | 10 | 19 | 53% |
| change_exception | change_exception_number | 10 | 25 | 40% |
| change_exception | remove_exception | 10 | 20 | 50% |
| change_exception | exception_to_exception | 10 | 37 | 27% |
| change_exception | replace_exception | 10 | 13 | 77% |
| interaction | linked_rule_exception | 10 | 25 | 40% |
| interaction | overlap_relaxation | 10 | 17 | 59% |
| interaction | cross_cutting_extension | 10 | 16 | 62% |
| interaction | two_coordinated_changes | 10 | 14 | 71% |
| interaction | shared_exemption | 10 | 12 | 83% |
| precedence | priority_swap | 10 | 31 | 32% |
| precedence | hazard_overrides_exemption | 10 | 16 | 62% |

Rules per task: 3 rules: 31, 4 rules: 25, 5 rules: 24, 6 rules: 32, 7 rules: 20, 8 rules: 18.
Worked example in the prompt: BE1: 50, BE2: 50, BE3: 50.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 18 | 18 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 18 | 0 |  |
| wrong_everywhere | 21 | 10 | the rule dropped altogether: pass |
| wrong_partial | 143 | 118 | the change made only when host_confirmed: pass |
| wrong_off_by_one | 17 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 1 | 1 | same edit as another generated task |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one | duplicate |
|---|---|---|---|---|---|---|
| change_number | 1 | 1 | 1 | 5 | 1 | 0 |
| add_rule | 1 | 1 | 0 | 12 | 1 | 0 |
| delete_rule | 0 | 0 | 0 | 5 | 0 | 0 |
| add_exception | 1 | 1 | 3 | 8 | 3 | 0 |
| change_exception_number | 4 | 4 | 3 | 14 | 4 | 1 |
| remove_exception | 0 | 0 | 0 | 10 | 0 | 0 |
| exception_to_exception | 7 | 7 | 3 | 27 | 1 | 0 |
| replace_exception | 0 | 0 | 1 | 3 | 1 | 0 |
| linked_rule_exception | 1 | 1 | 4 | 13 | 1 | 0 |
| overlap_relaxation | 0 | 0 | 0 | 7 | 0 | 0 |
| cross_cutting_extension | 0 | 0 | 0 | 6 | 1 | 0 |
| two_coordinated_changes | 0 | 0 | 3 | 4 | 3 | 0 |
| shared_exemption | 0 | 0 | 1 | 2 | 1 | 0 |
| priority_swap | 0 | 0 | 0 | 21 | 0 | 0 |
| hazard_overrides_exemption | 3 | 3 | 2 | 6 | 0 | 0 |

## 5 random tasks

### BA005 (shared_exemption, 3 rules)

**Amendment:** Both the photo-badge rule for contractors and the photo-badge rule for couriers are now waived if the visitor has no camera.

**Scope:** `(is_contractor or is_courier) and not carrying_camera`

```diff
- rule R1: if is_courier then badge_type == photo_badge
- rule R2: if is_contractor then badge_type == photo_badge
  rule R3: if side_entrance and (is_contractor or is_journalist) and days_since_screening > 30 then not lockdown_active
+ rule R1: if is_courier and carrying_camera then badge_type == photo_badge
+ rule R2: if is_contractor and carrying_camera then badge_type == photo_badge
```

### BA032 (overlap_relaxation, 8 rules)

**Amendment:** If the visitor is not carrying a camera, the group-size limit for contractors or journalists is now waived for contractors who are not also journalists.

**Scope:** `is_contractor and not is_journalist and not carrying_camera`

```diff
  rule R1: if is_courier or is_job_applicant then visit_minutes <= 240
  rule R2: if is_contractor and not has_escort then days_since_screening <= 90
  rule R3: if lockdown_active and side_entrance and (is_contractor or is_journalist) then not carrying_camera
  rule R4: if carrying_camera and side_entrance and is_job_applicant then days_since_screening <= 30
- rule R5: if is_contractor or is_journalist then group_size <= 4
  rule R6: if is_courier and not has_escort then badge_type == photo_badge
  rule R7: if lockdown_active and side_entrance and (is_contractor or is_job_applicant) then has_escort
  rule R8: if is_courier and lockdown_active and side_entrance then group_size <= 10
+ rule R5: if is_journalist or (is_contractor and carrying_camera) then group_size <= 4
```

### BA105 (overlap_relaxation, 5 rules)

**Amendment:** The lockdown ban for visitors carrying a camera who are couriers or job applicants is now waived for job applicants if the visit is no longer than 45 minutes, unless the visitor is also a courier.

**Scope:** `carrying_camera and is_job_applicant and not is_courier and visit_minutes <= 45`

```diff
- rule R1: if (is_courier or is_job_applicant) and carrying_camera then not lockdown_active
  rule R2: if is_journalist and side_entrance and carrying_camera then visit_minutes <= 15
  rule R3: if is_journalist then badge_type == photo_badge
  rule R4: if is_journalist then group_size <= 2
  rule R5: if is_journalist then not side_entrance
+ rule R1: if carrying_camera and (is_courier or (is_job_applicant and visit_minutes > 45)) then not lockdown_active
```

### BA114 (exception_to_exception, 5 rules)

**Amendment:** If the visitor is also a courier, the exemption for visits the host has confirmed in the lockdown ban for journalists carrying a camera does not apply any longer.

**Scope:** `is_journalist and carrying_camera and host_confirmed and is_courier`

```diff
  rule R1: if side_entrance and carrying_camera and (is_courier or is_job_applicant) then group_size <= 10
- rule R2: if is_journalist and carrying_camera and not host_confirmed then not lockdown_active
  rule R3: if side_entrance and is_journalist and days_since_screening > 180 then has_escort
  rule R4: if is_contractor then days_since_screening <= 90
  rule R5: if is_contractor or is_job_applicant then not side_entrance
+ rule R2: if is_journalist and carrying_camera and (not host_confirmed or is_courier) then not lockdown_active
```

### BA117 (remove_exception, 5 rules)

**Amendment:** The host-confirmation rule for visitors carrying a camera who are contractors or journalists loses its exemption for visitors with a staff escort.

**Scope:** `(is_contractor or is_journalist) and carrying_camera and has_escort`

```diff
  rule R1: if is_contractor then visit_minutes <= 120
  rule R2: if is_journalist or is_job_applicant then badge_type == photo_badge
  rule R3: if side_entrance and (is_contractor or is_courier) then days_since_screening <= 90
- rule R4: if (is_contractor or is_journalist) and carrying_camera and not has_escort then host_confirmed
  rule R5: if (is_contractor or is_courier) and carrying_camera then has_escort
+ rule R4: if (is_contractor or is_journalist) and carrying_camera then host_confirmed
```

