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

WORKED EXAMPLE (CE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_student and uses_pool then dues_settled
rule R2: if is_squad_player then waiver_signed
rule R3: if guests_brought > 7 then not peak_session
Amendment: A squad player aged 23 or under can come without a signed waiver.
Answer:
<rules>
rule R1: if is_student and uses_pool then dues_settled
rule R2: if is_squad_player and member_age > 23 then waiver_signed
rule R3: if guests_brought > 7 then not peak_session
</rules>

YOUR TASK
Current rules:
rule R1: if uses_pool and is_volunteer and member_age > 12 then booking_channel == app
rule R2: if (is_student or is_squad_player) and membership_tier == bronze and not waiver_signed then class_signups <= 8
rule R3: if not dues_settled and is_trial_member then class_signups <= 2
rule R4: if (is_squad_player or is_volunteer) and peak_session and booking_channel == phone then guests_brought <= 6
Amendment: Following a members' vote, when the member owes no dues, squad players who are not volunteers as well are off the hook for the guest cap for squad players or volunteers who book by phone at peak time.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.


HOW TO ANSWER IN THIS ENVIRONMENT
Write your complete reply, exactly as described above (the full updated rule list between <rules> and </rules>, nothing else), to the file /workspace/answer.txt. Only that file is graded.
