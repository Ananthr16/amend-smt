# Dev tasks: airline_baggage

**Dev split.** For deciding when to stop training. Never train on this file. The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, both ways round. The gates use a solver; no model has seen these tasks.

100 tasks, seed 20270601. 166 candidates were built to get them. Gate runs graded 6580 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| change_number | change_number | 6 | 6 | 100% |
| add_rule | add_rule | 6 | 6 | 100% |
| delete_rule | delete_rule | 6 | 9 | 67% |
| add_exception | add_exception | 6 | 9 | 67% |
| change_exception | change_exception_number | 6 | 8 | 75% |
| change_exception | remove_exception | 6 | 7 | 86% |
| change_exception | exception_to_exception | 6 | 10 | 60% |
| change_exception | replace_exception | 6 | 13 | 46% |
| interaction | linked_rule_exception | 6 | 21 | 29% |
| interaction | overlap_relaxation | 6 | 8 | 75% |
| interaction | cross_cutting_extension | 6 | 8 | 75% |
| interaction | two_coordinated_changes | 6 | 7 | 86% |
| interaction | shared_exemption | 6 | 9 | 67% |
| precedence | priority_swap | 6 | 20 | 30% |
| precedence | hazard_overrides_exemption | 6 | 8 | 75% |
| no_change | nochange: restated | 3 | 5 | 60% |
| no_change | nochange: narrower | 3 | 4 | 75% |
| no_change | nochange: one_bag_kind | 2 | 2 | 100% |
| no_change | nochange: weaker_fare | 2 | 6 | 33% |

Rules per task: 3 rules: 24, 4 rules: 17, 5 rules: 16, 6 rules: 17, 7 rules: 10, 8 rules: 16.
Worked example in the prompt: AE1: 33, AE2: 33, AE3: 34.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 7 | 7 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 7 | 0 |  |
| wrong_everywhere | 7 | 2 | the exception given for only one of its two conditions: pass |
| wrong_partial | 58 | 50 | the change made only when name_tag_attached: pass |
| wrong_off_by_one | 1 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| implied | 0 | 0 |  |
| statement | 0 | 0 |  |
| wrong_added_rule | 1 | 1 | a rule added for is_soft_sided too: pass |
| wrong_deleted_rule | 3 | 2 | # deleted: pass |
| wrong_number | 2 | 1 | nothing to test |
| wrong_condition | 6 | 3 | 'fee_prepaid' added to #: pass |
| wrong_replaced_rule | 0 | 0 |  |
| duplicate | 2 | 0 |  |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one | wrong_added_rule | wrong_deleted_rule | wrong_number | wrong_condition | duplicate |
|---|---|---|---|---|---|---|---|---|---|---|
| change_number | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| add_rule | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delete_rule | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| add_exception | 0 | 0 | 1 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| change_exception_number | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| remove_exception | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| exception_to_exception | 1 | 1 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| replace_exception | 1 | 1 | 1 | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| linked_rule_exception | 3 | 3 | 4 | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| overlap_relaxation | 1 | 1 | 1 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| cross_cutting_extension | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| two_coordinated_changes | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| shared_exemption | 0 | 0 | 0 | 3 | 1 | 0 | 0 | 0 | 0 | 0 |
| priority_swap | 1 | 1 | 0 | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| hazard_overrides_exemption | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| nochange: restated | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 2 | 0 |
| nochange: narrower | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| nochange: one_bag_kind | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| nochange: weaker_fare | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 3 | 2 |

## 5 random tasks

### AB002 (shared_exemption, 3 rules)

**Amendment:** In cases where the passenger is an elite flyer, the prepaid-fee requirement for oversized bags flown with a connection and the prepaid-fee requirement for fragile bags without a name tag are both switched off.

**Scope:** `((connecting_flight and is_oversized) or (is_fragile and not name_tag_attached)) and loyalty_status == elite`

```diff
- rule R1: if connecting_flight and is_oversized and weight_kg > 8 then fee_prepaid
  rule R2: if is_oversized and not fee_prepaid then fare_class == business
- rule R3: if is_fragile and not name_tag_attached and weight_kg > 10 then fee_prepaid
+ rule R1: if connecting_flight and is_oversized and weight_kg > 8 and loyalty_status != elite then fee_prepaid
+ rule R3: if is_fragile and not name_tag_attached and weight_kg > 10 and loyalty_status != elite then fee_prepaid
```

### AB018 (change_number, 8 rules)

**Amendment:** The airline replaces the 240 cm figure in the length allowance for motorized bags with 90 cm.

**Scope:** `is_motorized and length_cm > 90`

```diff
  rule R1: if is_oversized then fee_prepaid
  rule R2: if (is_oversized or is_soft_sided) and loyalty_status != elite then name_tag_attached
  rule R3: if fare_class == saver and not name_tag_attached and is_fragile then not overseas_route
  rule R4: if connecting_flight and fare_class == saver and is_motorized then not overseas_route
  rule R5: if connecting_flight and overseas_route then loyalty_status == elite
- rule R6: if is_motorized then length_cm <= 240
  rule R7: if is_soft_sided and overseas_route then length_cm <= 200
  rule R8: if fare_class == saver and not name_tag_attached and is_oversized then bags_handed_in <= 3
+ rule R6: if is_motorized then length_cm <= 90
```

### AB089 (nochange: narrower, 4 rules)

**Amendment:** The bag must weigh 23 kg or less in cases where the bag is oversized and flies on an overseas route.

**Scope:** `is_oversized and overseas_route`

```diff
  rule R1: if is_oversized then fare_class == business
  rule R2: if is_oversized then weight_kg <= 23
  rule R3: if is_oversized or is_motorized then length_cm <= 200
  rule R4: if overseas_route and is_motorized then not connecting_flight
```

### AB092 (linked_rule_exception, 4 rules)

**Amendment:** In cases where the ticket is a business fare, the overseas ban for soft-sided bags without a name tag is switched off and the weight allowance for special-handling bags (oversized, fragile, motorized, or soft-sided) flown overseas is left on.

**Scope:** `not name_tag_attached and is_soft_sided and fare_class == business`

```diff
  rule R1: if is_soft_sided and not name_tag_attached and connecting_flight then fare_class == business
  rule R2: if overseas_route and (is_oversized or is_fragile or is_motorized or is_soft_sided) then weight_kg <= 15
  rule R3: if is_oversized or is_fragile or is_motorized or is_soft_sided then bags_handed_in <= 2
- rule R4: if not name_tag_attached and is_soft_sided then not overseas_route
+ rule R4: if not name_tag_attached and is_soft_sided and fare_class != business then not overseas_route
```

### AB100 (change_number, 4 rules)

**Amendment:** The weight allowance for fragile bags switches from 20 kg to 25 kg.

**Scope:** `is_fragile and weight_kg > 20 and weight_kg <= 25`

```diff
  rule R1: if is_oversized or is_soft_sided then loyalty_status == elite
  rule R2: if fare_class == saver and (is_fragile or is_motorized) and length_cm > 100 then name_tag_attached
  rule R3: if is_soft_sided then name_tag_attached
- rule R4: if is_fragile then weight_kg <= 20
+ rule R4: if is_fragile then weight_kg <= 25
```

