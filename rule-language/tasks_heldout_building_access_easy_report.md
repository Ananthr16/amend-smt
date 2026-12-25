# Held-out easy tasks: building_access

**Held out: for evaluation only.** Don't train on this file, and don't use it to filter or tune anything. Its tasks were chosen by the gates alone, which use a solver; no model has seen them.

30 tasks, seed 20270102. 37 candidates were built to get them. Gate runs graded 1454 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| interaction | overlap_relaxation | 3 | 4 | 75% |
| precedence | hazard_overrides_exemption | 3 | 3 | 100% |
| change_exception | remove_exception | 3 | 3 | 100% |
| interaction | two_coordinated_changes | 3 | 3 | 100% |
| interaction | cross_cutting_extension | 3 | 4 | 75% |
| precedence | priority_swap | 3 | 3 | 100% |
| interaction | shared_exemption | 3 | 4 | 75% |
| change_exception | exception_to_exception | 3 | 3 | 100% |
| change_exception | replace_exception | 2 | 2 | 100% |
| delete_rule | delete_rule | 2 | 5 | 40% |
| interaction | linked_rule_exception | 2 | 3 | 67% |

Rules per task: 3 rules: 16, 4 rules: 14.
Worked example in the prompt: BE1: 10, BE2: 10, BE3: 10.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 0 | 0 |  |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 0 | 0 |  |
| wrong_everywhere | 0 | 0 |  |
| wrong_partial | 5 | 5 | the change made only when not is_journalist: pass |
| wrong_off_by_one | 1 | 1 | #, number # in the 'then' part, +#: pass |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 2 | 1 | same edit as a task in the main file |

By kind ("any" counts):

| Kind | wrong_partial | wrong_off_by_one | duplicate |
|---|---|---|---|
| overlap_relaxation | 1 | 0 | 0 |
| hazard_overrides_exemption | 0 | 0 | 0 |
| remove_exception | 0 | 0 | 0 |
| two_coordinated_changes | 0 | 0 | 0 |
| cross_cutting_extension | 1 | 0 | 0 |
| priority_swap | 0 | 0 | 0 |
| shared_exemption | 0 | 1 | 0 |
| exception_to_exception | 0 | 0 | 0 |
| replace_exception | 0 | 0 | 0 |
| delete_rule | 2 | 0 | 2 |
| linked_rule_exception | 1 | 0 | 0 |

## 5 random tasks

### BAE001 (remove_exception, 3 rules)

**Amendment:** The visit-length limit for contractors must now be followed even if the visitor has no camera.

**Scope:** `is_contractor and not carrying_camera`

```diff
- rule R1: if is_contractor and carrying_camera then visit_minutes <= 50
  rule R2: if lockdown_active and is_contractor then not carrying_camera
  rule R3: if is_journalist then host_confirmed
+ rule R1: if is_contractor then visit_minutes <= 50
```

### BAE017 (replace_exception, 4 rules)

**Amendment:** The host-confirmation rule will now exempt visitors without a camera, and visitors whose background check is 30 days old or less lose their exemption.

**Scope:** `days_since_screening <= 30 or not carrying_camera`

```diff
  rule R1: if is_journalist and not host_confirmed then group_size <= 12
  rule R2: if is_contractor and side_entrance then not lockdown_active
  rule R3: badge_type != no_badge
- rule R4: if days_since_screening > 30 then host_confirmed
+ rule R4: if carrying_camera then host_confirmed
```

### BAE019 (shared_exemption, 4 rules)

**Amendment:** Both the side-entrance ban for couriers and the side-entrance ban for job applicants are now waived if the visit lasts 20 minutes or less.

**Scope:** `visit_minutes <= 20`

```diff
- rule R1: if is_courier then not side_entrance
  rule R2: if lockdown_active and is_job_applicant then days_since_screening <= 60
- rule R3: if is_job_applicant then not side_entrance
  rule R4: badge_type != no_badge
+ rule R1: if is_courier and visit_minutes > 20 then not side_entrance
+ rule R3: if is_job_applicant and visit_minutes > 20 then not side_entrance
```

### BAE020 (shared_exemption, 4 rules)

**Amendment:** Both the escort rule for journalists and the escort rule for contractors are now waived if no lockdown is in effect.

**Scope:** `not lockdown_active`

```diff
- rule R1: if is_journalist then has_escort
  rule R2: if is_contractor then not carrying_camera
  rule R3: if is_job_applicant then not lockdown_active
- rule R4: if is_contractor then has_escort
+ rule R1: if is_journalist and lockdown_active then has_escort
+ rule R4: if is_contractor and lockdown_active then has_escort
```

### BAE028 (priority_swap, 4 rules)

**Amendment:** Anyone who is both a courier and a journalist must now follow the visit-length limit for journalists, and not the visit-length limit for couriers.

**Scope:** `is_courier and is_journalist`

```diff
  rule R1: if is_contractor and carrying_camera then group_size <= 5
  rule R2: if is_journalist and side_entrance then badge_type == photo_badge
- rule R3: if is_journalist and not is_courier then visit_minutes <= 120
- rule R4: if is_courier then visit_minutes <= 40
+ rule R3: if is_journalist then visit_minutes <= 120
+ rule R4: if is_courier and not is_journalist then visit_minutes <= 40
```

