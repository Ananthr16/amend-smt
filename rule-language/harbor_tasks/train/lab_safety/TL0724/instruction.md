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

WORKED EXAMPLE (E1, a practice example that is separate from your task)
Current rules:
rule R1: if is_corrosive and quantity_ml > 500 then in_fume_hood
rule R2: if is_flammable and after_hours then quantity_ml <= 1000
rule R3: if is_peroxide_former and not container_opened then months_since_peroxide_test <= 18
Amendment: The after-hours limit for flammable liquids is lowered from 1000 mL to 500 mL.
Answer:
<rules>
rule R1: if is_corrosive and quantity_ml > 500 then in_fume_hood
rule R2: if is_flammable and after_hours then quantity_ml <= 500
rule R3: if is_peroxide_former and not container_opened then months_since_peroxide_test <= 18
</rules>

YOUR TASK
Current rules:
rule R1: if container_opened and after_hours and is_flammable and working_alone then in_fume_hood
rule R2: if working_alone and is_peroxide_former then not after_hours
rule R3: if (is_corrosive or is_toxic) and container_opened then eye_protection == splash_goggles
rule R4: if (is_flammable or is_peroxide_former) and working_alone then not container_opened
Amendment: Effective immediately, for corrosive chemicals that are not also toxic, the lab waives the splash-goggles rule for corrosive or toxic chemicals in opened containers when at most 200 mL is involved.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.


HOW TO ANSWER IN THIS ENVIRONMENT
Write your complete reply, exactly as described above (the full updated rule list between <rules> and </rules>, nothing else), to the file /workspace/answer.txt. Only that file is graded.
