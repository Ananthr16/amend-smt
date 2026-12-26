# Spot-check prompts: library_lending, train split (v2, Notation A)

12 tasks, one of each harder kind, picked at random (seed 20270701).

1. Copy results/spot_check_train_library_lending_replies_template.txt to results/spot_check_train_library_lending_replies.txt and put the model name on its first line.
2. Paste each prompt below into a fresh chat (only the text inside the box).
3. Copy the full reply under the matching header in results/spot_check_train_library_lending_replies.txt.
4. Run `python grade_results.py results/spot_check_train_library_lending_replies.txt --tasks-file spot_check_train_library_lending_tasks.jsonl`.

## LLS005 A (prompt fingerprint e344af448886)

````text
You are updating a library lending policy that is written as formal rules.

FACTS
Each situation (one borrower taking out one item) is described by these facts, with their allowed values:
fact is_rare_edition: bool
fact is_new_release: bool
fact is_reference_work: bool
fact is_local_history: bool
fact loan_weeks: int 0..52
fact reserved_by_other: bool
fact kept_in_reading_room: bool
fact deposit_paid: bool
fact owes_fines: bool
fact reader_type: one of junior, adult, researcher
fact pickup_method: one of mail, locker, counter
fact renewals_used: int 0..24
fact titles_out: int 0..80

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example deposit_paid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example pickup_method != mail)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example loan_weeks > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (LE3, a practice example that is separate from your task)
Current rules:
rule R1: if is_rare_edition and titles_out > 17 then not owes_fines
rule R2: if owes_fines and not deposit_paid then not is_local_history
rule R3: loan_weeks <= 45
Amendment: Reference works that someone else has reserved have to be handed over at the counter.
Answer:
<rules>
rule R1: if is_rare_edition and titles_out > 17 then not owes_fines
rule R2: if owes_fines and not deposit_paid then not is_local_history
rule R3: loan_weeks <= 45
rule R4: if is_reference_work and reserved_by_other then pickup_method == counter
</rules>

YOUR TASK
Current rules:
rule R1: if is_reference_work and owes_fines then pickup_method == counter
rule R2: if (is_rare_edition or is_reference_work) and owes_fines and not kept_in_reading_room then not reserved_by_other
rule R3: if is_local_history and not kept_in_reading_room then titles_out <= 8
rule R4: if is_rare_edition or is_new_release then loan_weeks <= 6
rule R5: if reserved_by_other and is_reference_work then reader_type == researcher
Amendment: The exemption for borrowers without unpaid fines under the counter-pickup rule for reference works lapses where the item is also a local-history title.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## LLS007 A (prompt fingerprint 69216f379882)

````text
You are updating a library lending policy that is written as formal rules.

FACTS
Each situation (one borrower taking out one item) is described by these facts, with their allowed values:
fact is_rare_edition: bool
fact is_new_release: bool
fact is_reference_work: bool
fact is_local_history: bool
fact loan_weeks: int 0..52
fact reserved_by_other: bool
fact kept_in_reading_room: bool
fact deposit_paid: bool
fact owes_fines: bool
fact reader_type: one of junior, adult, researcher
fact pickup_method: one of mail, locker, counter
fact renewals_used: int 0..24
fact titles_out: int 0..80

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example deposit_paid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example pickup_method != mail)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example loan_weeks > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (LE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_new_release and reserved_by_other then kept_in_reading_room
rule R2: if is_local_history then deposit_paid
rule R3: if loan_weeks > 30 then reader_type == researcher
Amendment: Borrowers who have no more than 9 titles out can take a local-history title without a deposit.
Answer:
<rules>
rule R1: if is_new_release and reserved_by_other then kept_in_reading_room
rule R2: if is_local_history and titles_out > 9 then deposit_paid
rule R3: if loan_weeks > 30 then reader_type == researcher
</rules>

YOUR TASK
Current rules:
rule R1: if is_new_release and reserved_by_other and not kept_in_reading_room and pickup_method != counter then reader_type == researcher
rule R2: renewals_used <= 5
rule R3: if is_rare_edition and reserved_by_other then titles_out <= 5
rule R4: if is_reference_work or is_local_history then kept_in_reading_room
rule R5: if reader_type == junior and reserved_by_other and (is_rare_edition or is_reference_work) then not owes_fines
Amendment: Where the item is picked up at the counter, the unpaid-fines ban for rare editions or reference works reserved by someone else and lent to junior readers shrinks to cover just reference works, even ones that double as rare editions.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## LLS013 A (prompt fingerprint bb8283c98965)

````text
You are updating a library lending policy that is written as formal rules.

FACTS
Each situation (one borrower taking out one item) is described by these facts, with their allowed values:
fact is_rare_edition: bool
fact is_new_release: bool
fact is_reference_work: bool
fact is_local_history: bool
fact loan_weeks: int 0..52
fact reserved_by_other: bool
fact kept_in_reading_room: bool
fact deposit_paid: bool
fact owes_fines: bool
fact reader_type: one of junior, adult, researcher
fact pickup_method: one of mail, locker, counter
fact renewals_used: int 0..24
fact titles_out: int 0..80

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example deposit_paid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example pickup_method != mail)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example loan_weeks > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (LE3, a practice example that is separate from your task)
Current rules:
rule R1: if is_rare_edition and titles_out > 17 then not owes_fines
rule R2: if owes_fines and not deposit_paid then not is_local_history
rule R3: loan_weeks <= 45
Amendment: Reference works that someone else has reserved have to be handed over at the counter.
Answer:
<rules>
rule R1: if is_rare_edition and titles_out > 17 then not owes_fines
rule R2: if owes_fines and not deposit_paid then not is_local_history
rule R3: loan_weeks <= 45
rule R4: if is_reference_work and reserved_by_other then pickup_method == counter
</rules>

YOUR TASK
Current rules:
rule R1: if is_rare_edition then reader_type == researcher
rule R2: if reserved_by_other and is_new_release then not owes_fines
rule R3: if is_new_release or is_reference_work then deposit_paid
rule R4: if is_rare_edition and owes_fines then deposit_paid
rule R5: if is_local_history and reader_type == junior and pickup_method != counter then titles_out <= 8
rule R6: if is_rare_edition and owes_fines then titles_out <= 15
rule R7: if owes_fines and is_local_history and titles_out > 8 then kept_in_reading_room
Amendment: Under the reading-room rule for local-history titles lent to borrowers with unpaid fines, borrowers with at most 8 titles out hand their exemption over to loans of 4 weeks or less.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## LLS022 A (prompt fingerprint 6cca2761fa8f)

````text
You are updating a library lending policy that is written as formal rules.

FACTS
Each situation (one borrower taking out one item) is described by these facts, with their allowed values:
fact is_rare_edition: bool
fact is_new_release: bool
fact is_reference_work: bool
fact is_local_history: bool
fact loan_weeks: int 0..52
fact reserved_by_other: bool
fact kept_in_reading_room: bool
fact deposit_paid: bool
fact owes_fines: bool
fact reader_type: one of junior, adult, researcher
fact pickup_method: one of mail, locker, counter
fact renewals_used: int 0..24
fact titles_out: int 0..80

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example deposit_paid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example pickup_method != mail)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example loan_weeks > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (LE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_rare_edition and loan_weeks > 11 then deposit_paid
rule R2: if is_new_release and reader_type == junior then loan_weeks <= 9
rule R3: if is_local_history and not kept_in_reading_room then renewals_used <= 7
Amendment: A new release can go out to a junior reader for 5 weeks at most, not 9.
Answer:
<rules>
rule R1: if is_rare_edition and loan_weeks > 11 then deposit_paid
rule R2: if is_new_release and reader_type == junior then loan_weeks <= 5
rule R3: if is_local_history and not kept_in_reading_room then renewals_used <= 7
</rules>

YOUR TASK
Current rules:
rule R1: if owes_fines and (is_new_release or is_local_history) then titles_out <= 25
rule R2: if is_reference_work then loan_weeks <= 3
rule R3: if (is_rare_edition or is_reference_work) and pickup_method == mail and loan_weeks > 2 then not owes_fines
rule R4: if is_new_release and owes_fines and reserved_by_other and loan_weeks > 2 then deposit_paid
rule R5: if is_reference_work and owes_fines then titles_out <= 15
rule R6: if is_new_release and pickup_method == mail and not deposit_paid then reader_type == researcher
Amendment: Reference works, even ones that double as rare editions, forfeit the exemption for loans of 2 weeks or less under the unpaid-fines ban for rare editions or reference works sent by mail, while other rare editions retain it.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## LLS023 A (prompt fingerprint 8282d1c02d36)

````text
You are updating a library lending policy that is written as formal rules.

FACTS
Each situation (one borrower taking out one item) is described by these facts, with their allowed values:
fact is_rare_edition: bool
fact is_new_release: bool
fact is_reference_work: bool
fact is_local_history: bool
fact loan_weeks: int 0..52
fact reserved_by_other: bool
fact kept_in_reading_room: bool
fact deposit_paid: bool
fact owes_fines: bool
fact reader_type: one of junior, adult, researcher
fact pickup_method: one of mail, locker, counter
fact renewals_used: int 0..24
fact titles_out: int 0..80

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example deposit_paid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example pickup_method != mail)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example loan_weeks > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (LE3, a practice example that is separate from your task)
Current rules:
rule R1: if is_rare_edition and titles_out > 17 then not owes_fines
rule R2: if owes_fines and not deposit_paid then not is_local_history
rule R3: loan_weeks <= 45
Amendment: Reference works that someone else has reserved have to be handed over at the counter.
Answer:
<rules>
rule R1: if is_rare_edition and titles_out > 17 then not owes_fines
rule R2: if owes_fines and not deposit_paid then not is_local_history
rule R3: loan_weeks <= 45
rule R4: if is_reference_work and reserved_by_other then pickup_method == counter
</rules>

YOUR TASK
Current rules:
rule R1: if is_local_history then deposit_paid
rule R2: if is_reference_work and owes_fines and not kept_in_reading_room and reader_type != researcher then not reserved_by_other
rule R3: if owes_fines then renewals_used <= 4
rule R4: if is_rare_edition then titles_out <= 5
rule R5: if is_local_history and reserved_by_other then kept_in_reading_room
rule R6: if not kept_in_reading_room and is_rare_edition then not owes_fines
rule R7: if is_local_history and reader_type == junior and pickup_method == mail then not reserved_by_other
Amendment: The titles-out cap for rare editions climbs from 5 titles to 12 titles, but drops to 3 titles where the item is reserved by someone else and is a reference work.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## LLS024 A (prompt fingerprint f56bfbea86e4)

````text
You are updating a library lending policy that is written as formal rules.

FACTS
Each situation (one borrower taking out one item) is described by these facts, with their allowed values:
fact is_rare_edition: bool
fact is_new_release: bool
fact is_reference_work: bool
fact is_local_history: bool
fact loan_weeks: int 0..52
fact reserved_by_other: bool
fact kept_in_reading_room: bool
fact deposit_paid: bool
fact owes_fines: bool
fact reader_type: one of junior, adult, researcher
fact pickup_method: one of mail, locker, counter
fact renewals_used: int 0..24
fact titles_out: int 0..80

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example deposit_paid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example pickup_method != mail)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example loan_weeks > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (LE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_rare_edition and loan_weeks > 11 then deposit_paid
rule R2: if is_new_release and reader_type == junior then loan_weeks <= 9
rule R3: if is_local_history and not kept_in_reading_room then renewals_used <= 7
Amendment: A new release can go out to a junior reader for 5 weeks at most, not 9.
Answer:
<rules>
rule R1: if is_rare_edition and loan_weeks > 11 then deposit_paid
rule R2: if is_new_release and reader_type == junior then loan_weeks <= 5
rule R3: if is_local_history and not kept_in_reading_room then renewals_used <= 7
</rules>

YOUR TASK
Current rules:
rule R1: if pickup_method == mail and is_local_history and owes_fines then deposit_paid
rule R2: if is_reference_work and pickup_method != counter then loan_weeks <= 2
rule R3: if is_rare_edition and titles_out > 3 then not reserved_by_other
rule R4: if is_new_release then renewals_used <= 6
rule R5: if is_new_release and owes_fines and not deposit_paid then titles_out <= 3
rule R6: if is_reference_work then deposit_paid
rule R7: if owes_fines and reserved_by_other and is_rare_edition and loan_weeks > 3 then reader_type == researcher
Amendment: Under the researchers-only rule for rare editions reserved by someone else and lent to borrowers with unpaid fines, the exemption shifts from loans of 3 weeks or less to loans of 1 week or less.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## LLS035 A (prompt fingerprint 4bd67129f2b3)

````text
You are updating a library lending policy that is written as formal rules.

FACTS
Each situation (one borrower taking out one item) is described by these facts, with their allowed values:
fact is_rare_edition: bool
fact is_new_release: bool
fact is_reference_work: bool
fact is_local_history: bool
fact loan_weeks: int 0..52
fact reserved_by_other: bool
fact kept_in_reading_room: bool
fact deposit_paid: bool
fact owes_fines: bool
fact reader_type: one of junior, adult, researcher
fact pickup_method: one of mail, locker, counter
fact renewals_used: int 0..24
fact titles_out: int 0..80

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example deposit_paid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example pickup_method != mail)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example loan_weeks > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (LE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_new_release and reserved_by_other then kept_in_reading_room
rule R2: if is_local_history then deposit_paid
rule R3: if loan_weeks > 30 then reader_type == researcher
Amendment: Borrowers who have no more than 9 titles out can take a local-history title without a deposit.
Answer:
<rules>
rule R1: if is_new_release and reserved_by_other then kept_in_reading_room
rule R2: if is_local_history and titles_out > 9 then deposit_paid
rule R3: if loan_weeks > 30 then reader_type == researcher
</rules>

YOUR TASK
Current rules:
rule R1: if is_rare_edition and not kept_in_reading_room then not reserved_by_other
rule R2: if is_new_release then deposit_paid
rule R3: if is_rare_edition and reserved_by_other and pickup_method == mail then deposit_paid
rule R4: if is_local_history then loan_weeks <= 4
rule R5: if reserved_by_other and not kept_in_reading_room and is_new_release and loan_weeks > 1 then reader_type == researcher
rule R6: if reserved_by_other and (is_rare_edition or is_new_release or is_reference_work or is_local_history) and loan_weeks > 3 then pickup_method == counter
rule R7: if (is_rare_edition or is_local_history) and owes_fines and pickup_method == mail and not deposit_paid then titles_out <= 25
rule R8: if is_rare_edition and reader_type == junior and pickup_method == mail then kept_in_reading_room
Amendment: The deposit requirement for new releases is set aside where the borrower is a researcher, and so is the deposit requirement for rare editions reserved by someone else and sent by mail.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## LLS039 A (prompt fingerprint 3199fde33207)

````text
You are updating a library lending policy that is written as formal rules.

FACTS
Each situation (one borrower taking out one item) is described by these facts, with their allowed values:
fact is_rare_edition: bool
fact is_new_release: bool
fact is_reference_work: bool
fact is_local_history: bool
fact loan_weeks: int 0..52
fact reserved_by_other: bool
fact kept_in_reading_room: bool
fact deposit_paid: bool
fact owes_fines: bool
fact reader_type: one of junior, adult, researcher
fact pickup_method: one of mail, locker, counter
fact renewals_used: int 0..24
fact titles_out: int 0..80

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example deposit_paid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example pickup_method != mail)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example loan_weeks > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (LE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_rare_edition and loan_weeks > 11 then deposit_paid
rule R2: if is_new_release and reader_type == junior then loan_weeks <= 9
rule R3: if is_local_history and not kept_in_reading_room then renewals_used <= 7
Amendment: A new release can go out to a junior reader for 5 weeks at most, not 9.
Answer:
<rules>
rule R1: if is_rare_edition and loan_weeks > 11 then deposit_paid
rule R2: if is_new_release and reader_type == junior then loan_weeks <= 5
rule R3: if is_local_history and not kept_in_reading_room then renewals_used <= 7
</rules>

YOUR TASK
Current rules:
rule R1: if is_local_history and reserved_by_other and not is_reference_work then pickup_method == locker
rule R2: if is_rare_edition and reader_type == junior and pickup_method == mail then titles_out <= 10
rule R3: if (is_new_release or is_reference_work) and reader_type != researcher then deposit_paid
rule R4: if owes_fines and pickup_method == mail and is_new_release then loan_weeks <= 3
rule R5: if is_reference_work and reserved_by_other then pickup_method == counter
Amendment: An item that is both a reference work and a local-history title comes under the pickup rule for local-history titles reserved by someone else from today, not under the pickup rule for reference works reserved by someone else.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## LLS046 A (prompt fingerprint fe5f212e2314)

````text
You are updating a library lending policy that is written as formal rules.

FACTS
Each situation (one borrower taking out one item) is described by these facts, with their allowed values:
fact is_rare_edition: bool
fact is_new_release: bool
fact is_reference_work: bool
fact is_local_history: bool
fact loan_weeks: int 0..52
fact reserved_by_other: bool
fact kept_in_reading_room: bool
fact deposit_paid: bool
fact owes_fines: bool
fact reader_type: one of junior, adult, researcher
fact pickup_method: one of mail, locker, counter
fact renewals_used: int 0..24
fact titles_out: int 0..80

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example deposit_paid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example pickup_method != mail)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example loan_weeks > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (LE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_rare_edition and loan_weeks > 11 then deposit_paid
rule R2: if is_new_release and reader_type == junior then loan_weeks <= 9
rule R3: if is_local_history and not kept_in_reading_room then renewals_used <= 7
Amendment: A new release can go out to a junior reader for 5 weeks at most, not 9.
Answer:
<rules>
rule R1: if is_rare_edition and loan_weeks > 11 then deposit_paid
rule R2: if is_new_release and reader_type == junior then loan_weeks <= 5
rule R3: if is_local_history and not kept_in_reading_room then renewals_used <= 7
</rules>

YOUR TASK
Current rules:
rule R1: if (is_new_release or is_reference_work) and reader_type == junior and owes_fines and loan_weeks > 2 then kept_in_reading_room
rule R2: if (is_new_release or is_local_history) and not kept_in_reading_room then not reserved_by_other
rule R3: if is_reference_work then renewals_used <= 6
Amendment: The reading-room rule for new releases or reference works lent to junior readers with unpaid fines is set aside where the borrower has paid a deposit.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## LLS048 A (prompt fingerprint c0bf62dacd79)

````text
You are updating a library lending policy that is written as formal rules.

FACTS
Each situation (one borrower taking out one item) is described by these facts, with their allowed values:
fact is_rare_edition: bool
fact is_new_release: bool
fact is_reference_work: bool
fact is_local_history: bool
fact loan_weeks: int 0..52
fact reserved_by_other: bool
fact kept_in_reading_room: bool
fact deposit_paid: bool
fact owes_fines: bool
fact reader_type: one of junior, adult, researcher
fact pickup_method: one of mail, locker, counter
fact renewals_used: int 0..24
fact titles_out: int 0..80

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example deposit_paid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example pickup_method != mail)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example loan_weeks > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (LE3, a practice example that is separate from your task)
Current rules:
rule R1: if is_rare_edition and titles_out > 17 then not owes_fines
rule R2: if owes_fines and not deposit_paid then not is_local_history
rule R3: loan_weeks <= 45
Amendment: Reference works that someone else has reserved have to be handed over at the counter.
Answer:
<rules>
rule R1: if is_rare_edition and titles_out > 17 then not owes_fines
rule R2: if owes_fines and not deposit_paid then not is_local_history
rule R3: loan_weeks <= 45
rule R4: if is_reference_work and reserved_by_other then pickup_method == counter
</rules>

YOUR TASK
Current rules:
rule R1: if is_rare_edition then reader_type == researcher
rule R2: if not kept_in_reading_room and (is_reference_work or is_local_history) and loan_weeks > 4 then not reserved_by_other
rule R3: if pickup_method == mail and is_local_history then reader_type == researcher
rule R4: if is_rare_edition and reader_type != researcher then kept_in_reading_room
rule R5: if reader_type == junior and is_rare_edition then loan_weeks <= 3
Amendment: Loans of 4 weeks or less get no more special treatment under the reserved-item ban for reference works or local-history titles taken out of the reading room.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## LLS056 A (prompt fingerprint 587a3708cd75)

````text
You are updating a library lending policy that is written as formal rules.

FACTS
Each situation (one borrower taking out one item) is described by these facts, with their allowed values:
fact is_rare_edition: bool
fact is_new_release: bool
fact is_reference_work: bool
fact is_local_history: bool
fact loan_weeks: int 0..52
fact reserved_by_other: bool
fact kept_in_reading_room: bool
fact deposit_paid: bool
fact owes_fines: bool
fact reader_type: one of junior, adult, researcher
fact pickup_method: one of mail, locker, counter
fact renewals_used: int 0..24
fact titles_out: int 0..80

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example deposit_paid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example pickup_method != mail)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example loan_weeks > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (LE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_new_release and reserved_by_other then kept_in_reading_room
rule R2: if is_local_history then deposit_paid
rule R3: if loan_weeks > 30 then reader_type == researcher
Amendment: Borrowers who have no more than 9 titles out can take a local-history title without a deposit.
Answer:
<rules>
rule R1: if is_new_release and reserved_by_other then kept_in_reading_room
rule R2: if is_local_history and titles_out > 9 then deposit_paid
rule R3: if loan_weeks > 30 then reader_type == researcher
</rules>

YOUR TASK
Current rules:
rule R1: if owes_fines and is_local_history then kept_in_reading_room
rule R2: if is_local_history and owes_fines and pickup_method == mail and not deposit_paid then renewals_used <= 8
rule R3: if (is_reference_work or is_local_history) and reader_type == junior and pickup_method == mail then titles_out <= 15
Amendment: The library puts new releases under each rule it has for local-history titles.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## LLS058 A (prompt fingerprint 98d12268485d)

````text
You are updating a library lending policy that is written as formal rules.

FACTS
Each situation (one borrower taking out one item) is described by these facts, with their allowed values:
fact is_rare_edition: bool
fact is_new_release: bool
fact is_reference_work: bool
fact is_local_history: bool
fact loan_weeks: int 0..52
fact reserved_by_other: bool
fact kept_in_reading_room: bool
fact deposit_paid: bool
fact owes_fines: bool
fact reader_type: one of junior, adult, researcher
fact pickup_method: one of mail, locker, counter
fact renewals_used: int 0..24
fact titles_out: int 0..80

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example deposit_paid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example pickup_method != mail)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example loan_weeks > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (LE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_rare_edition and loan_weeks > 11 then deposit_paid
rule R2: if is_new_release and reader_type == junior then loan_weeks <= 9
rule R3: if is_local_history and not kept_in_reading_room then renewals_used <= 7
Amendment: A new release can go out to a junior reader for 5 weeks at most, not 9.
Answer:
<rules>
rule R1: if is_rare_edition and loan_weeks > 11 then deposit_paid
rule R2: if is_new_release and reader_type == junior then loan_weeks <= 5
rule R3: if is_local_history and not kept_in_reading_room then renewals_used <= 7
</rules>

YOUR TASK
Current rules:
rule R1: if owes_fines and (is_new_release or is_reference_work) and pickup_method != counter then renewals_used <= 2
rule R2: if reserved_by_other and (is_reference_work or is_local_history) and not deposit_paid then titles_out <= 8
rule R3: if is_reference_work and owes_fines then loan_weeks <= 16
rule R4: if is_reference_work then not owes_fines
rule R5: if is_local_history and pickup_method == mail and reserved_by_other and not kept_in_reading_room then loan_weeks <= 8
Amendment: Where the item is only used in the reading room, the library does not insist on the unpaid-fines ban for reference works from today, but still insists on the loan-length cap for reference works.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````
