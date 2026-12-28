#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if booking_channel == phone and not dues_settled and (is_student or is_squad_player) and membership_tier != gold then not uses_pool
rule R2: if is_trial_member and uses_pool and peak_session and not dues_settled then booking_channel == app
rule R3: if booking_channel == phone and (is_student or is_trial_member) and guests_brought > 3 then not peak_session
rule R4: if is_volunteer and booking_channel == phone and uses_pool and not dues_settled then not peak_session
</rules>
AMEND_SMT_EOF
