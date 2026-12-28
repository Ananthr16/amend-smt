You are updating a sports club's membership policy that is written as formal rules.

FACTS
Each situation (one member coming to the club for one session) is described by these facts, with their allowed values:
fact is_student: bool
fact is_trial_member: bool
fact is_squad_player: bool
fact is_volunteer: bool
fact guests_brought: int 0..15
fact waiver_signed: bool
fact dues_settled: bool
fact uses_pool: bool
fact peak_session: bool
fact membership_tier: one of bronze, silver, gold
fact booking_channel: one of phone, front_desk, app
fact class_signups: int 0..40
fact member_age: int 5..110

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example waiver_signed), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example membership_tier != bronze)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example class_signups > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (CE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_volunteer and guests_brought > 9 then waiver_signed
rule R2: if is_student and membership_tier == bronze then class_signups <= 11
rule R3: if is_trial_member and not dues_settled then not uses_pool
Amendment: Students on the bronze tier can hold 7 class sign-ups at most, instead of 11.
Answer:
<rules>
rule R1: if is_volunteer and guests_brought > 9 then waiver_signed
rule R2: if is_student and membership_tier == bronze then class_signups <= 7
rule R3: if is_trial_member and not dues_settled then not uses_pool
</rules>

YOUR TASK
Current rules:
rule R1: if (is_student or is_volunteer) and membership_tier == bronze then waiver_signed
rule R2: if peak_session and not dues_settled then booking_channel == app
rule R3: if (is_squad_player or is_volunteer) and peak_session then dues_settled
rule R4: if peak_session and (is_student or is_trial_member or is_squad_player or is_volunteer) then class_signups <= 4
Amendment: Any time the member owes no dues and is no older than 14, coaches overlook the waiver rule for students or volunteers on the bronze tier.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.


HOW TO ANSWER IN THIS ENVIRONMENT
Write your complete reply, exactly as described above (the full updated rule list between <rules> and </rules>, nothing else), to the file /workspace/answer.txt. Only that file is graded.
