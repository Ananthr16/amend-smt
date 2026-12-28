You are updating a laboratory safety policy that is written as formal rules.

FACTS
Each situation (one person doing one piece of lab work) is described by these facts, with their allowed values:
fact is_flammable: bool
fact is_corrosive: bool
fact is_toxic: bool
fact is_peroxide_former: bool
fact quantity_ml: int 0..20000
fact in_fume_hood: bool
fact eye_protection: one of none, safety_glasses, splash_goggles
fact working_alone: bool
fact after_hours: bool
fact supervisor_approval: bool
fact training_months_ago: int 0..120
fact container_opened: bool
fact months_since_peroxide_test: int 0..120

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example in_fume_hood), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example eye_protection != none)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example quantity_ml > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (E3, a practice example that is separate from your task)
Current rules:
rule R1: if is_flammable and quantity_ml > 250 then eye_protection != none
rule R2: if after_hours and not supervisor_approval then not is_toxic
rule R3: training_months_ago <= 36
Amendment: New rule: an opened container of a corrosive chemical may only be handled inside a fume hood.
Answer:
<rules>
rule R1: if is_flammable and quantity_ml > 250 then eye_protection != none
rule R2: if after_hours and not supervisor_approval then not is_toxic
rule R3: training_months_ago <= 36
rule R4: if is_corrosive and container_opened then in_fume_hood
</rules>

YOUR TASK
Current rules:
rule R1: if container_opened and working_alone and (is_flammable or is_corrosive or is_toxic or is_peroxide_former) and training_months_ago > 3 then supervisor_approval
rule R2: if is_peroxide_former and after_hours then not container_opened
rule R3: if is_flammable or is_corrosive then eye_protection == splash_goggles
rule R4: if (is_toxic or is_peroxide_former) and after_hours and not supervisor_approval then in_fume_hood
rule R5: if container_opened and is_peroxide_former and training_months_ago > 6 then not after_hours
rule R6: if is_toxic and after_hours and quantity_ml > 5 then not container_opened
Amendment: Following a safety audit, for the supervisor-approval requirement for hazardous chemicals (flammable, corrosive, toxic, or peroxide formers) in opened containers handled alone, being exempt takes people with safety training from the last 12 months, where it took people with safety training from the last 3 months.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.


HOW TO ANSWER IN THIS ENVIRONMENT
Write your complete reply, exactly as described above (the full updated rule list between <rules> and </rules>, nothing else), to the file /workspace/answer.txt. Only that file is graded.
