#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if is_reference_work and pickup_method != counter then reader_type == researcher
rule R2: if (is_rare_edition or is_reference_work) and reserved_by_other and owes_fines then kept_in_reading_room
rule R3: if owes_fines and (is_new_release or is_local_history) and not deposit_paid then titles_out <= 8
rule R4: if is_new_release and not deposit_paid then not owes_fines
rule R5: if reader_type == junior and is_reference_work then titles_out <= 5
rule R6: if is_rare_edition and reserved_by_other and titles_out > 3 then reader_type == researcher
rule R7: if owes_fines and reader_type == junior and (is_rare_edition or is_new_release or is_reference_work or is_local_history) then pickup_method == counter
rule R8: if is_local_history then loan_weeks <= 6
</rules>
AMEND_SMT_EOF
