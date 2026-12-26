# Training set: club_membership, plainly worded added rules

**Training split.** Made by generator_train.py. The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, both ways round. The gates use a solver; no model has seen these tasks.

100 tasks, seed 20271203. 259 candidates were built to get them. Gate runs graded 9763 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| add_rule | plain: case_first | 26 | 69 | 38% |
| add_rule | plain: leading | 25 | 72 | 35% |
| add_rule | plain: must_first | 24 | 82 | 29% |
| add_rule | plain: subject | 25 | 36 | 69% |

Rules per task: 3 rules: 17, 4 rules: 14, 5 rules: 14, 6 rules: 15, 7 rules: 17, 8 rules: 23.
Worked example in the prompt: CE1: 50, CE2: 50.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 30 | 30 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 30 | 0 |  |
| wrong_everywhere | 18 | 0 |  |
| wrong_partial | 159 | 129 | the change made only when not is_student: pass |
| wrong_off_by_one | 12 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 0 | 0 |  |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one |
|---|---|---|---|---|---|
| plain: case_first | 9 | 9 | 5 | 43 | 2 |
| plain: leading | 10 | 10 | 9 | 47 | 8 |
| plain: must_first | 10 | 10 | 3 | 58 | 2 |
| plain: subject | 1 | 1 | 1 | 11 | 0 |

## Dropped before the gates

These candidates never reached the gates. Repeat cap: 2 tasks already had this amendment, numbers and rule names aside. Same edit: the duplicate gate, over this set and every task saved before. Like a saved task: the old rules or the amendment match a task saved before, numbers aside (and rule names, for the amendment).

| Kind | Planned | Made | Repeat cap | Same edit | Like a saved task | Same old rules | Failed 6 times |
|---|---|---|---|---|---|---|---|
| plain: case_first | 26 | 26 | 0 | 3 | 0 | 0 | 0 |
| plain: leading | 25 | 25 | 0 | 3 | 0 | 0 | 0 |
| plain: must_first | 24 | 24 | 0 | 6 | 0 | 0 | 0 |
| plain: subject | 25 | 25 | 0 | 1 | 0 | 0 | 0 |
| **all** | 100 | 100 | 0 | 13 | 0 | 0 | 0 |

## 5 random tasks

### TC0267 (plain: must_first, 4 rules)

**Amendment:** The member must have a gold membership when the member is a trial member and has overdue dues, unless the member has a signed waiver on file.

**Scope:** `not dues_settled and is_trial_member and not waiver_signed`

```diff
  rule R1: if is_student and not dues_settled and peak_session then not uses_pool
  rule R2: if membership_tier == bronze and peak_session and is_volunteer then dues_settled
  rule R3: if is_trial_member and uses_pool then booking_channel == app
  rule R4: if is_trial_member or is_squad_player then guests_brought <= 4
+ rule R5: if not dues_settled and is_trial_member and not waiver_signed then membership_tier == gold
```

### TC0404 (plain: case_first, 3 rules)

**Amendment:** Any time the member is a student and still owes dues, the member must have a signed waiver.

**Scope:** `is_student and not dues_settled`

```diff
  rule R1: if is_student and uses_pool then not peak_session
  rule R2: if is_student then membership_tier == gold
  rule R3: if booking_channel == phone and membership_tier == bronze and is_squad_player then not peak_session
+ rule R4: if is_student and not dues_settled then waiver_signed
```

### TC0469 (plain: case_first, 5 rules)

**Amendment:** Whenever the member is a squad player and is there at peak time, the member must make the booking in the app, unless the member has settled their dues.

**Scope:** `peak_session and is_squad_player and not dues_settled`

```diff
  rule R1: if is_trial_member then waiver_signed
  rule R2: if is_student and not dues_settled and uses_pool and booking_channel != app then guests_brought <= 8
  rule R3: if (is_trial_member or is_volunteer) and not dues_settled and booking_channel != app then guests_brought <= 3
  rule R4: if (is_student or is_trial_member or is_squad_player or is_volunteer) and not dues_settled and booking_channel != app then class_signups <= 5
  rule R5: if is_student and peak_session and member_age > 18 then membership_tier == gold
+ rule R6: if peak_session and is_squad_player and not dues_settled then booking_channel == app
```

### TC0522 (plain: case_first, 6 rules)

**Amendment:** When the member is a student, the member must not bring more than 1 guest, unless the member is 21 years old or younger.

**Scope:** `is_student and member_age > 21`

```diff
  rule R1: if is_trial_member then dues_settled
  rule R2: if is_squad_player then waiver_signed
  rule R3: if is_volunteer and peak_session then dues_settled
  rule R4: if is_student and booking_channel != app then waiver_signed
  rule R5: if (is_trial_member or is_volunteer) and not dues_settled and membership_tier == bronze then booking_channel == app
  rule R6: if is_squad_player and not dues_settled then not peak_session
+ rule R7: if is_student and member_age > 21 then guests_brought <= 1
```

### TC0745 (plain: subject, 3 rules)

**Amendment:** The club turns away volunteers who come at peak time with overdue dues, unless the member pays for the gold tier.

**Scope:** `peak_session and is_volunteer and membership_tier != gold`

```diff
  rule R1: if is_squad_player and not dues_settled and uses_pool then not peak_session
  rule R2: if is_volunteer and booking_channel == phone then membership_tier == gold
  rule R3: if is_student and booking_channel == phone and membership_tier == bronze and not waiver_signed then not peak_session
+ rule R4: if peak_session and is_volunteer and membership_tier != gold then dues_settled
```

