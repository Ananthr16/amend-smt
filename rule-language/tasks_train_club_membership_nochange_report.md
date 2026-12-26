# Training set: club_membership, no-change tasks

**Training split.** Made by generator_train.py. The gates use a solver; no model has seen these tasks.

100 tasks, seed 20271204. 243 candidates were built to get them. Gate runs graded 17712 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| no_change | no change: weaker | 25 | 49 | 51% |
| no_change | no change: one_of | 25 | 67 | 37% |
| no_change | no change: narrower | 25 | 63 | 40% |
| no_change | no change: restated | 25 | 64 | 39% |

Rules per task: 3 rules: 28, 4 rules: 24, 5 rules: 24, 6 rules: 24.
Worked example in the prompt: CE1: 34, CE2: 33, CE3: 33.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| implied | 0 | 0 |  |
| statement | 5 | 5 | the case it describes can't happen under the rules |
| no_dead_end | 0 | 0 |  |
| wrong_added_rule | 14 | 11 | a rule added for is_squad_player too: pass |
| wrong_deleted_rule | 47 | 41 | # deleted: pass |
| wrong_number | 52 | 25 | nothing to test |
| wrong_condition | 123 | 61 | 'dues_settled' added to #: pass |
| wrong_replaced_rule | 1 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 0 | 0 |  |

By kind ("any" counts):

| Kind | statement | wrong_added_rule | wrong_deleted_rule | wrong_number | wrong_condition | wrong_replaced_rule |
|---|---|---|---|---|---|---|
| no change: weaker | 1 | 0 | 4 | 13 | 17 | 1 |
| no change: one_of | 0 | 2 | 16 | 18 | 40 | 0 |
| no change: narrower | 1 | 4 | 11 | 12 | 30 | 0 |
| no change: restated | 3 | 8 | 16 | 9 | 36 | 0 |

## Dropped before the gates

These candidates never reached the gates. Repeat cap: 2 tasks already had this amendment, numbers and rule names aside. Same edit: the duplicate gate, over this set and every task saved before. Like a saved task: the old rules or the amendment match a task saved before, numbers aside (and rule names, for the amendment).

| Kind | Planned | Made | Repeat cap | Same edit | Like a saved task | Same old rules | Failed 6 times |
|---|---|---|---|---|---|---|---|
| no change: weaker | 25 | 25 | 0 | 72 | 0 | 0 | 7 |
| no change: one_of | 25 | 25 | 0 | 4 | 0 | 0 | 0 |
| no change: narrower | 25 | 25 | 0 | 3 | 0 | 0 | 0 |
| no change: restated | 25 | 25 | 0 | 2 | 0 | 0 | 0 |
| **all** | 100 | 100 | 0 | 81 | 0 | 0 | 7 |

## 5 random tasks

### TC0246 (no change: one_of, 4 rules)

**Amendment:** The club allows volunteers up to 4 class sign-ups.

**Scope:** `is_volunteer`

```diff
  rule R1: if is_student then guests_brought <= 5
  rule R2: if is_trial_member or is_volunteer then class_signups <= 4
  rule R3: if (is_trial_member or is_squad_player) and peak_session then membership_tier == gold
  rule R4: if (is_student or is_squad_player) and booking_channel == phone and peak_session then class_signups <= 4
```

### TC0487 (no change: one_of, 5 rules)

**Amendment:** No more than 10 class sign-ups are open to students.

**Scope:** `is_student`

```diff
  rule R1: if is_volunteer then not uses_pool
  rule R2: if peak_session and membership_tier == bronze and guests_brought > 3 then booking_channel == app
  rule R3: if is_student and not dues_settled and uses_pool then not peak_session
  rule R4: if (is_student or is_trial_member) and uses_pool and membership_tier == bronze then waiver_signed
  rule R5: if is_student or is_volunteer then class_signups <= 10
```

### TC0497 (no change: restated, 5 rules)

**Amendment:** Whenever the member is a squad player and is more than 16 years old, the member must have 12 class sign-ups or fewer.

**Scope:** `is_squad_player and member_age > 16`

```diff
  rule R1: if (is_student or is_trial_member) and not dues_settled then not uses_pool
  rule R2: if is_trial_member and peak_session then guests_brought <= 2
  rule R3: if is_squad_player and member_age > 16 then class_signups <= 12
  rule R4: if is_student or is_trial_member then class_signups <= 5
  rule R5: if not dues_settled and is_volunteer and guests_brought > 1 then not uses_pool
```

### TC0617 (no change: narrower, 4 rules)

**Amendment:** The member must owe no dues any time the member is a student and swims.

**Scope:** `is_student and uses_pool`

```diff
  rule R1: if is_student then dues_settled
  rule R2: if membership_tier == bronze and not dues_settled and is_trial_member and member_age > 14 then not peak_session
  rule R3: if (is_student or is_squad_player) and not waiver_signed then membership_tier == gold
  rule R4: if is_squad_player and peak_session and guests_brought > 2 then waiver_signed
```

### TC0635 (no change: weaker, 3 rules)

**Amendment:** Whenever the member is a student, the member must not book by phone.

**Scope:** `is_student`

```diff
  rule R1: if is_trial_member and booking_channel == phone then not peak_session
  rule R2: if is_student then booking_channel == app
  rule R3: if is_squad_player and booking_channel == phone and peak_session then class_signups <= 10
```

