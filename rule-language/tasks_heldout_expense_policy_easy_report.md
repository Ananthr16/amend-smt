# Held-out easy tasks: expense_policy

**Held out: for evaluation only.** Don't train on this file, and don't use it to filter or tune anything. Its tasks were chosen by the gates alone, which use a solver; no model has seen them.

30 tasks, seed 20270202. 46 candidates were built to get them. Gate runs graded 1769 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| interaction | overlap_relaxation | 3 | 4 | 75% |
| precedence | hazard_overrides_exemption | 3 | 3 | 100% |
| change_exception | remove_exception | 3 | 4 | 75% |
| interaction | two_coordinated_changes | 3 | 3 | 100% |
| interaction | cross_cutting_extension | 3 | 5 | 60% |
| precedence | priority_swap | 3 | 8 | 38% |
| interaction | shared_exemption | 3 | 3 | 100% |
| change_exception | exception_to_exception | 3 | 7 | 43% |
| change_exception | replace_exception | 2 | 2 | 100% |
| delete_rule | delete_rule | 2 | 3 | 67% |
| interaction | linked_rule_exception | 2 | 4 | 50% |

Rules per task: 3 rules: 17, 4 rules: 13.
Worked example in the prompt: XE1: 11, XE2: 9, XE3: 10.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 0 | 0 |  |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 0 | 0 |  |
| wrong_everywhere | 0 | 0 |  |
| wrong_partial | 12 | 12 | the change made only when preferred_vendor: pass |
| wrong_off_by_one | 0 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 4 | 4 | same edit as a task in the main file |

By kind ("any" counts):

| Kind | wrong_partial | duplicate |
|---|---|---|
| overlap_relaxation | 1 | 0 |
| hazard_overrides_exemption | 0 | 0 |
| remove_exception | 1 | 0 |
| two_coordinated_changes | 0 | 0 |
| cross_cutting_extension | 2 | 0 |
| priority_swap | 4 | 1 |
| shared_exemption | 0 | 0 |
| exception_to_exception | 3 | 1 |
| replace_exception | 0 | 0 |
| delete_rule | 0 | 1 |
| linked_rule_exception | 1 | 1 |

## 5 random tasks

### XPE005 (linked_rule_exception, 3 rules)

**Amendment:** The preferred-vendor rule for meal expenses is lifted whenever the purchase falls on a weekday, yet the spending limit for meal expenses remains in place.

**Scope:** `is_meal and not weekend_purchase`

```diff
  rule R1: if is_meal and not preferred_vendor then cost_dollars <= 500
  rule R2: payment_method != cash
- rule R3: if is_meal then preferred_vendor
+ rule R3: if is_meal and weekend_purchase then preferred_vendor
```

### XPE006 (priority_swap, 4 rules)

**Amendment:** If an expense is both for travel and for a meal, it must now follow the filing deadline for meal expenses and not the filing deadline for travel expenses.

**Scope:** `is_travel and is_meal`

```diff
- rule R1: if is_meal and not is_travel then days_since_purchase <= 90
  rule R2: if is_meal and not preferred_vendor then payment_method == company_card
- rule R3: if is_travel then days_since_purchase <= 60
  rule R4: payment_method != cash
+ rule R1: if is_meal then days_since_purchase <= 90
+ rule R3: if is_travel and not is_meal then days_since_purchase <= 60
```

### XPE012 (remove_exception, 4 rules)

**Amendment:** The preferred-vendor rule for meal expenses now also covers cases where the expense has a manager's sign-off.

**Scope:** `is_meal and manager_signoff`

```diff
  rule R1: if is_meal and not preferred_vendor then cost_dollars <= 300
  rule R2: if is_equipment and split_claim then not weekend_purchase
  rule R3: if is_equipment then has_receipt
- rule R4: if is_meal and not manager_signoff then preferred_vendor
+ rule R4: if is_meal then preferred_vendor
```

### XPE023 (remove_exception, 4 rules)

**Amendment:** The company-card rule for equipment expenses now also covers cases where the claim includes an itemized receipt.

**Scope:** `is_equipment and has_receipt`

```diff
  rule R1: payment_method != cash
- rule R2: if is_equipment and not has_receipt then payment_method == company_card
  rule R3: if is_travel and not has_receipt then manager_signoff
  rule R4: if is_client and split_claim then not weekend_purchase
+ rule R2: if is_equipment then payment_method == company_card
```

### XPE028 (exception_to_exception, 4 rules)

**Amendment:** The filing deadline now also covers cases where a manager has signed off on the expense and the expense is for a meal.

**Scope:** `manager_signoff and is_meal`

```diff
  rule R1: if is_equipment and not manager_signoff then payment_method == company_card
  rule R2: if is_meal then payment_method == company_card
  rule R3: payment_method != cash
- rule R4: if not manager_signoff then days_since_purchase <= 21
+ rule R4: if not manager_signoff or is_meal then days_since_purchase <= 21
```

