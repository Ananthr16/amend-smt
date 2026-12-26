# Training set: club_membership, easy tasks

**Training split.** Made by generator_train.py. The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, both ways round. The gates use a solver; no model has seen these tasks.

550 tasks, seed 20271202. 718 candidates were built to get them. Gate runs graded 27269 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| interaction | overlap_relaxation | 53 | 62 | 85% |
| precedence | hazard_overrides_exemption | 53 | 75 | 71% |
| change_exception | remove_exception | 53 | 69 | 77% |
| interaction | two_coordinated_changes | 52 | 62 | 84% |
| interaction | cross_cutting_extension | 52 | 76 | 68% |
| precedence | priority_swap | 52 | 82 | 63% |
| interaction | shared_exemption | 52 | 54 | 96% |
| change_exception | exception_to_exception | 52 | 65 | 80% |
| change_exception | replace_exception | 52 | 52 | 100% |
| delete_rule | delete_rule | 27 | 31 | 87% |
| interaction | linked_rule_exception | 52 | 90 | 58% |

Rules per task: 3 rules: 280, 4 rules: 270.
Worked example in the prompt: CE1: 184, CE2: 183, CE3: 183.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 4 | 4 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 4 | 0 |  |
| wrong_everywhere | 5 | 5 | the lower number applied to everyone: pass |
| wrong_partial | 163 | 155 | the change made only when waiver_signed: pass |
| wrong_off_by_one | 16 | 4 | #, number # in the 'if' part, +#: pass |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 0 | 0 |  |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one |
|---|---|---|---|---|---|
| overlap_relaxation | 0 | 0 | 0 | 7 | 2 |
| hazard_overrides_exemption | 0 | 0 | 0 | 22 | 0 |
| remove_exception | 0 | 0 | 0 | 16 | 0 |
| two_coordinated_changes | 0 | 0 | 4 | 10 | 10 |
| cross_cutting_extension | 2 | 2 | 0 | 24 | 2 |
| priority_swap | 0 | 0 | 0 | 30 | 0 |
| shared_exemption | 0 | 0 | 0 | 0 | 2 |
| exception_to_exception | 2 | 2 | 0 | 13 | 0 |
| replace_exception | 0 | 0 | 0 | 0 | 0 |
| delete_rule | 0 | 0 | 1 | 3 | 0 |
| linked_rule_exception | 0 | 0 | 0 | 38 | 0 |

## Dropped before the gates

These candidates never reached the gates. Repeat cap: 2 tasks already had this amendment, numbers and rule names aside. Same edit: the duplicate gate, over this set and every task saved before. Like a saved task: the old rules or the amendment match a task saved before, numbers aside (and rule names, for the amendment).

| Kind | Planned | Made | Repeat cap | Same edit | Like a saved task | Same old rules | Failed 6 times |
|---|---|---|---|---|---|---|---|
| overlap_relaxation | 50 | 53 | 0 | 56 | 0 | 0 | 0 |
| hazard_overrides_exemption | 50 | 53 | 0 | 59 | 0 | 0 | 0 |
| remove_exception | 50 | 53 | 0 | 72 | 0 | 0 | 0 |
| two_coordinated_changes | 50 | 52 | 0 | 76 | 0 | 0 | 0 |
| cross_cutting_extension | 50 | 52 | 0 | 50 | 0 | 0 | 0 |
| priority_swap | 50 | 52 | 2 | 348 | 0 | 0 | 1 |
| shared_exemption | 50 | 52 | 0 | 53 | 0 | 0 | 0 |
| exception_to_exception | 50 | 52 | 0 | 123 | 0 | 0 | 0 |
| replace_exception | 50 | 52 | 0 | 259 | 0 | 1 | 0 |
| delete_rule | 50 | 27 | 3 | 2728 | 1 | 0 | 0 |
| linked_rule_exception | 50 | 52 | 0 | 380 | 0 | 3 | 2 |
| **all** | 550 | 550 | 5 | 4204 | 1 | 4 | 3 |

## 5 random tasks

### TC0014 (replace_exception, 4 rules)

**Amendment:** The pass on the app-only booking rule goes to members who are up to date with their dues and no longer to members aged 16 or under.

**Scope:** `member_age <= 16 or dues_settled`

```diff
  rule R1: if is_volunteer then dues_settled
  rule R2: if is_trial_member and guests_brought > 1 then class_signups <= 10
- rule R3: if member_age > 16 then booking_channel == app
  rule R4: booking_channel != phone
+ rule R3: if not dues_settled then booking_channel == app
```

### TC0380 (cross_cutting_extension, 3 rules)

**Amendment:** Trial members have to stick to the rules for volunteers, all of them.

**Scope:** `is_trial_member`

```diff
- rule R1: if is_volunteer then dues_settled
  rule R2: if is_student and membership_tier != gold then dues_settled
- rule R3: if is_volunteer then membership_tier == gold
+ rule R1: if is_trial_member or is_volunteer then dues_settled
+ rule R3: if is_trial_member or is_volunteer then membership_tier == gold
```

### TC0697 (two_coordinated_changes, 3 rules)

**Amendment:** After a review by the coaches, coaches go by 10 sign-ups for the class sign-up cap for trial members instead of 8 sign-ups, and by 6 sign-ups when the member is there at peak time.

**Scope:** `is_trial_member and class_signups > 6`

```diff
- rule R1: if is_trial_member then class_signups <= 8
  rule R2: membership_tier != bronze
  rule R3: if is_volunteer and uses_pool then membership_tier == gold
+ rule R1: if is_trial_member then class_signups <= 10
+ rule R4: if peak_session and is_trial_member then class_signups <= 6
```

### TC0820 (exception_to_exception, 4 rules)

**Amendment:** With the summer timetable, when the member has no more than 4 class sign-ups and comes at peak time, coaches hold members to the app-only booking rule too.

**Scope:** `class_signups <= 4 and peak_session`

```diff
  rule R1: if is_volunteer then not uses_pool
  rule R2: booking_channel != phone
  rule R3: if is_trial_member and class_signups > 3 then membership_tier == gold
- rule R4: if class_signups > 4 then booking_channel == app
+ rule R4: if class_signups > 4 or peak_session then booking_channel == app
```

### TC0980 (hazard_overrides_exemption, 3 rules)

**Amendment:** With the summer timetable, the gold-tier requirement for students or trial members counts for trial members even if the member makes the booking in the app.

**Scope:** `is_trial_member and booking_channel == app`

```diff
- rule R1: if (is_student or is_trial_member) and booking_channel != app then membership_tier == gold
  rule R2: if is_volunteer and membership_tier != gold then guests_brought <= 8
  rule R3: if is_squad_player then booking_channel == app
+ rule R1: if is_trial_member or (is_student and booking_channel != app) then membership_tier == gold
```

