#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if carrying_camera then host_confirmed
rule R2: if is_contractor or is_courier then not carrying_camera
rule R3: if carrying_camera and is_courier then not side_entrance
rule R4: if (is_journalist or is_courier) and not host_confirmed then visit_minutes <= 150
rule R5: if is_courier and lockdown_active and side_entrance and carrying_camera then badge_type == photo_badge
rule R6: if lockdown_active and is_journalist and carrying_camera then badge_type == photo_badge
</rules>
AMEND_SMT_EOF
