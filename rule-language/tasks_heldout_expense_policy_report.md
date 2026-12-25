# Held-out tasks: expense_policy

**Held out: for evaluation only.** Don't train on this file, and don't use it to filter or tune anything. Its tasks were chosen by the gates alone, which use a solver; no model has seen them.

150 tasks, seed 20270201. 260 candidates were built to get them. Gate runs graded 9567 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| change_number | change_number | 10 | 29 | 34% |
| add_rule | add_rule | 10 | 13 | 77% |
| delete_rule | delete_rule | 10 | 21 | 48% |
| add_exception | add_exception | 10 | 16 | 62% |
| change_exception | change_exception_number | 10 | 19 | 53% |
| change_exception | remove_exception | 10 | 15 | 67% |
| change_exception | exception_to_exception | 10 | 21 | 48% |
| change_exception | replace_exception | 10 | 20 | 50% |
| interaction | linked_rule_exception | 10 | 20 | 50% |
| interaction | overlap_relaxation | 10 | 14 | 71% |
| interaction | cross_cutting_extension | 10 | 12 | 83% |
| interaction | two_coordinated_changes | 10 | 12 | 83% |
| interaction | shared_exemption | 10 | 13 | 77% |
| precedence | priority_swap | 10 | 20 | 50% |
| precedence | hazard_overrides_exemption | 10 | 15 | 67% |

Rules per task: 3 rules: 24, 4 rules: 30, 5 rules: 33, 6 rules: 25, 7 rules: 15, 8 rules: 23.
Worked example in the prompt: XE1: 50, XE2: 50, XE3: 50.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 17 | 17 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 17 | 0 |  |
| wrong_everywhere | 20 | 8 | the rule dropped altogether: pass |
| wrong_partial | 100 | 80 | the change made only when manager_signoff: pass |
| wrong_off_by_one | 10 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 8 | 5 | same edit as another generated task |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one | duplicate |
|---|---|---|---|---|---|---|
| change_number | 0 | 0 | 0 | 15 | 0 | 6 |
| add_rule | 0 | 0 | 0 | 3 | 0 | 0 |
| delete_rule | 1 | 1 | 3 | 9 | 0 | 1 |
| add_exception | 1 | 1 | 2 | 5 | 0 | 0 |
| change_exception_number | 2 | 2 | 2 | 9 | 2 | 0 |
| remove_exception | 0 | 0 | 0 | 5 | 0 | 0 |
| exception_to_exception | 7 | 7 | 3 | 11 | 1 | 0 |
| replace_exception | 2 | 2 | 2 | 10 | 0 | 0 |
| linked_rule_exception | 1 | 1 | 4 | 8 | 0 | 1 |
| overlap_relaxation | 2 | 2 | 2 | 4 | 1 | 0 |
| cross_cutting_extension | 0 | 0 | 0 | 2 | 1 | 0 |
| two_coordinated_changes | 1 | 1 | 1 | 2 | 1 | 0 |
| shared_exemption | 0 | 0 | 0 | 3 | 3 | 0 |
| priority_swap | 0 | 0 | 0 | 10 | 0 | 0 |
| hazard_overrides_exemption | 0 | 0 | 1 | 4 | 1 | 0 |

## 5 random tasks

### XP049 (change_number, 4 rules)

**Amendment:** Change the spending limit for travel expenses from $300 to $3000.

**Scope:** `is_travel and cost_dollars > 300 and cost_dollars <= 3000`

```diff
  rule R1: if (is_travel or is_equipment) and weekend_purchase then has_receipt
  rule R2: if is_client and weekend_purchase then cost_dollars <= 1200
  rule R3: if weekend_purchase and is_meal and not manager_signoff then days_since_purchase <= 90
- rule R4: if is_travel then cost_dollars <= 300
+ rule R4: if is_travel then cost_dollars <= 3000
```

### XP094 (hazard_overrides_exemption, 5 rules)

**Amendment:** The receipt rule for travel or client expenses keeps its exemption for purchases made on a weekday, but not for travel expenses, including any that are also for a client.

**Scope:** `is_travel and not weekend_purchase`

```diff
- rule R1: if (is_travel or is_client) and weekend_purchase then has_receipt
  rule R2: if is_travel then nights_away <= 14
  rule R3: if is_equipment and not preferred_vendor then days_since_purchase <= 45
  rule R4: if not preferred_vendor and (is_client or is_equipment) and not manager_signoff then not split_claim
  rule R5: if is_equipment and split_claim and not has_receipt then cost_dollars <= 150
+ rule R1: if is_travel or (is_client and weekend_purchase) then has_receipt
```

### XP097 (two_coordinated_changes, 7 rules)

**Amendment:** Raise the trip-length limit for travel expenses incurred on a weekend from 10 nights to 14 nights, and set it at 5 nights whenever the expense is for a meal.

**Scope:** `weekend_purchase and is_travel and ((nights_away > 10 and nights_away <= 14) or (is_meal and nights_away > 5))`

```diff
  rule R1: if is_equipment then not split_claim
  rule R2: if split_claim and is_meal and cost_dollars > 80 then preferred_vendor
  rule R3: if weekend_purchase and split_claim and (is_client or is_equipment) then preferred_vendor
  rule R4: if (is_client or is_equipment) and not has_receipt then cost_dollars <= 3000
  rule R5: if is_meal and not preferred_vendor then cost_dollars <= 500
- rule R6: if weekend_purchase and is_travel then nights_away <= 10
  rule R7: if weekend_purchase and split_claim and (is_travel or is_client) and payment_method != company_card then has_receipt
+ rule R6: if weekend_purchase and is_travel then nights_away <= 14
+ rule R8: if weekend_purchase and is_meal and is_travel then nights_away <= 5
```

### XP104 (two_coordinated_changes, 4 rules)

**Amendment:** The trip-length limit for travel expenses incurred on a weekend rises from 10 nights to 14 nights, yet falls to 2 nights whenever the vendor is not on the preferred list and the expense is for equipment.

**Scope:** `is_travel and weekend_purchase and ((nights_away > 10 and nights_away <= 14) or (not preferred_vendor and is_equipment and nights_away > 2))`

```diff
  rule R1: if weekend_purchase and split_claim and is_client then payment_method == company_card
- rule R2: if is_travel and weekend_purchase then nights_away <= 10
  rule R3: if is_meal and split_claim then days_since_purchase <= 45
  rule R4: if is_meal and not manager_signoff then payment_method == company_card
+ rule R2: if is_travel and weekend_purchase then nights_away <= 14
+ rule R5: if is_travel and weekend_purchase and not preferred_vendor and is_equipment then nights_away <= 2
```

### XP128 (overlap_relaxation, 5 rules)

**Amendment:** The preferred-vendor rule for travel or client expenses is lifted for travel expenses that are not also for a client whenever the cost is no higher than $35.

**Scope:** `is_travel and not is_client and cost_dollars <= 35`

```diff
- rule R1: if is_travel or is_client then preferred_vendor
  rule R2: if is_meal and not preferred_vendor and not has_receipt then not weekend_purchase
  rule R3: if is_meal or is_equipment then has_receipt
  rule R4: if split_claim and is_travel and cost_dollars > 125 then payment_method == company_card
  rule R5: if is_client and split_claim then manager_signoff
+ rule R1: if is_client or (is_travel and cost_dollars > 35) then preferred_vendor
```

