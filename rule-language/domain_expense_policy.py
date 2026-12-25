"""HELD-OUT domain: which expenses a company pays back. For evaluation only, never for training.

One situation is one person claiming one expense. The subject categories are expense categories, and
an expense can be in several. generator_heldout.py makes the tasks.
"""
import os

from heldout_wording import HeldoutDomain, Topic

HERE = os.path.dirname(os.path.abspath(__file__))
T, F = True, False
RECEIPT, SIGNED, WEEKEND, SPLIT, VENDOR = "has_receipt", "manager_signoff", "weekend_purchase", "split_claim", "preferred_vendor"
COST, FILED, NIGHTS, PAID = "cost_dollars", "days_since_purchase", "nights_away", "payment_method"
KINDS = ("is_travel", "is_meal", "is_client", "is_equipment")

CHEAP = (COST, "<=", None)
WITH_RECEIPT, SIGNED_OFF, CARD = (RECEIPT, "==", T), (SIGNED, "==", T), (PAID, "==", "company_card")
WEEKDAY, WHOLE, LISTED = (WEEKEND, "==", F), (SPLIT, "==", F), (VENDOR, "==", T)
ON_WEEKEND, IS_SPLIT, UNLISTED = (WEEKEND, "==", T), (SPLIT, "==", T), (VENDOR, "==", F)


def _tail(ctx, _):
    """"(travel expenses) incurred on a weekend and split across claims"."""
    parts = [words for a, words in ((ON_WEEKEND, "incurred on a weekend"), (IS_SPLIT, "split across claims"),
                                    (UNLISTED, "from a non-preferred vendor")) if a in ctx]
    return (" " + ", ".join(parts[:-1]) + (" and " if parts[1:] else "") + parts[-1]) if parts else ""


def _several(names, tail):
    """names: plural names, all ending in "expenses"."""
    return " or ".join([n.replace(" expenses", "") for n in names[:-1]] + list(names[-1:])) + tail if names else "expenses" + tail


DOMAIN = HeldoutDomain(
    name="expense_policy",
    split="heldout",
    facts_file=os.path.join(HERE, "facts_expense_policy.txt"),
    facts_json=os.path.join(HERE, "facts_expense_policy.json"),
    examples_file=os.path.join(HERE, "examples_expense_policy.txt"),
    prompt_wording=(("a laboratory safety policy", "an expense policy"),
                    ("one person doing one piece of lab work", "one person claiming one expense"),
                    ("in_fume_hood", "has_receipt"), ("eye_protection != none", "payment_method != cash"),
                    ("quantity_ml > 10", "cost_dollars > 10")),
    prefix="XP",
    thing="the expense",
    several=_several,
    not_also="{all} that are not also {other}",
    either_way="{all}, including any that are also {other}",
    amount={"dollars": "${n}", "days": "{n} days", "nights": "{n} nights"},
    hazards={
        "is_travel": ("for travel", "travel expenses"),
        "is_meal": ("for a meal", "meal expenses"),
        "is_client": ("for a client", "client expenses"),
        "is_equipment": ("for equipment", "equipment expenses"),
    },
    all_hazards=("in a tracked category (travel, meal, client, or equipment)",
                 "tracked expenses (travel, meal, client, or equipment)"),
    clauses={
        CHEAP: ["the expense costs ${n} or less", "the cost is no higher than ${n}"],
        (COST, ">", None): ["the expense costs more than ${n}", "the cost is above ${n}"],
        WITH_RECEIPT: ["an itemized receipt is attached", "the claim includes an itemized receipt"],
        (RECEIPT, "==", F): ["no itemized receipt is attached", "the claim has no itemized receipt"],
        SIGNED_OFF: ["a manager has signed off on the expense", "the expense has a manager's sign-off"],
        (SIGNED, "==", F): ["no manager has signed off on the expense", "the expense lacks a manager's sign-off"],
        ON_WEEKEND: ["the purchase is made on a weekend", "the purchase falls on a weekend"],
        WEEKDAY: ["the purchase is made on a weekday", "the purchase falls on a weekday"],
        IS_SPLIT: ["the cost is split across claims", "the cost is spread over several claims"],
        WHOLE: ["the cost is not split across claims", "the whole cost is on one claim"],
        LISTED: ["the vendor is on the preferred list", "the purchase is from a preferred vendor"],
        UNLISTED: ["the vendor is not on the preferred list", "the purchase is from a non-preferred vendor"],
        CARD: ["the company card is used", "the expense is paid with the company card"],
        (PAID, "!=", "company_card"): ["the company card is not used", "the expense is not paid with the company card"],
    },
    nouns={
        CHEAP: "expenses of ${n} or less",
        WITH_RECEIPT: "claims with an itemized receipt",
        SIGNED_OFF: "expenses a manager has signed off on",
        WEEKDAY: "purchases made on a weekday",
        WHOLE: "expenses that are not split across claims",
        LISTED: "purchases from a preferred vendor",
        CARD: "expenses paid with the company card",
    },
    ctx_tail=_tail,
    ladders={COST: (20, 35, 60, 80, 125, 250)},
    topics={
        "receipt": Topic(WITH_RECEIPT, "receipt rule", "for", "an itemized receipt must be attached", KINDS, True,
                         (ON_WEEKEND, IS_SPLIT, UNLISTED), (CHEAP, SIGNED_OFF, CARD, WEEKDAY, LISTED),
                         may="an itemized receipt is now optional for {chems}", broken=(RECEIPT, "==", F)),
        "card": Topic(CARD, "company-card rule", "for", "the company card must be used", KINDS, True,
                      (ON_WEEKEND, IS_SPLIT, UNLISTED), (CHEAP, SIGNED_OFF, WITH_RECEIPT, LISTED),
                      may="the company card is now optional for {chems}", broken=(PAID, "==", "personal_card")),
        "no_cash": Topic((PAID, "!=", "cash"), "general cash ban", "for", "cash must not be used", (), False, (),
                         (SIGNED_OFF, WITH_RECEIPT, LISTED)),
        "signoff": Topic(SIGNED_OFF, "sign-off rule", "for", "a manager must sign off on the expense", KINDS, False,
                         (ON_WEEKEND, IS_SPLIT, UNLISTED), (CHEAP, WITH_RECEIPT, LISTED, CARD, WHOLE),
                         may="a manager's sign-off is now optional for {chems}", broken=(SIGNED, "==", F)),
        "weekend": Topic(WEEKDAY, "weekend-purchase ban", "for", "the purchase must be made on a weekday", KINDS, True,
                         (IS_SPLIT, UNLISTED), (CHEAP, SIGNED_OFF, WITH_RECEIPT, CARD),
                         may="weekend purchases are now allowed for {chems}", broken=ON_WEEKEND),
        "split": Topic(WHOLE, "split-claim ban", "for", "the cost must not be split across claims", KINDS, True,
                       (ON_WEEKEND, UNLISTED), (CHEAP, SIGNED_OFF, WITH_RECEIPT, CARD),
                       may="split claims are now allowed for {chems}", broken=IS_SPLIT),
        "vendor": Topic(LISTED, "preferred-vendor rule", "for", "the vendor must be on the preferred list", KINDS, True,
                        (ON_WEEKEND, IS_SPLIT), (CHEAP, SIGNED_OFF, WITH_RECEIPT, WEEKDAY),
                        may="non-preferred vendors are now allowed for {chems}", broken=UNLISTED),
        "limit": Topic((COST, "<=", None), "spending limit", "for", "the expense must cost ${n} or less", KINDS, True,
                       (ON_WEEKEND, IS_SPLIT, UNLISTED), (SIGNED_OFF, WITH_RECEIPT, LISTED, CARD),
                       ladder=(75, 150, 300, 500, 750, 1200, 2000, 3000), unit="dollars",
                       changed=("{Ref} moves from ${a} to ${b}.", "Change {ref} from ${a} to ${b}.")),
        "deadline": Topic((FILED, "<=", None), "filing deadline", "for",
                          "the claim must be filed {n} days or less after the purchase", KINDS, False,
                          (ON_WEEKEND, IS_SPLIT, UNLISTED), (CHEAP, SIGNED_OFF, WITH_RECEIPT, CARD),
                          ladder=(7, 14, 21, 30, 45, 60, 90), unit="days",
                          changed=("{Ref} moves from {a} days after the purchase to {b} days after it.",
                                   "Change {ref} from {a} days after the purchase to {b} days after it.")),
        "trip": Topic((NIGHTS, "<=", None), "trip-length limit", "for", "the trip must last {n} nights or fewer",
                      ("is_travel",), True, (UNLISTED, IS_SPLIT, ON_WEEKEND), (SIGNED_OFF, WITH_RECEIPT, LISTED, CHEAP),
                      ladder=(2, 3, 5, 8, 10, 14), unit="nights",
                      changed=("{Ref} moves from {a} nights to {b} nights.", "Change {ref} from {a} nights to {b} nights.")),
    },
    linked=(("weekend", "signoff", ON_WEEKEND), ("weekend", "receipt", ON_WEEKEND), ("split", "signoff", IS_SPLIT),
            ("split", "limit", IS_SPLIT), ("vendor", "limit", UNLISTED), ("receipt", "limit", (RECEIPT, "==", F))),
    swap={"card": ("payment rule", (CARD, (PAID, "==", "personal_card"))), "limit": ("spending limit", None),
          "deadline": ("filing deadline", None)},
    patterns={
        "add_rule": ("Effective immediately, {must} whenever {sit}{unless}.", "Whenever {sit}, a further condition applies: {must}{unless}.",
                     "One more rule takes effect: {must} whenever {sit}{unless}."),
        "delete_rule": ("{Ref} is scrapped.", "The policy drops {ref}.", "The company gives up {ref}."),
        "add_exception": ("{Ref} is lifted whenever {sit}.", "Employees may now ignore {ref} whenever {sit}."),
        "may": ("{May} whenever {sit}.", "Whenever {sit}, {may}."),
        "remove_exception": ("{Ref} stops exempting {noun}.", "The company ends the exemption for {noun} in {ref}."),
        "change_exception_number": ("{Ref} will exempt {noun2} rather than {noun}.",
                                    "In {ref}, rewrite the exemption for {noun} so that it is for {noun2}."),
        "exception_to_exception": ("The exemption for {noun} in {ref} is void whenever {sit}.",
                                   "Whenever {sit}, {noun} lose their exemption from {ref}."),
        "replace_exception": ("{Ref} drops its exemption for {noun} and gains one for {noun2}.",
                              "Swap the exemption in {ref}: take out {noun} and put in {noun2}."),
        "linked_rule_exception": ("{Ref} is lifted whenever {sit}, yet {ref2} remains in place.",
                                  "Whenever {sit}, employees may now ignore {ref}, but not {ref2}."),
        "linked_may": ("{May} whenever {sit}, yet {ref2} remains in place.",),
        "overlap_relaxation": ("{Ref} is lifted for {freed_only} whenever {sit}.",
                               "Whenever {sit}, {ref} now covers only {kept_all}."),
        "cross_cutting_extension": ("{Y} must now meet every requirement that {x} must meet.",
                                    "Widen each rule on {x} so that it covers all {y} as well."),
        "loosen_and_tighten": ("{Max} rises from {A} to {B}, yet falls to {C} whenever {sit}.",
                               "Raise {max} from {A} to {B}, and set it at {C} whenever {sit}."),
        "tighten_except": ("{Max} falls from {A} to {B}, yet remains {A} whenever {sit}.",
                           "Cut {max} from {A} to {B}, and leave it at {A} whenever {sit}."),
        "shared_exemption": ("{Ref} and {ref2} are both lifted whenever {sit}.",
                             "Employees may now ignore both {ref} and {ref2} whenever {sit}."),
        "priority_swap": ("If an expense is both {x_is} and {y_is}, it must now follow {ref_y} and not {ref_x}.",
                          "{Ref_y} takes over from {ref_x} for any expense that is both {x_is} and {y_is}."),
        "hazard_overrides_exemption": ("{Ref} keeps its exemption for {noun}, but not for {strict_all}.",
                                       "{Strict_all}, lose the exemption for {noun} in {ref}. Other {lax} keep it."),
    },
    easy_patterns={
        "remove_exception": ("{Ref} now also covers cases where {case}.",),
        "hazard_overrides_exemption": ("{Ref} now covers {strict} even where {case}.",),
        "exception_to_exception": ("{Ref} now also covers cases where {both}.",),
    },
    unchanged_patterns=("{Must} whenever {sit}.", "Whenever {sit}, {must}."),
    plain={
        "subject": {"receipt": "{C} need an itemized receipt", "limit": "{C} are capped at ${n}",
                    "trip": "{C} may cover trips of at most {n} nights"},
        "required": {"signoff": "A manager's sign-off is mandatory for {c}", "card": "Payment with the company card is mandatory for {c}"},
        "person": {"split": "Employees must put the whole cost of {who} on one claim",
                   "deadline": "Employees must file {who} at most {n} days after the purchase"},
        "leading": {"vendor": "{c} must come from a preferred vendor", "limit": "{c} are capped at ${n}"},
    },
    plain_slots=(("subject", "receipt", 3, 0), ("subject", "limit", 4, 0), ("subject", "trip", 5, 1),
                 ("required", "signoff", 6, 0), ("required", "card", 3, 1),
                 ("person", "split", 4, 1), ("person", "deadline", 5, 0),
                 ("leading", "vendor", 6, 0), ("leading", "limit", 3, 1),
                 ("must_first", "receipt", 4, 0), ("must_first", "weekend", 5, 0), ("must_first", "signoff", 6, 0),
                 ("case_first", "card", 3, 0), ("case_first", "split", 4, 0), ("case_first", "vendor", 5, 0)),
    weaker=("weaker_payment", "card", "no_cash"),
    one_of="one_category",
)
