#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if owes_fines and (is_rare_edition or is_new_release) and titles_out > 4 then pickup_method == counter
rule R2: if is_reference_work and owes_fines and pickup_method == mail and titles_out > 4 then renewals_used <= 5
rule R3: if is_local_history and reader_type == junior and owes_fines and loan_weeks > 2 then not reserved_by_other
rule R4: if is_reference_work then kept_in_reading_room
</rules>
AMEND_SMT_EOF
