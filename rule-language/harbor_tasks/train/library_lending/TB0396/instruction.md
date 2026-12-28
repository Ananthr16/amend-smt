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
rule R1: if (is_reference_work or is_local_history) and reserved_by_other and not deposit_paid then loan_weeks <= 2
rule R2: if is_new_release and reserved_by_other and not kept_in_reading_room then reader_type == researcher
rule R3: if pickup_method == mail and (is_rare_edition or is_reference_work) then deposit_paid
rule R4: if (is_reference_work or is_local_history) and reader_type != researcher then not owes_fines
rule R5: if (is_rare_edition or is_new_release or is_reference_work or is_local_history) and reader_type == junior then pickup_method == counter
rule R6: if is_new_release then kept_in_reading_room
Amendment: After a review of the lending terms, if the loan lasts no more than 3 weeks, borrowers with unpaid fines can now take out reference works or local-history titles.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.


HOW TO ANSWER IN THIS ENVIRONMENT
Write your complete reply, exactly as described above (the full updated rule list between <rules> and </rules>, nothing else), to the file /workspace/answer.txt. Only that file is graded.
