#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if is_journalist and lockdown_active then not carrying_camera
rule R2: if is_contractor or is_journalist or is_courier or is_job_applicant then host_confirmed
rule R3: if is_job_applicant then has_escort
rule R4: if is_contractor and side_entrance then group_size <= 20
rule R5: if is_journalist then has_escort
rule R6: if is_contractor and carrying_camera then not lockdown_active
rule R7: if is_courier and not host_confirmed then group_size <= 12
rule R8: if is_job_applicant and side_entrance and lockdown_active then badge_type == photo_badge
</rules>
AMEND_SMT_EOF
