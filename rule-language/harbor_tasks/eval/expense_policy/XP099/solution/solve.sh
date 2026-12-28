#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if not preferred_vendor and split_claim and (is_travel or is_meal or is_equipment) then days_since_purchase <= 60
rule R2: if is_meal and weekend_purchase and not preferred_vendor then cost_dollars <= 75
rule R3: if is_travel and split_claim and payment_method != company_card then manager_signoff
rule R4: if not preferred_vendor and (is_travel or is_equipment) and payment_method != company_card then has_receipt
rule R5: if split_claim and (is_meal or is_client) then not weekend_purchase
rule R6: if is_client and cost_dollars > 20 then payment_method == company_card
rule R7: if is_travel or is_equipment then manager_signoff
</rules>
AMEND_SMT_EOF
