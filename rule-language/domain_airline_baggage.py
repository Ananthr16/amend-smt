"""DEV domain: what an airline accepts as baggage. For deciding when to stop training, never for training itself.

One situation is one passenger handing in one bag for one flight. The subject categories are kinds of
bag, and a bag can be of several kinds. generator_newdomains.py makes the tasks. The container class
is the one the held-out domains use (it holds a domain's own sentence patterns); none of their wording
is used here.
"""
import os

from heldout_wording import HeldoutDomain as PatternDomain, Topic

HERE = os.path.dirname(os.path.abspath(__file__))
T, F = True, False
FEE, TAG, OVERSEAS, CONNECTS = "fee_prepaid", "name_tag_attached", "overseas_route", "connecting_flight"
WEIGHT, LENGTH, PIECES, FARE, LOYALTY = "weight_kg", "length_cm", "bags_handed_in", "fare_class", "loyalty_status"
BAGS = ("is_oversized", "is_fragile", "is_motorized", "is_soft_sided")

LIGHT, COMPACT = (WEIGHT, "<=", None), (LENGTH, "<=", None)
PREPAID, TAGGED, BUSINESS, ELITE = (FEE, "==", T), (TAG, "==", T), (FARE, "==", "business"), (LOYALTY, "==", "elite")
DOMESTIC, NONSTOP = (OVERSEAS, "==", F), (CONNECTS, "==", F)
ABROAD, CONNECTING, SAVER, UNTAGGED = (OVERSEAS, "==", T), (CONNECTS, "==", T), (FARE, "==", "saver"), (TAG, "==", F)


def _tail(ctx, _):
    """"(oversized bags) without a name tag flown overseas on a saver fare with a connection"."""
    return ((" without a name tag" if UNTAGGED in ctx else "") + (" flown" if {ABROAD, SAVER, CONNECTING} & set(ctx) else "")
            + (" overseas" if ABROAD in ctx else "") + (" on a saver fare" if SAVER in ctx else "")
            + (" with a connection" if CONNECTING in ctx else ""))


def _several(names, tail):
    """names: plural names, all ending in "bags"."""
    return (" or ".join([n[:-5] for n in names[:-1]] + list(names[-1:])) if names else "bags") + tail


DOMAIN = PatternDomain(
    name="airline_baggage",
    split="dev",
    facts_file=os.path.join(HERE, "facts_airline_baggage.txt"),
    facts_json=os.path.join(HERE, "facts_airline_baggage.json"),
    examples_file=os.path.join(HERE, "examples_airline_baggage.txt"),
    prompt_wording=(("a laboratory safety policy", "an airline baggage policy"),
                    ("one person doing one piece of lab work", "one passenger handing in one bag for one flight"),
                    ("in_fume_hood", "fee_prepaid"), ("eye_protection != none", "fare_class != saver"),
                    ("quantity_ml > 10", "weight_kg > 10")),
    prefix="AB",
    thing="the bag",
    several=_several,
    not_also="{all} that aren't {other}",
    either_way="{all}, {other} or not",
    amount={"kg": "{n} kg", "cm": "{n} cm", "bags": "{n} bags"},
    hazards={
        "is_oversized": ("oversized", "oversized bags"),
        "is_fragile": ("fragile", "fragile bags"),
        "is_motorized": ("motorized", "motorized bags"),
        "is_soft_sided": ("soft-sided", "soft-sided bags"),
    },
    all_hazards=("a special-handling bag (oversized, fragile, motorized, or soft-sided)",
                 "special-handling bags (oversized, fragile, motorized, or soft-sided)"),
    clauses={
        LIGHT: ["the bag weighs {n} kg or less", "the bag weighs no more than {n} kg"],
        (WEIGHT, ">", None): ["the bag weighs more than {n} kg", "the bag is heavier than {n} kg"],
        COMPACT: ["the bag measures {n} cm or less", "the bag is at most {n} cm long"],
        (LENGTH, ">", None): ["the bag measures more than {n} cm", "the bag is longer than {n} cm"],
        PREPAID: ["the baggage fee is prepaid", "the passenger has prepaid the baggage fee"],
        (FEE, "==", F): ["the baggage fee is not prepaid", "the passenger has not prepaid the baggage fee"],
        TAGGED: ["the bag has a name tag", "a name tag is attached"],
        UNTAGGED: ["the bag has no name tag", "no name tag is attached"],
        BUSINESS: ["the passenger flies on a business fare", "the ticket is a business fare"],
        (FARE, "!=", "business"): ["the passenger does not fly on a business fare", "the ticket is not a business fare"],
        SAVER: ["the passenger flies on a saver fare", "the ticket is a saver fare"],
        ELITE: ["the passenger has elite status", "the passenger is an elite flyer"],
        (LOYALTY, "!=", "elite"): ["the passenger does not have elite status", "the passenger is not an elite flyer"],
        DOMESTIC: ["the route is domestic", "the bag flies on a domestic route"],
        ABROAD: ["the route goes overseas", "the bag flies on an overseas route"],
        NONSTOP: ["the flight is nonstop", "the bag flies nonstop"],
        CONNECTING: ["the flight has a connection", "the bag changes planes"],
    },
    nouns={
        LIGHT: "bags of {n} kg or less",
        COMPACT: "bags of {n} cm or less",
        PREPAID: "bags with a prepaid fee",
        TAGGED: "bags with a name tag",
        BUSINESS: "bags on a business fare",
        ELITE: "bags of elite flyers",
        DOMESTIC: "bags on domestic routes",
        NONSTOP: "bags on nonstop flights",
    },
    ctx_tail=_tail,
    ladders={WEIGHT: (5, 8, 10, 12, 15), LENGTH: (40, 55, 80, 100)},
    topics={
        "fee": Topic(PREPAID, "prepaid-fee requirement", "for", "the baggage fee must be prepaid", BAGS, True,
                     (ABROAD, CONNECTING, SAVER, UNTAGGED), (LIGHT, COMPACT, TAGGED, BUSINESS, ELITE, DOMESTIC),
                     may="passengers need not prepay the fee any more for {chems}", broken=(FEE, "==", F)),
        "tag": Topic(TAGGED, "name-tag requirement", "for", "a name tag must be attached", BAGS, True,
                     (ABROAD, CONNECTING, SAVER), (LIGHT, COMPACT, PREPAID, ELITE, NONSTOP),
                     may="passengers need not attach a name tag any more to {chems}", broken=UNTAGGED),
        "route": Topic(DOMESTIC, "overseas ban", "for", "the bag must stay on a domestic route", BAGS, True,
                       (CONNECTING, SAVER, UNTAGGED), (LIGHT, COMPACT, PREPAID, TAGGED, BUSINESS, ELITE),
                       may="overseas routes open up to {chems}", broken=ABROAD),
        "nonstop": Topic(NONSTOP, "nonstop-only rule", "for", "the bag must fly nonstop", BAGS, True,
                         (ABROAD, SAVER, UNTAGGED), (LIGHT, COMPACT, PREPAID, TAGGED, BUSINESS, ELITE),
                         may="connecting flights open up to {chems}", broken=CONNECTING),
        "business": Topic(BUSINESS, "business-fare requirement", "for", "the passenger must fly on a business fare", BAGS, True,
                          (ABROAD, CONNECTING, UNTAGGED), (LIGHT, COMPACT, PREPAID, TAGGED, ELITE, DOMESTIC),
                          may="passengers on any fare can hand in {chems}", broken=(FARE, "==", "standard")),
        "no_saver": Topic((FARE, "!=", "saver"), "general saver-fare ban", "for", "the passenger must not fly on a saver fare", (), False, (),
                          (PREPAID, TAGGED, ELITE)),
        "elite": Topic(ELITE, "elite-status requirement", "for", "the passenger must have elite status", BAGS, False,
                       (ABROAD, CONNECTING, SAVER, UNTAGGED), (LIGHT, COMPACT, PREPAID, TAGGED, DOMESTIC, NONSTOP),
                       may="passengers of any status can hand in {chems}", broken=(LOYALTY, "==", "plus")),
        "weight": Topic((WEIGHT, "<=", None), "weight allowance", "for", "the bag must weigh {n} kg or less", BAGS, True,
                        (ABROAD, CONNECTING, SAVER, UNTAGGED), (COMPACT, PREPAID, TAGGED, BUSINESS, ELITE, NONSTOP),
                        ladder=(10, 15, 20, 23, 25, 30, 32, 40), unit="kg",
                        changed=("{Ref} switches from {a} kg to {b} kg.", "The airline replaces the {a} kg figure in {ref} with {b} kg.")),
        "length": Topic((LENGTH, "<=", None), "length allowance", "for", "the bag must measure {n} cm or less", BAGS, True,
                        (ABROAD, CONNECTING, SAVER, UNTAGGED), (LIGHT, PREPAID, TAGGED, BUSINESS, ELITE, DOMESTIC),
                        ladder=(90, 120, 160, 200, 240, 280), unit="cm",
                        changed=("{Ref} switches from {a} cm to {b} cm.", "The airline replaces the {a} cm figure in {ref} with {b} cm.")),
        "pieces": Topic((PIECES, "<=", None), "bag-count allowance", "for", "the passenger must hand in {n} bags or fewer", BAGS, False,
                        (ABROAD, CONNECTING, SAVER, UNTAGGED), (LIGHT, COMPACT, PREPAID, TAGGED, BUSINESS, ELITE),
                        ladder=(2, 3, 4, 5, 6, 8), unit="bags",
                        changed=("{Ref} switches from {a} bags to {b} bags.", "The airline replaces the {a}-bag figure in {ref} with {b} bags.")),
    },
    linked=(("route", "fee", ABROAD), ("route", "weight", ABROAD), ("route", "tag", ABROAD), ("nonstop", "tag", CONNECTING),
            ("nonstop", "length", CONNECTING), ("tag", "fee", UNTAGGED), ("tag", "pieces", UNTAGGED)),
    swap={"business": ("fare requirement", (BUSINESS, (FARE, "==", "standard"))), "elite": ("status requirement", (ELITE, (LOYALTY, "==", "plus"))),
          "weight": ("weight allowance", None), "length": ("length allowance", None), "pieces": ("bag-count allowance", None)},
    patterns={
        "add_rule": ("The airline sets a further condition: {must} in cases where {sit}{unless}.", "With effect from today, {must} in cases where {sit}{unless}.",
                     "In cases where {sit}, the airline brings in a condition: {must}{unless}."),
        "delete_rule": ("The airline discontinues {ref}.", "{Ref} is dropped from the baggage policy.", "The airline does not keep {ref}."),
        "add_exception": ("The airline grants an exemption from {ref} in cases where {sit}.", "In cases where {sit}, {ref} is switched off."),
        "may": ("{May} in cases where {sit}.", "In cases where {sit}, {may}."),
        "remove_exception": ("The airline revokes the exemption from {ref} for {noun}.", "{Noun} become subject to {ref}."),
        "change_exception_number": ("{Ref} now exempts {noun2} instead of {noun}.",
                                    "The airline adjusts the exemption from {ref} so that {noun2} qualify in place of {noun}."),
        "exception_to_exception": ("In cases where {sit}, the airline refuses {noun} the exemption from {ref}.",
                                   "The exemption from {ref} for {noun} fails in cases where {sit}."),
        "replace_exception": ("The airline takes the exemption from {ref} away from {noun} and gives one to {noun2}.",
                              "The exemption from {ref} belongs to {noun2} from today, not to {noun}."),
        "linked_rule_exception": ("In cases where {sit}, {ref} is switched off and {ref2} is left on.",
                                  "The airline grants an exemption from {ref}, though none from {ref2}, in cases where {sit}."),
        "linked_may": ("{May} in cases where {sit}, and {ref2} is left on.",),
        "overlap_relaxation": ("In cases where {sit}, the airline exempts {freed_only} from {ref}.",
                               "In cases where {sit}, {ref} is confined to {kept_all}."),
        "cross_cutting_extension": ("Any rule the airline applies to {x} is applied to {y} too from today.", "{Y} are added to each rule about {x}.",
                                    "The airline makes {y} subject to all its rules on {x}."),
        "loosen_and_tighten": ("The airline increases {max} from {A} to {B}, while reducing it to {C} in cases where {sit}.",
                               "{Max} expands from {A} to {B}, but contracts to {C} in cases where {sit}."),
        "tighten_except": ("The airline reduces {max} from {A} to {B}, while leaving it at {A} in cases where {sit}.",
                           "{Max} contracts from {A} to {B}, but not in cases where {sit}, which keep {A}."),
        "shared_exemption": ("In cases where {sit}, {ref} and {ref2} are both switched off.",
                             "The airline grants an exemption from {ref}, and another from {ref2}, in cases where {sit}."),
        "priority_swap": ("A bag that is both {x_is} and {y_is} goes by {ref_y} from today rather than by {ref_x}.",
                          "For bags that are both {x_is} and {y_is}, {ref_y} displaces {ref_x}."),
        "hazard_overrides_exemption": ("From today, the exemption from {ref} for {noun} is withheld from {strict_all}.",
                                       "{Strict_all}, miss out on the exemption from {ref} for {noun} from today, while other {lax} still qualify."),
    },
    easy_patterns={
        "remove_exception": ("The airline extends {ref} to cases where {case}.",),
        "hazard_overrides_exemption": ("The airline extends {ref} to {strict} even in cases where {case}.",),
        "exception_to_exception": ("The airline extends {ref} to cases where {both}.",),
    },
    unchanged_patterns=("{Must} in cases where {sit}.", "In cases where {sit}, {must}."),
    plain={
        "subject": {"fee": "{C} require a prepaid fee", "weight": "{C} can weigh {n} kg at most", "length": "{C} can measure {n} cm at most"},
        "required": {"tag": "A name tag is a must for {c}", "business": "A business fare is a must for {c}"},
        "person": {"pieces": "Agents must refuse {who} from passengers handing in more than {n} bags", "route": "Agents must keep {who} off overseas routes"},
        "leading": {"elite": "only elite flyers can hand in {c}", "weight": "{c} can weigh {n} kg at most"},
    },
    plain_slots=(("subject", "fee", 3, 0), ("subject", "weight", 4, 0), ("subject", "length", 5, 1),
                 ("required", "tag", 6, 0), ("required", "business", 3, 1),
                 ("person", "pieces", 4, 1), ("person", "route", 5, 0),
                 ("leading", "elite", 6, 0), ("leading", "weight", 3, 1),
                 ("must_first", "fee", 4, 0), ("must_first", "tag", 5, 0), ("must_first", "elite", 6, 0),
                 ("case_first", "nonstop", 3, 0), ("case_first", "fee", 4, 0), ("case_first", "business", 5, 0)),
    weaker=("weaker_fare", "business", "no_saver"),
    one_of="one_bag_kind",
)
