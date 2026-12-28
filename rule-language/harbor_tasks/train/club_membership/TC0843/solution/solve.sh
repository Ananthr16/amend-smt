#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if uses_pool and is_squad_player then dues_settled
rule R2: if is_trial_member then membership_tier == gold
rule R3: if booking_channel == phone and is_volunteer then not peak_session
rule R4: if (is_student or is_squad_player) and peak_session and uses_pool and not dues_settled then waiver_signed
</rules>
AMEND_SMT_EOF
