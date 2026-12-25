# Spot-check prompts (v2, Notation A)

12 of the generated lab-safety tasks. The 4B model failed all 8 tries on each of them.

1. Copy results/spot_check_replies_template.txt to results/spot_check_replies.txt and put the model name on its first line.
2. Paste each prompt below into a fresh chat (only the text inside the box).
3. Copy the full reply under the matching header in results/spot_check_replies.txt.
4. Run `python grade_results.py results/spot_check_replies.txt --tasks-file spot_check_tasks.jsonl`.

## G009 A (prompt fingerprint 793193410af8)

````text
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
rule R1: if is_peroxide_former then quantity_ml <= 5000
rule R2: if after_hours and is_peroxide_former and quantity_ml > 250 then months_since_peroxide_test <= 18
rule R3: if is_corrosive or is_toxic then not after_hours
rule R4: if after_hours and is_toxic and not in_fume_hood then not working_alone
rule R5: if (is_flammable or is_toxic) and quantity_ml > 500 then eye_protection == splash_goggles
rule R6: if working_alone and (is_flammable or is_corrosive) and not supervisor_approval then in_fume_hood
Amendment: The splash-goggles rule for flammable or toxic chemicals no longer exempts amounts of 500 mL or less.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## G012 A (prompt fingerprint 67e214b9a549)

````text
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
rule R1: if (is_flammable or is_peroxide_former) and container_opened then training_months_ago <= 18
rule R2: if is_toxic and working_alone then not container_opened
rule R3: if is_peroxide_former and after_hours and container_opened then in_fume_hood
rule R4: if (is_corrosive or is_peroxide_former) and not in_fume_hood then not working_alone
rule R5: if after_hours and container_opened and is_peroxide_former then months_since_peroxide_test <= 6
rule R6: if is_toxic then eye_protection == splash_goggles
rule R7: if is_flammable and working_alone and after_hours then in_fume_hood
rule R8: if is_corrosive and working_alone then not after_hours
Amendment: The maximum in the safety-training rule for chemicals in opened containers that are flammable or a peroxide former is now 36 months instead of 18 months, except that it is 6 months when both the chemical is toxic and the work is done after hours.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## G018 A (prompt fingerprint 3fce92c6cc4d)

````text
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

WORKED EXAMPLE (E2, a practice example that is separate from your task)
Current rules:
rule R1: if is_toxic and after_hours then supervisor_approval
rule R2: if is_corrosive then not working_alone
rule R3: if quantity_ml > 2000 then in_fume_hood
Amendment: Corrosive work may now be done alone when the amount is 20 mL or less.
Answer:
<rules>
rule R1: if is_toxic and after_hours then supervisor_approval
rule R2: if is_corrosive and quantity_ml > 20 then not working_alone
rule R3: if quantity_ml > 2000 then in_fume_hood
</rules>

YOUR TASK
Current rules:
rule R1: if (is_corrosive or is_peroxide_former) and working_alone and after_hours then not container_opened
rule R2: if container_opened and is_peroxide_former and not in_fume_hood then not after_hours
rule R3: if container_opened and working_alone and (is_flammable or is_peroxide_former) then training_months_ago <= 6
rule R4: if is_flammable and container_opened and after_hours and not in_fume_hood then not working_alone
Amendment: Every rule that currently applies to peroxide formers now also applies to flammable chemicals, whether or not they are also peroxide formers. Nothing else changes.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## G023 A (prompt fingerprint 71d0938ba165)

````text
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
rule R1: if after_hours and is_toxic and training_months_ago > 3 then quantity_ml <= 250
rule R2: if is_flammable then training_months_ago <= 36
rule R3: if working_alone and after_hours and is_peroxide_former then months_since_peroxide_test <= 18
rule R4: if is_flammable or is_peroxide_former then eye_protection == splash_goggles
rule R5: if is_corrosive then training_months_ago <= 24
rule R6: if after_hours and (is_toxic or is_peroxide_former) and quantity_ml > 10 then not container_opened
rule R7: if is_flammable and training_months_ago > 6 then not working_alone
rule R8: if is_corrosive or is_peroxide_former then quantity_ml <= 1000
Amendment: The exemption for amounts of 10 mL or less is removed from the rule against opened containers of chemicals handled after hours that are toxic or a peroxide former.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## G026 A (prompt fingerprint 3e9d8fb2a1d9)

````text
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

WORKED EXAMPLE (E2, a practice example that is separate from your task)
Current rules:
rule R1: if is_toxic and after_hours then supervisor_approval
rule R2: if is_corrosive then not working_alone
rule R3: if quantity_ml > 2000 then in_fume_hood
Amendment: Corrosive work may now be done alone when the amount is 20 mL or less.
Answer:
<rules>
rule R1: if is_toxic and after_hours then supervisor_approval
rule R2: if is_corrosive and quantity_ml > 20 then not working_alone
rule R3: if quantity_ml > 2000 then in_fume_hood
</rules>

YOUR TASK
Current rules:
rule R1: if is_peroxide_former and after_hours and container_opened then eye_protection == splash_goggles
rule R2: if container_opened and after_hours then supervisor_approval
rule R3: if (is_toxic or is_peroxide_former) and container_opened then quantity_ml <= 500
rule R4: if is_peroxide_former and working_alone then not container_opened
rule R5: if is_flammable and container_opened and after_hours and not supervisor_approval then training_months_ago <= 18
Amendment: The quantity limit for chemicals in opened containers that are toxic or a peroxide former no longer applies to peroxide formers when the person's last safety training was at most 6 months ago. It still applies to all toxic chemicals, including those that are also peroxide formers.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## G042 A (prompt fingerprint bbb6491eca70)

````text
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
rule R1: if working_alone and is_flammable then not container_opened
rule R2: if container_opened and (is_flammable or is_corrosive) then not after_hours
rule R3: if (is_toxic or is_peroxide_former) and after_hours then eye_protection == splash_goggles
rule R4: if is_peroxide_former and not supervisor_approval then not container_opened
rule R5: if is_flammable then not working_alone
Amendment: From now on, peroxide formers must follow every rule that currently covers flammable chemicals, on the same terms. Nothing else changes.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## G055 A (prompt fingerprint 5752e7933ef1)

````text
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
rule R1: if is_corrosive then eye_protection == splash_goggles
rule R2: if is_flammable and after_hours then supervisor_approval
rule R3: if is_toxic and after_hours then quantity_ml <= 1000
rule R4: if is_corrosive and working_alone and not supervisor_approval then in_fume_hood
rule R5: if (is_toxic or is_peroxide_former) and working_alone then in_fume_hood
rule R6: if working_alone and (is_corrosive or is_toxic) and quantity_ml > 10 then not after_hours
Amendment: In the rule against after-hours work with corrosive or toxic chemicals handled alone, the exemption for amounts of 10 mL or less no longer applies to toxic chemicals, even if they are also corrosive. It still applies to other corrosive chemicals.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## G072 A (prompt fingerprint 73cbbb00e0ad)

````text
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

WORKED EXAMPLE (E2, a practice example that is separate from your task)
Current rules:
rule R1: if is_toxic and after_hours then supervisor_approval
rule R2: if is_corrosive then not working_alone
rule R3: if quantity_ml > 2000 then in_fume_hood
Amendment: Corrosive work may now be done alone when the amount is 20 mL or less.
Answer:
<rules>
rule R1: if is_toxic and after_hours then supervisor_approval
rule R2: if is_corrosive and quantity_ml > 20 then not working_alone
rule R3: if quantity_ml > 2000 then in_fume_hood
</rules>

YOUR TASK
Current rules:
rule R1: if is_peroxide_former then training_months_ago <= 6
rule R2: if is_corrosive or is_peroxide_former then in_fume_hood
rule R3: if (is_corrosive or is_toxic) and after_hours then eye_protection == splash_goggles
rule R4: if (is_corrosive or is_toxic) and container_opened then not after_hours
Amendment: When the amount is 200 mL or less, the splash-goggles rule for corrosive or toxic chemicals handled after hours now applies only to toxic chemicals, whether or not they are also corrosive.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## G074 A (prompt fingerprint ca9e31409236)

````text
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

WORKED EXAMPLE (E2, a practice example that is separate from your task)
Current rules:
rule R1: if is_toxic and after_hours then supervisor_approval
rule R2: if is_corrosive then not working_alone
rule R3: if quantity_ml > 2000 then in_fume_hood
Amendment: Corrosive work may now be done alone when the amount is 20 mL or less.
Answer:
<rules>
rule R1: if is_toxic and after_hours then supervisor_approval
rule R2: if is_corrosive and quantity_ml > 20 then not working_alone
rule R3: if quantity_ml > 2000 then in_fume_hood
</rules>

YOUR TASK
Current rules:
rule R1: if quantity_ml > 250 then training_months_ago <= 12
rule R2: if container_opened and (is_flammable or is_toxic) then not working_alone
rule R3: if is_peroxide_former and container_opened and working_alone then months_since_peroxide_test <= 2
rule R4: if is_corrosive or is_peroxide_former then not after_hours
rule R5: if (is_flammable or is_toxic) and quantity_ml > 10 then not container_opened
Amendment: The rule against working alone with flammable or toxic chemicals in opened containers no longer applies to toxic chemicals when the work is done inside a fume hood. It still applies to all flammable chemicals, including those that are also toxic.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## G082 A (prompt fingerprint 2fa006d76a60)

````text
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
rule R1: if working_alone and (is_toxic or is_peroxide_former) then quantity_ml <= 500
rule R2: if (is_flammable or is_peroxide_former) and working_alone and not supervisor_approval then in_fume_hood
rule R3: if (is_corrosive or is_toxic) and container_opened and training_months_ago > 3 then not after_hours
rule R4: if is_flammable and not supervisor_approval then quantity_ml <= 2500
rule R5: if container_opened and after_hours and is_toxic then training_months_ago <= 12
rule R6: if is_flammable then not container_opened
Amendment: In the fume-hood rule for chemicals handled alone that are flammable or a peroxide former, the exemption for work the supervisor has approved in advance no longer applies to flammable chemicals, even if they are also peroxide formers. It still applies to other peroxide formers.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## G094 A (prompt fingerprint 7c0bda1fb65c)

````text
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

WORKED EXAMPLE (E2, a practice example that is separate from your task)
Current rules:
rule R1: if is_toxic and after_hours then supervisor_approval
rule R2: if is_corrosive then not working_alone
rule R3: if quantity_ml > 2000 then in_fume_hood
Amendment: Corrosive work may now be done alone when the amount is 20 mL or less.
Answer:
<rules>
rule R1: if is_toxic and after_hours then supervisor_approval
rule R2: if is_corrosive and quantity_ml > 20 then not working_alone
rule R3: if quantity_ml > 2000 then in_fume_hood
</rules>

YOUR TASK
Current rules:
rule R1: if is_peroxide_former and container_opened then training_months_ago <= 36
rule R2: if is_flammable then not after_hours
rule R3: if is_flammable then not container_opened
rule R4: if container_opened and is_peroxide_former then months_since_peroxide_test <= 3
rule R5: if (is_flammable or is_toxic) and working_alone then eye_protection == splash_goggles
rule R6: if is_toxic then not working_alone
Amendment: The maximum in the peroxide-testing rule for peroxide formers in opened containers is lowered from 3 to 2 months, but when the work is done after hours, it stays at 3 months.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## G127 A (prompt fingerprint fa7e0571acdf)

````text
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
rule R1: if is_toxic and after_hours and working_alone and container_opened then quantity_ml <= 5000
rule R2: if (is_toxic or is_peroxide_former) and not supervisor_approval then in_fume_hood
rule R3: if is_corrosive and after_hours and container_opened then training_months_ago <= 3
rule R4: if is_peroxide_former and container_opened then months_since_peroxide_test <= 2
rule R5: if is_toxic then not working_alone
Amendment: The fume-hood rule for chemicals that are toxic or a peroxide former now takes priority over its exemption for work the supervisor has approved in advance whenever the chemical is toxic. In all other cases the exemption still comes first.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````
