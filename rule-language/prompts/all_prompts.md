# AMEND-SMT baseline prompts (v2, fingerprint 794e1325)

Paste each prompt into a fresh chat. Copy the full reply into results/results_template.txt (save it under a new name) under the matching header.

## T1 A (worked example E2, prompt fingerprint 454050662b35)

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
rule R1: training_months_ago <= 12
rule R2: eye_protection != none
rule R3: if is_corrosive then eye_protection == splash_goggles
rule R4: if is_peroxide_former and container_opened then months_since_peroxide_test <= 6
rule R5: if working_alone and (is_flammable or is_corrosive or is_toxic or is_peroxide_former) then supervisor_approval
Amendment: Opened containers of peroxide-forming chemicals must now be tested for peroxides at least every 3 months, instead of every 6 months.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T1 B (worked example E2, prompt fingerprint acd5fcebd53d)

````text
You are updating a laboratory safety policy that is written as formal rules.

FACTS
Each situation (one person doing one piece of lab work) is described by these facts, with their allowed values:
{
  "is_flammable": {"type": "bool"},
  "is_corrosive": {"type": "bool"},
  "is_toxic": {"type": "bool"},
  "is_peroxide_former": {"type": "bool"},
  "quantity_ml": {"type": "int", "min": 0, "max": 20000},
  "in_fume_hood": {"type": "bool"},
  "eye_protection": {"type": "enum", "values": ["none", "safety_glasses", "splash_goggles"]},
  "working_alone": {"type": "bool"},
  "after_hours": {"type": "bool"},
  "supervisor_approval": {"type": "bool"},
  "training_months_ago": {"type": "int", "min": 0, "max": 120},
  "container_opened": {"type": "bool"},
  "months_since_peroxide_test": {"type": "int", "min": 0, "max": 120}
}

RULE LANGUAGE
The rules are a JSON list. Each rule is an object:
  {"id": <ID>, "if": <condition>, "then": <condition>}   ("if" may be left out)
A condition is one of:
  - a comparison {"fact": <fact>, "op": <op>, "value": <value>}
      true/false facts: op "==" or "!=" with value true or false
      one-of facts: op "==" or "!=" with one of the listed options (a string)
      whole-number facts: op "==", "!=", "<", "<=", ">" or ">=" with a whole number
  - {"all": [<condition>, ...]} (all must hold), {"any": [<condition>, ...]} (at least one holds),
    or {"not": <condition>}
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (E2, a practice example that is separate from your task)
Current rules:
[
  {"id": "R1", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}},
  {"id": "R2", "if": {"fact": "is_corrosive", "op": "==", "value": true}, "then": {"not": {"fact": "working_alone", "op": "==", "value": true}}},
  {"id": "R3", "if": {"fact": "quantity_ml", "op": ">", "value": 2000}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}}
]
Amendment: Corrosive work may now be done alone when the amount is 20 mL or less.
Answer:
<rules>
[
  {"id": "R1", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}},
  {"id": "R2", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 20}]}, "then": {"not": {"fact": "working_alone", "op": "==", "value": true}}},
  {"id": "R3", "if": {"fact": "quantity_ml", "op": ">", "value": 2000}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}}
]
</rules>

YOUR TASK
Current rules:
[
  {"id": "R1", "then": {"fact": "training_months_ago", "op": "<=", "value": 12}},
  {"id": "R2", "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R3", "if": {"fact": "is_corrosive", "op": "==", "value": true}, "then": {"fact": "eye_protection", "op": "==", "value": "splash_goggles"}},
  {"id": "R4", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"fact": "container_opened", "op": "==", "value": true}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 6}},
  {"id": "R5", "if": {"all": [{"fact": "working_alone", "op": "==", "value": true}, {"any": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "is_toxic", "op": "==", "value": true}, {"fact": "is_peroxide_former", "op": "==", "value": true}]}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}}
]
Amendment: Opened containers of peroxide-forming chemicals must now be tested for peroxides at least every 3 months, instead of every 6 months.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T2 A (worked example E1, prompt fingerprint 174142655be4)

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
rule R1: training_months_ago <= 12
rule R2: eye_protection != none
rule R3: if is_toxic then in_fume_hood
rule R4: if is_flammable and not in_fume_hood then quantity_ml <= 4000
rule R5: if working_alone and (is_flammable or is_corrosive or is_toxic or is_peroxide_former) then supervisor_approval
Amendment: Toxic chemicals may now be handled outside a fume hood when the amount is 10 mL or less.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T2 B (worked example E1, prompt fingerprint 0500b6ff33d1)

````text
You are updating a laboratory safety policy that is written as formal rules.

FACTS
Each situation (one person doing one piece of lab work) is described by these facts, with their allowed values:
{
  "is_flammable": {"type": "bool"},
  "is_corrosive": {"type": "bool"},
  "is_toxic": {"type": "bool"},
  "is_peroxide_former": {"type": "bool"},
  "quantity_ml": {"type": "int", "min": 0, "max": 20000},
  "in_fume_hood": {"type": "bool"},
  "eye_protection": {"type": "enum", "values": ["none", "safety_glasses", "splash_goggles"]},
  "working_alone": {"type": "bool"},
  "after_hours": {"type": "bool"},
  "supervisor_approval": {"type": "bool"},
  "training_months_ago": {"type": "int", "min": 0, "max": 120},
  "container_opened": {"type": "bool"},
  "months_since_peroxide_test": {"type": "int", "min": 0, "max": 120}
}

RULE LANGUAGE
The rules are a JSON list. Each rule is an object:
  {"id": <ID>, "if": <condition>, "then": <condition>}   ("if" may be left out)
A condition is one of:
  - a comparison {"fact": <fact>, "op": <op>, "value": <value>}
      true/false facts: op "==" or "!=" with value true or false
      one-of facts: op "==" or "!=" with one of the listed options (a string)
      whole-number facts: op "==", "!=", "<", "<=", ">" or ">=" with a whole number
  - {"all": [<condition>, ...]} (all must hold), {"any": [<condition>, ...]} (at least one holds),
    or {"not": <condition>}
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (E1, a practice example that is separate from your task)
Current rules:
[
  {"id": "R1", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 500}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R2", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 1000}},
  {"id": "R3", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"not": {"fact": "container_opened", "op": "==", "value": true}}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 18}}
]
Amendment: The after-hours limit for flammable liquids is lowered from 1000 mL to 500 mL.
Answer:
<rules>
[
  {"id": "R1", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 500}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R2", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 500}},
  {"id": "R3", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"not": {"fact": "container_opened", "op": "==", "value": true}}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 18}}
]
</rules>

YOUR TASK
Current rules:
[
  {"id": "R1", "then": {"fact": "training_months_ago", "op": "<=", "value": 12}},
  {"id": "R2", "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R3", "if": {"fact": "is_toxic", "op": "==", "value": true}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R4", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"not": {"fact": "in_fume_hood", "op": "==", "value": true}}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 4000}},
  {"id": "R5", "if": {"all": [{"fact": "working_alone", "op": "==", "value": true}, {"any": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "is_toxic", "op": "==", "value": true}, {"fact": "is_peroxide_former", "op": "==", "value": true}]}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}}
]
Amendment: Toxic chemicals may now be handled outside a fume hood when the amount is 10 mL or less.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T3 A (worked example E3, prompt fingerprint 2f2819c3d124)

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
rule R1: training_months_ago <= 12
rule R2: eye_protection != none
rule R3: if is_corrosive and quantity_ml > 50 then eye_protection == splash_goggles
rule R4: if is_toxic and quantity_ml > 10 then in_fume_hood
rule R5: if is_peroxide_former and container_opened then months_since_peroxide_test <= 6
Amendment: Splash goggles are now required for all work with corrosives, whatever the amount. The small-quantity exception is withdrawn.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T3 B (worked example E3, prompt fingerprint 0ea2f3f14efa)

````text
You are updating a laboratory safety policy that is written as formal rules.

FACTS
Each situation (one person doing one piece of lab work) is described by these facts, with their allowed values:
{
  "is_flammable": {"type": "bool"},
  "is_corrosive": {"type": "bool"},
  "is_toxic": {"type": "bool"},
  "is_peroxide_former": {"type": "bool"},
  "quantity_ml": {"type": "int", "min": 0, "max": 20000},
  "in_fume_hood": {"type": "bool"},
  "eye_protection": {"type": "enum", "values": ["none", "safety_glasses", "splash_goggles"]},
  "working_alone": {"type": "bool"},
  "after_hours": {"type": "bool"},
  "supervisor_approval": {"type": "bool"},
  "training_months_ago": {"type": "int", "min": 0, "max": 120},
  "container_opened": {"type": "bool"},
  "months_since_peroxide_test": {"type": "int", "min": 0, "max": 120}
}

RULE LANGUAGE
The rules are a JSON list. Each rule is an object:
  {"id": <ID>, "if": <condition>, "then": <condition>}   ("if" may be left out)
A condition is one of:
  - a comparison {"fact": <fact>, "op": <op>, "value": <value>}
      true/false facts: op "==" or "!=" with value true or false
      one-of facts: op "==" or "!=" with one of the listed options (a string)
      whole-number facts: op "==", "!=", "<", "<=", ">" or ">=" with a whole number
  - {"all": [<condition>, ...]} (all must hold), {"any": [<condition>, ...]} (at least one holds),
    or {"not": <condition>}
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (E3, a practice example that is separate from your task)
Current rules:
[
  {"id": "R1", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 250}]}, "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R2", "if": {"all": [{"fact": "after_hours", "op": "==", "value": true}, {"not": {"fact": "supervisor_approval", "op": "==", "value": true}}]}, "then": {"not": {"fact": "is_toxic", "op": "==", "value": true}}},
  {"id": "R3", "then": {"fact": "training_months_ago", "op": "<=", "value": 36}}
]
Amendment: New rule: an opened container of a corrosive chemical may only be handled inside a fume hood.
Answer:
<rules>
[
  {"id": "R1", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 250}]}, "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R2", "if": {"all": [{"fact": "after_hours", "op": "==", "value": true}, {"not": {"fact": "supervisor_approval", "op": "==", "value": true}}]}, "then": {"not": {"fact": "is_toxic", "op": "==", "value": true}}},
  {"id": "R3", "then": {"fact": "training_months_ago", "op": "<=", "value": 36}},
  {"id": "R4", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "container_opened", "op": "==", "value": true}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}}
]
</rules>

YOUR TASK
Current rules:
[
  {"id": "R1", "then": {"fact": "training_months_ago", "op": "<=", "value": 12}},
  {"id": "R2", "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R3", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 50}]}, "then": {"fact": "eye_protection", "op": "==", "value": "splash_goggles"}},
  {"id": "R4", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 10}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R5", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"fact": "container_opened", "op": "==", "value": true}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 6}}
]
Amendment: Splash goggles are now required for all work with corrosives, whatever the amount. The small-quantity exception is withdrawn.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T4 A (worked example E1, prompt fingerprint 83cf5960c201)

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
rule R1: training_months_ago <= 12
rule R2: eye_protection != none
rule R3: if is_corrosive then eye_protection == splash_goggles
rule R4: if is_toxic and quantity_ml > 10 then in_fume_hood
Amendment: New rule: anyone working alone with a hazardous chemical (one that is flammable, corrosive, toxic, or a peroxide former) needs prior approval from their supervisor.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T4 B (worked example E1, prompt fingerprint f162de0b8073)

````text
You are updating a laboratory safety policy that is written as formal rules.

FACTS
Each situation (one person doing one piece of lab work) is described by these facts, with their allowed values:
{
  "is_flammable": {"type": "bool"},
  "is_corrosive": {"type": "bool"},
  "is_toxic": {"type": "bool"},
  "is_peroxide_former": {"type": "bool"},
  "quantity_ml": {"type": "int", "min": 0, "max": 20000},
  "in_fume_hood": {"type": "bool"},
  "eye_protection": {"type": "enum", "values": ["none", "safety_glasses", "splash_goggles"]},
  "working_alone": {"type": "bool"},
  "after_hours": {"type": "bool"},
  "supervisor_approval": {"type": "bool"},
  "training_months_ago": {"type": "int", "min": 0, "max": 120},
  "container_opened": {"type": "bool"},
  "months_since_peroxide_test": {"type": "int", "min": 0, "max": 120}
}

RULE LANGUAGE
The rules are a JSON list. Each rule is an object:
  {"id": <ID>, "if": <condition>, "then": <condition>}   ("if" may be left out)
A condition is one of:
  - a comparison {"fact": <fact>, "op": <op>, "value": <value>}
      true/false facts: op "==" or "!=" with value true or false
      one-of facts: op "==" or "!=" with one of the listed options (a string)
      whole-number facts: op "==", "!=", "<", "<=", ">" or ">=" with a whole number
  - {"all": [<condition>, ...]} (all must hold), {"any": [<condition>, ...]} (at least one holds),
    or {"not": <condition>}
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (E1, a practice example that is separate from your task)
Current rules:
[
  {"id": "R1", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 500}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R2", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 1000}},
  {"id": "R3", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"not": {"fact": "container_opened", "op": "==", "value": true}}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 18}}
]
Amendment: The after-hours limit for flammable liquids is lowered from 1000 mL to 500 mL.
Answer:
<rules>
[
  {"id": "R1", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 500}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R2", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 500}},
  {"id": "R3", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"not": {"fact": "container_opened", "op": "==", "value": true}}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 18}}
]
</rules>

YOUR TASK
Current rules:
[
  {"id": "R1", "then": {"fact": "training_months_ago", "op": "<=", "value": 12}},
  {"id": "R2", "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R3", "if": {"fact": "is_corrosive", "op": "==", "value": true}, "then": {"fact": "eye_protection", "op": "==", "value": "splash_goggles"}},
  {"id": "R4", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 10}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}}
]
Amendment: New rule: anyone working alone with a hazardous chemical (one that is flammable, corrosive, toxic, or a peroxide former) needs prior approval from their supervisor.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T5 A (worked example E2, prompt fingerprint 35f2a39af432)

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
rule R1: training_months_ago <= 12
rule R2: eye_protection != none
rule R3: if is_toxic and quantity_ml > 10 then in_fume_hood
rule R4: if is_flammable and not in_fume_hood then quantity_ml <= 4000
rule R5: if working_alone and (is_flammable or is_corrosive or is_toxic or is_peroxide_former) then supervisor_approval
Amendment: The 4-litre limit on flammable liquids at the open bench is removed from this policy; bench quantities are now covered by the building's fire-code plan.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T5 B (worked example E2, prompt fingerprint 5e73dc14c60d)

````text
You are updating a laboratory safety policy that is written as formal rules.

FACTS
Each situation (one person doing one piece of lab work) is described by these facts, with their allowed values:
{
  "is_flammable": {"type": "bool"},
  "is_corrosive": {"type": "bool"},
  "is_toxic": {"type": "bool"},
  "is_peroxide_former": {"type": "bool"},
  "quantity_ml": {"type": "int", "min": 0, "max": 20000},
  "in_fume_hood": {"type": "bool"},
  "eye_protection": {"type": "enum", "values": ["none", "safety_glasses", "splash_goggles"]},
  "working_alone": {"type": "bool"},
  "after_hours": {"type": "bool"},
  "supervisor_approval": {"type": "bool"},
  "training_months_ago": {"type": "int", "min": 0, "max": 120},
  "container_opened": {"type": "bool"},
  "months_since_peroxide_test": {"type": "int", "min": 0, "max": 120}
}

RULE LANGUAGE
The rules are a JSON list. Each rule is an object:
  {"id": <ID>, "if": <condition>, "then": <condition>}   ("if" may be left out)
A condition is one of:
  - a comparison {"fact": <fact>, "op": <op>, "value": <value>}
      true/false facts: op "==" or "!=" with value true or false
      one-of facts: op "==" or "!=" with one of the listed options (a string)
      whole-number facts: op "==", "!=", "<", "<=", ">" or ">=" with a whole number
  - {"all": [<condition>, ...]} (all must hold), {"any": [<condition>, ...]} (at least one holds),
    or {"not": <condition>}
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (E2, a practice example that is separate from your task)
Current rules:
[
  {"id": "R1", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}},
  {"id": "R2", "if": {"fact": "is_corrosive", "op": "==", "value": true}, "then": {"not": {"fact": "working_alone", "op": "==", "value": true}}},
  {"id": "R3", "if": {"fact": "quantity_ml", "op": ">", "value": 2000}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}}
]
Amendment: Corrosive work may now be done alone when the amount is 20 mL or less.
Answer:
<rules>
[
  {"id": "R1", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}},
  {"id": "R2", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 20}]}, "then": {"not": {"fact": "working_alone", "op": "==", "value": true}}},
  {"id": "R3", "if": {"fact": "quantity_ml", "op": ">", "value": 2000}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}}
]
</rules>

YOUR TASK
Current rules:
[
  {"id": "R1", "then": {"fact": "training_months_ago", "op": "<=", "value": 12}},
  {"id": "R2", "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R3", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 10}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R4", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"not": {"fact": "in_fume_hood", "op": "==", "value": true}}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 4000}},
  {"id": "R5", "if": {"all": [{"fact": "working_alone", "op": "==", "value": true}, {"any": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "is_toxic", "op": "==", "value": true}, {"fact": "is_peroxide_former", "op": "==", "value": true}]}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}}
]
Amendment: The 4-litre limit on flammable liquids at the open bench is removed from this policy; bench quantities are now covered by the building's fire-code plan.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T6 A (worked example E3, prompt fingerprint 842a8008f8c6)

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
rule R1: training_months_ago <= 12
rule R2: eye_protection != none
rule R3: if is_toxic and quantity_ml > 10 then in_fume_hood
rule R4: if working_alone and (is_flammable or is_corrosive or is_toxic or is_peroxide_former) then supervisor_approval
rule R5: if after_hours and is_toxic then not working_alone
Amendment: Researchers may now work alone after hours with toxic chemicals, provided their supervisor has approved it.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T6 B (worked example E3, prompt fingerprint 83646f69bcea)

````text
You are updating a laboratory safety policy that is written as formal rules.

FACTS
Each situation (one person doing one piece of lab work) is described by these facts, with their allowed values:
{
  "is_flammable": {"type": "bool"},
  "is_corrosive": {"type": "bool"},
  "is_toxic": {"type": "bool"},
  "is_peroxide_former": {"type": "bool"},
  "quantity_ml": {"type": "int", "min": 0, "max": 20000},
  "in_fume_hood": {"type": "bool"},
  "eye_protection": {"type": "enum", "values": ["none", "safety_glasses", "splash_goggles"]},
  "working_alone": {"type": "bool"},
  "after_hours": {"type": "bool"},
  "supervisor_approval": {"type": "bool"},
  "training_months_ago": {"type": "int", "min": 0, "max": 120},
  "container_opened": {"type": "bool"},
  "months_since_peroxide_test": {"type": "int", "min": 0, "max": 120}
}

RULE LANGUAGE
The rules are a JSON list. Each rule is an object:
  {"id": <ID>, "if": <condition>, "then": <condition>}   ("if" may be left out)
A condition is one of:
  - a comparison {"fact": <fact>, "op": <op>, "value": <value>}
      true/false facts: op "==" or "!=" with value true or false
      one-of facts: op "==" or "!=" with one of the listed options (a string)
      whole-number facts: op "==", "!=", "<", "<=", ">" or ">=" with a whole number
  - {"all": [<condition>, ...]} (all must hold), {"any": [<condition>, ...]} (at least one holds),
    or {"not": <condition>}
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (E3, a practice example that is separate from your task)
Current rules:
[
  {"id": "R1", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 250}]}, "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R2", "if": {"all": [{"fact": "after_hours", "op": "==", "value": true}, {"not": {"fact": "supervisor_approval", "op": "==", "value": true}}]}, "then": {"not": {"fact": "is_toxic", "op": "==", "value": true}}},
  {"id": "R3", "then": {"fact": "training_months_ago", "op": "<=", "value": 36}}
]
Amendment: New rule: an opened container of a corrosive chemical may only be handled inside a fume hood.
Answer:
<rules>
[
  {"id": "R1", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 250}]}, "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R2", "if": {"all": [{"fact": "after_hours", "op": "==", "value": true}, {"not": {"fact": "supervisor_approval", "op": "==", "value": true}}]}, "then": {"not": {"fact": "is_toxic", "op": "==", "value": true}}},
  {"id": "R3", "then": {"fact": "training_months_ago", "op": "<=", "value": 36}},
  {"id": "R4", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "container_opened", "op": "==", "value": true}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}}
]
</rules>

YOUR TASK
Current rules:
[
  {"id": "R1", "then": {"fact": "training_months_ago", "op": "<=", "value": 12}},
  {"id": "R2", "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R3", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 10}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R4", "if": {"all": [{"fact": "working_alone", "op": "==", "value": true}, {"any": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "is_toxic", "op": "==", "value": true}, {"fact": "is_peroxide_former", "op": "==", "value": true}]}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}},
  {"id": "R5", "if": {"all": [{"fact": "after_hours", "op": "==", "value": true}, {"fact": "is_toxic", "op": "==", "value": true}]}, "then": {"not": {"fact": "working_alone", "op": "==", "value": true}}}
]
Amendment: Researchers may now work alone after hours with toxic chemicals, provided their supervisor has approved it.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T7 A (worked example E1, prompt fingerprint 1d55122ec155)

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
rule R1: training_months_ago <= 12
rule R2: eye_protection != none
rule R3: if is_flammable and not in_fume_hood then quantity_ml <= 4000
rule R4: if is_peroxide_former and container_opened then months_since_peroxide_test <= 6
rule R5: if after_hours and is_flammable then not working_alone
Amendment: Every rule that currently applies to flammable chemicals now also applies to peroxide-forming chemicals, whether or not they are flammable. Nothing else changes.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T7 B (worked example E1, prompt fingerprint c820b33b01cf)

````text
You are updating a laboratory safety policy that is written as formal rules.

FACTS
Each situation (one person doing one piece of lab work) is described by these facts, with their allowed values:
{
  "is_flammable": {"type": "bool"},
  "is_corrosive": {"type": "bool"},
  "is_toxic": {"type": "bool"},
  "is_peroxide_former": {"type": "bool"},
  "quantity_ml": {"type": "int", "min": 0, "max": 20000},
  "in_fume_hood": {"type": "bool"},
  "eye_protection": {"type": "enum", "values": ["none", "safety_glasses", "splash_goggles"]},
  "working_alone": {"type": "bool"},
  "after_hours": {"type": "bool"},
  "supervisor_approval": {"type": "bool"},
  "training_months_ago": {"type": "int", "min": 0, "max": 120},
  "container_opened": {"type": "bool"},
  "months_since_peroxide_test": {"type": "int", "min": 0, "max": 120}
}

RULE LANGUAGE
The rules are a JSON list. Each rule is an object:
  {"id": <ID>, "if": <condition>, "then": <condition>}   ("if" may be left out)
A condition is one of:
  - a comparison {"fact": <fact>, "op": <op>, "value": <value>}
      true/false facts: op "==" or "!=" with value true or false
      one-of facts: op "==" or "!=" with one of the listed options (a string)
      whole-number facts: op "==", "!=", "<", "<=", ">" or ">=" with a whole number
  - {"all": [<condition>, ...]} (all must hold), {"any": [<condition>, ...]} (at least one holds),
    or {"not": <condition>}
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (E1, a practice example that is separate from your task)
Current rules:
[
  {"id": "R1", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 500}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R2", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 1000}},
  {"id": "R3", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"not": {"fact": "container_opened", "op": "==", "value": true}}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 18}}
]
Amendment: The after-hours limit for flammable liquids is lowered from 1000 mL to 500 mL.
Answer:
<rules>
[
  {"id": "R1", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 500}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R2", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 500}},
  {"id": "R3", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"not": {"fact": "container_opened", "op": "==", "value": true}}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 18}}
]
</rules>

YOUR TASK
Current rules:
[
  {"id": "R1", "then": {"fact": "training_months_ago", "op": "<=", "value": 12}},
  {"id": "R2", "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R3", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"not": {"fact": "in_fume_hood", "op": "==", "value": true}}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 4000}},
  {"id": "R4", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"fact": "container_opened", "op": "==", "value": true}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 6}},
  {"id": "R5", "if": {"all": [{"fact": "after_hours", "op": "==", "value": true}, {"fact": "is_flammable", "op": "==", "value": true}]}, "then": {"not": {"fact": "working_alone", "op": "==", "value": true}}}
]
Amendment: Every rule that currently applies to flammable chemicals now also applies to peroxide-forming chemicals, whether or not they are flammable. Nothing else changes.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T8 A (worked example E2, prompt fingerprint 09e164db0624)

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
rule R1: training_months_ago <= 12
rule R2: eye_protection != none
rule R3: if is_corrosive then eye_protection == splash_goggles
rule R4: if is_toxic and quantity_ml > 10 then in_fume_hood
rule R5: if working_alone and (is_flammable or is_corrosive or is_toxic or is_peroxide_former) then supervisor_approval
Amendment: Eye protection must be worn whenever corrosive chemicals are handled.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## T8 B (worked example E2, prompt fingerprint 75841f825958)

````text
You are updating a laboratory safety policy that is written as formal rules.

FACTS
Each situation (one person doing one piece of lab work) is described by these facts, with their allowed values:
{
  "is_flammable": {"type": "bool"},
  "is_corrosive": {"type": "bool"},
  "is_toxic": {"type": "bool"},
  "is_peroxide_former": {"type": "bool"},
  "quantity_ml": {"type": "int", "min": 0, "max": 20000},
  "in_fume_hood": {"type": "bool"},
  "eye_protection": {"type": "enum", "values": ["none", "safety_glasses", "splash_goggles"]},
  "working_alone": {"type": "bool"},
  "after_hours": {"type": "bool"},
  "supervisor_approval": {"type": "bool"},
  "training_months_ago": {"type": "int", "min": 0, "max": 120},
  "container_opened": {"type": "bool"},
  "months_since_peroxide_test": {"type": "int", "min": 0, "max": 120}
}

RULE LANGUAGE
The rules are a JSON list. Each rule is an object:
  {"id": <ID>, "if": <condition>, "then": <condition>}   ("if" may be left out)
A condition is one of:
  - a comparison {"fact": <fact>, "op": <op>, "value": <value>}
      true/false facts: op "==" or "!=" with value true or false
      one-of facts: op "==" or "!=" with one of the listed options (a string)
      whole-number facts: op "==", "!=", "<", "<=", ">" or ">=" with a whole number
  - {"all": [<condition>, ...]} (all must hold), {"any": [<condition>, ...]} (at least one holds),
    or {"not": <condition>}
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (E2, a practice example that is separate from your task)
Current rules:
[
  {"id": "R1", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}},
  {"id": "R2", "if": {"fact": "is_corrosive", "op": "==", "value": true}, "then": {"not": {"fact": "working_alone", "op": "==", "value": true}}},
  {"id": "R3", "if": {"fact": "quantity_ml", "op": ">", "value": 2000}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}}
]
Amendment: Corrosive work may now be done alone when the amount is 20 mL or less.
Answer:
<rules>
[
  {"id": "R1", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}},
  {"id": "R2", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 20}]}, "then": {"not": {"fact": "working_alone", "op": "==", "value": true}}},
  {"id": "R3", "if": {"fact": "quantity_ml", "op": ">", "value": 2000}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}}
]
</rules>

YOUR TASK
Current rules:
[
  {"id": "R1", "then": {"fact": "training_months_ago", "op": "<=", "value": 12}},
  {"id": "R2", "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R3", "if": {"fact": "is_corrosive", "op": "==", "value": true}, "then": {"fact": "eye_protection", "op": "==", "value": "splash_goggles"}},
  {"id": "R4", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 10}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R5", "if": {"all": [{"fact": "working_alone", "op": "==", "value": true}, {"any": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "is_toxic", "op": "==", "value": true}, {"fact": "is_peroxide_former", "op": "==", "value": true}]}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}}
]
Amendment: Eye protection must be worn whenever corrosive chemicals are handled.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## H1 A (worked example E3, prompt fingerprint 163e44f8b942)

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
rule R1: training_months_ago <= 12
rule R2: eye_protection != none
rule R3: if is_corrosive and quantity_ml > 50 then eye_protection == splash_goggles
rule R4: if is_toxic and quantity_ml > 10 then in_fume_hood
rule R5: if is_flammable and not in_fume_hood then quantity_ml <= 4000
rule R6: if is_peroxide_former and container_opened then months_since_peroxide_test <= 6
rule R7: if working_alone and (is_flammable or is_corrosive or is_toxic or is_peroxide_former) then supervisor_approval
rule R8: if after_hours and (is_toxic or is_corrosive) then not working_alone
Amendment: The small-quantity fume-hood exception for toxic chemicals no longer applies if the chemical is also a peroxide former.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## H1 B (worked example E3, prompt fingerprint 91c714d6ca59)

````text
You are updating a laboratory safety policy that is written as formal rules.

FACTS
Each situation (one person doing one piece of lab work) is described by these facts, with their allowed values:
{
  "is_flammable": {"type": "bool"},
  "is_corrosive": {"type": "bool"},
  "is_toxic": {"type": "bool"},
  "is_peroxide_former": {"type": "bool"},
  "quantity_ml": {"type": "int", "min": 0, "max": 20000},
  "in_fume_hood": {"type": "bool"},
  "eye_protection": {"type": "enum", "values": ["none", "safety_glasses", "splash_goggles"]},
  "working_alone": {"type": "bool"},
  "after_hours": {"type": "bool"},
  "supervisor_approval": {"type": "bool"},
  "training_months_ago": {"type": "int", "min": 0, "max": 120},
  "container_opened": {"type": "bool"},
  "months_since_peroxide_test": {"type": "int", "min": 0, "max": 120}
}

RULE LANGUAGE
The rules are a JSON list. Each rule is an object:
  {"id": <ID>, "if": <condition>, "then": <condition>}   ("if" may be left out)
A condition is one of:
  - a comparison {"fact": <fact>, "op": <op>, "value": <value>}
      true/false facts: op "==" or "!=" with value true or false
      one-of facts: op "==" or "!=" with one of the listed options (a string)
      whole-number facts: op "==", "!=", "<", "<=", ">" or ">=" with a whole number
  - {"all": [<condition>, ...]} (all must hold), {"any": [<condition>, ...]} (at least one holds),
    or {"not": <condition>}
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (E3, a practice example that is separate from your task)
Current rules:
[
  {"id": "R1", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 250}]}, "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R2", "if": {"all": [{"fact": "after_hours", "op": "==", "value": true}, {"not": {"fact": "supervisor_approval", "op": "==", "value": true}}]}, "then": {"not": {"fact": "is_toxic", "op": "==", "value": true}}},
  {"id": "R3", "then": {"fact": "training_months_ago", "op": "<=", "value": 36}}
]
Amendment: New rule: an opened container of a corrosive chemical may only be handled inside a fume hood.
Answer:
<rules>
[
  {"id": "R1", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 250}]}, "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R2", "if": {"all": [{"fact": "after_hours", "op": "==", "value": true}, {"not": {"fact": "supervisor_approval", "op": "==", "value": true}}]}, "then": {"not": {"fact": "is_toxic", "op": "==", "value": true}}},
  {"id": "R3", "then": {"fact": "training_months_ago", "op": "<=", "value": 36}},
  {"id": "R4", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "container_opened", "op": "==", "value": true}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}}
]
</rules>

YOUR TASK
Current rules:
[
  {"id": "R1", "then": {"fact": "training_months_ago", "op": "<=", "value": 12}},
  {"id": "R2", "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R3", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 50}]}, "then": {"fact": "eye_protection", "op": "==", "value": "splash_goggles"}},
  {"id": "R4", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 10}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R5", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"not": {"fact": "in_fume_hood", "op": "==", "value": true}}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 4000}},
  {"id": "R6", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"fact": "container_opened", "op": "==", "value": true}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 6}},
  {"id": "R7", "if": {"all": [{"fact": "working_alone", "op": "==", "value": true}, {"any": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "is_toxic", "op": "==", "value": true}, {"fact": "is_peroxide_former", "op": "==", "value": true}]}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}},
  {"id": "R8", "if": {"all": [{"fact": "after_hours", "op": "==", "value": true}, {"any": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "is_corrosive", "op": "==", "value": true}]}]}, "then": {"not": {"fact": "working_alone", "op": "==", "value": true}}}
]
Amendment: The small-quantity fume-hood exception for toxic chemicals no longer applies if the chemical is also a peroxide former.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## H2 A (worked example E1, prompt fingerprint 651e60155e86)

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
rule R1: training_months_ago <= 12
rule R2: eye_protection != none
rule R3: if is_corrosive and quantity_ml > 50 then eye_protection == splash_goggles
rule R4: if is_toxic and quantity_ml > 10 then in_fume_hood
rule R5: if is_flammable and not in_fume_hood then quantity_ml <= 4000
rule R6: if is_peroxide_former and container_opened then months_since_peroxide_test <= 6
rule R7: if working_alone and (is_flammable or is_corrosive or is_toxic or is_peroxide_former) then supervisor_approval
rule R8: if after_hours and (is_toxic or is_corrosive) then not working_alone
Amendment: Safety training now only needs renewing every 24 months, except that anyone working alone after hours must have trained within the last 6 months.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## H2 B (worked example E1, prompt fingerprint 1e2efb54bfa8)

````text
You are updating a laboratory safety policy that is written as formal rules.

FACTS
Each situation (one person doing one piece of lab work) is described by these facts, with their allowed values:
{
  "is_flammable": {"type": "bool"},
  "is_corrosive": {"type": "bool"},
  "is_toxic": {"type": "bool"},
  "is_peroxide_former": {"type": "bool"},
  "quantity_ml": {"type": "int", "min": 0, "max": 20000},
  "in_fume_hood": {"type": "bool"},
  "eye_protection": {"type": "enum", "values": ["none", "safety_glasses", "splash_goggles"]},
  "working_alone": {"type": "bool"},
  "after_hours": {"type": "bool"},
  "supervisor_approval": {"type": "bool"},
  "training_months_ago": {"type": "int", "min": 0, "max": 120},
  "container_opened": {"type": "bool"},
  "months_since_peroxide_test": {"type": "int", "min": 0, "max": 120}
}

RULE LANGUAGE
The rules are a JSON list. Each rule is an object:
  {"id": <ID>, "if": <condition>, "then": <condition>}   ("if" may be left out)
A condition is one of:
  - a comparison {"fact": <fact>, "op": <op>, "value": <value>}
      true/false facts: op "==" or "!=" with value true or false
      one-of facts: op "==" or "!=" with one of the listed options (a string)
      whole-number facts: op "==", "!=", "<", "<=", ">" or ">=" with a whole number
  - {"all": [<condition>, ...]} (all must hold), {"any": [<condition>, ...]} (at least one holds),
    or {"not": <condition>}
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (E1, a practice example that is separate from your task)
Current rules:
[
  {"id": "R1", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 500}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R2", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 1000}},
  {"id": "R3", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"not": {"fact": "container_opened", "op": "==", "value": true}}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 18}}
]
Amendment: The after-hours limit for flammable liquids is lowered from 1000 mL to 500 mL.
Answer:
<rules>
[
  {"id": "R1", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 500}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R2", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "after_hours", "op": "==", "value": true}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 500}},
  {"id": "R3", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"not": {"fact": "container_opened", "op": "==", "value": true}}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 18}}
]
</rules>

YOUR TASK
Current rules:
[
  {"id": "R1", "then": {"fact": "training_months_ago", "op": "<=", "value": 12}},
  {"id": "R2", "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R3", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 50}]}, "then": {"fact": "eye_protection", "op": "==", "value": "splash_goggles"}},
  {"id": "R4", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 10}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R5", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"not": {"fact": "in_fume_hood", "op": "==", "value": true}}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 4000}},
  {"id": "R6", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"fact": "container_opened", "op": "==", "value": true}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 6}},
  {"id": "R7", "if": {"all": [{"fact": "working_alone", "op": "==", "value": true}, {"any": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "is_toxic", "op": "==", "value": true}, {"fact": "is_peroxide_former", "op": "==", "value": true}]}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}},
  {"id": "R8", "if": {"all": [{"fact": "after_hours", "op": "==", "value": true}, {"any": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "is_corrosive", "op": "==", "value": true}]}]}, "then": {"not": {"fact": "working_alone", "op": "==", "value": true}}}
]
Amendment: Safety training now only needs renewing every 24 months, except that anyone working alone after hours must have trained within the last 6 months.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## H3 A (worked example E3, prompt fingerprint 08693504027e)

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
rule R1: training_months_ago <= 12
rule R2: eye_protection != none
rule R3: if is_corrosive and quantity_ml > 50 then eye_protection == splash_goggles
rule R4: if is_toxic and quantity_ml > 10 then in_fume_hood
rule R5: if is_flammable and not in_fume_hood then quantity_ml <= 4000
rule R6: if is_peroxide_former and container_opened then months_since_peroxide_test <= 6
rule R7: if working_alone and (is_flammable or is_corrosive or is_toxic or is_peroxide_former) then supervisor_approval
rule R8: if after_hours and (is_toxic or is_corrosive) then not working_alone
Amendment: The rule against working alone after hours no longer applies to corrosive work done inside a fume hood. It still applies to anything toxic.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## H3 B (worked example E3, prompt fingerprint 8294886e4799)

````text
You are updating a laboratory safety policy that is written as formal rules.

FACTS
Each situation (one person doing one piece of lab work) is described by these facts, with their allowed values:
{
  "is_flammable": {"type": "bool"},
  "is_corrosive": {"type": "bool"},
  "is_toxic": {"type": "bool"},
  "is_peroxide_former": {"type": "bool"},
  "quantity_ml": {"type": "int", "min": 0, "max": 20000},
  "in_fume_hood": {"type": "bool"},
  "eye_protection": {"type": "enum", "values": ["none", "safety_glasses", "splash_goggles"]},
  "working_alone": {"type": "bool"},
  "after_hours": {"type": "bool"},
  "supervisor_approval": {"type": "bool"},
  "training_months_ago": {"type": "int", "min": 0, "max": 120},
  "container_opened": {"type": "bool"},
  "months_since_peroxide_test": {"type": "int", "min": 0, "max": 120}
}

RULE LANGUAGE
The rules are a JSON list. Each rule is an object:
  {"id": <ID>, "if": <condition>, "then": <condition>}   ("if" may be left out)
A condition is one of:
  - a comparison {"fact": <fact>, "op": <op>, "value": <value>}
      true/false facts: op "==" or "!=" with value true or false
      one-of facts: op "==" or "!=" with one of the listed options (a string)
      whole-number facts: op "==", "!=", "<", "<=", ">" or ">=" with a whole number
  - {"all": [<condition>, ...]} (all must hold), {"any": [<condition>, ...]} (at least one holds),
    or {"not": <condition>}
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (E3, a practice example that is separate from your task)
Current rules:
[
  {"id": "R1", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 250}]}, "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R2", "if": {"all": [{"fact": "after_hours", "op": "==", "value": true}, {"not": {"fact": "supervisor_approval", "op": "==", "value": true}}]}, "then": {"not": {"fact": "is_toxic", "op": "==", "value": true}}},
  {"id": "R3", "then": {"fact": "training_months_ago", "op": "<=", "value": 36}}
]
Amendment: New rule: an opened container of a corrosive chemical may only be handled inside a fume hood.
Answer:
<rules>
[
  {"id": "R1", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 250}]}, "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R2", "if": {"all": [{"fact": "after_hours", "op": "==", "value": true}, {"not": {"fact": "supervisor_approval", "op": "==", "value": true}}]}, "then": {"not": {"fact": "is_toxic", "op": "==", "value": true}}},
  {"id": "R3", "then": {"fact": "training_months_ago", "op": "<=", "value": 36}},
  {"id": "R4", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "container_opened", "op": "==", "value": true}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}}
]
</rules>

YOUR TASK
Current rules:
[
  {"id": "R1", "then": {"fact": "training_months_ago", "op": "<=", "value": 12}},
  {"id": "R2", "then": {"fact": "eye_protection", "op": "!=", "value": "none"}},
  {"id": "R3", "if": {"all": [{"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 50}]}, "then": {"fact": "eye_protection", "op": "==", "value": "splash_goggles"}},
  {"id": "R4", "if": {"all": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "quantity_ml", "op": ">", "value": 10}]}, "then": {"fact": "in_fume_hood", "op": "==", "value": true}},
  {"id": "R5", "if": {"all": [{"fact": "is_flammable", "op": "==", "value": true}, {"not": {"fact": "in_fume_hood", "op": "==", "value": true}}]}, "then": {"fact": "quantity_ml", "op": "<=", "value": 4000}},
  {"id": "R6", "if": {"all": [{"fact": "is_peroxide_former", "op": "==", "value": true}, {"fact": "container_opened", "op": "==", "value": true}]}, "then": {"fact": "months_since_peroxide_test", "op": "<=", "value": 6}},
  {"id": "R7", "if": {"all": [{"fact": "working_alone", "op": "==", "value": true}, {"any": [{"fact": "is_flammable", "op": "==", "value": true}, {"fact": "is_corrosive", "op": "==", "value": true}, {"fact": "is_toxic", "op": "==", "value": true}, {"fact": "is_peroxide_former", "op": "==", "value": true}]}]}, "then": {"fact": "supervisor_approval", "op": "==", "value": true}},
  {"id": "R8", "if": {"all": [{"fact": "after_hours", "op": "==", "value": true}, {"any": [{"fact": "is_toxic", "op": "==", "value": true}, {"fact": "is_corrosive", "op": "==", "value": true}]}]}, "then": {"not": {"fact": "working_alone", "op": "==", "value": true}}}
]
Amendment: The rule against working alone after hours no longer applies to corrosive work done inside a fume hood. It still applies to anything toxic.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````
