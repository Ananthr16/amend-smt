#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if is_contractor then not side_entrance
rule R2: if is_journalist then not side_entrance
rule R3: if is_courier and side_entrance then has_escort
rule R4: if side_entrance and lockdown_active and is_contractor and carrying_camera then badge_type == photo_badge
rule R5: if is_courier and lockdown_active and visit_minutes > 30 then group_size <= 6
rule R6: if carrying_camera and is_contractor and not host_confirmed then group_size <= 10
</rules>
AMEND_SMT_EOF
