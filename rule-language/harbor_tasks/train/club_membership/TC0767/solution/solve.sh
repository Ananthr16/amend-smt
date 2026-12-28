#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if uses_pool and is_volunteer and member_age > 12 then booking_channel == app
rule R2: if (is_student or is_squad_player) and membership_tier == bronze and not waiver_signed then class_signups <= 8
rule R3: if not dues_settled and is_trial_member then class_signups <= 2
rule R4: if peak_session and booking_channel == phone and (is_volunteer or (is_squad_player and not dues_settled)) then guests_brought <= 6
</rules>
AMEND_SMT_EOF
