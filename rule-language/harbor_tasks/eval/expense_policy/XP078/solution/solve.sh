#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if is_client and weekend_purchase then manager_signoff
rule R2: if (is_client or is_equipment) and not preferred_vendor and not (cost_dollars <= 250 and manager_signoff) then payment_method == company_card
rule R3: if (is_travel or is_client) and weekend_purchase and not preferred_vendor then not split_claim
rule R4: if split_claim and weekend_purchase and is_travel then has_receipt
rule R5: if split_claim and (is_meal or is_equipment) then has_receipt
rule R6: if is_equipment then cost_dollars <= 3000
</rules>
AMEND_SMT_EOF
