#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if not preferred_vendor and split_claim and is_client then has_receipt
rule R2: if is_travel and cost_dollars > 250 then nights_away <= 2
rule R3: if (is_travel or is_meal) and not preferred_vendor and payment_method != company_card then has_receipt
rule R4: if (is_travel or is_meal) and weekend_purchase and cost_dollars > 125 then payment_method == company_card
rule R5: if is_meal or is_equipment then cost_dollars <= 3000
rule R6: if weekend_purchase and is_equipment then not split_claim
</rules>
AMEND_SMT_EOF
