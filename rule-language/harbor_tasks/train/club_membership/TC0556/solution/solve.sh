#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if (is_student or is_volunteer) and membership_tier == bronze and not (dues_settled and member_age <= 14) then waiver_signed
rule R2: if peak_session and not dues_settled then booking_channel == app
rule R3: if (is_squad_player or is_volunteer) and peak_session then dues_settled
rule R4: if peak_session and (is_student or is_trial_member or is_squad_player or is_volunteer) then class_signups <= 4
</rules>
AMEND_SMT_EOF
