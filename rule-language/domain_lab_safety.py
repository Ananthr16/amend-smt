"""The lab-safety domain for generator.py: facts, rule templates and English wording.

A domain is a module with one DOMAIN object. Everything that is specific to lab
safety lives here; generator.py itself never names a fact.

An atom is (fact, op, value), the same as a ("cmp", ...) node in the shared tree.
"""
import os
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))


@dataclass(frozen=True)
class Topic:
    """One kind of requirement a rule can impose."""
    then: tuple                 # the required atom; value None means "a number from ladder"
    name: str                   # "fume-hood rule", used in "the fume-hood rule for toxic chemicals"
    prep: str                   # word that links the name to the chemicals ("for", "with")
    must: str                   # the requirement as a clause ("{n}" is the number)
    subjects: tuple = ()        # hazards the rule may be about
    need_subject: bool = True   # False: the rule may also apply to all work
    ctx: tuple = ()             # atoms that may narrow the rule ("only after hours")
    exc: tuple = ()             # atoms that may be exempted (int atoms: value None = from ladder)
    ladder: tuple = ()
    may: str = ""               # permission wording for a relaxation ("{chems}" = the chemicals)
    broken: tuple = None        # an atom that breaks the requirement (for the permission check)
    changed: tuple = ()         # wordings for a changed number ({ref}, {a}, {b}, {raised})
    unit: str = ""


@dataclass(frozen=True)
class Domain:
    name: str
    split: str                  # "train" or "heldout"; generator.py never mixes them
    facts_file: str
    hazards: dict               # fact -> (words after "is", plural noun)
    all_hazards: tuple          # (singular description, plural description)
    clauses: dict               # atom (number as None) -> list of equivalent clauses
    nouns: dict                 # atom (number as None) -> what an exemption is "for"
    ctx_tail: object            # function: (a rule's ctx atoms, is it about chemicals?) -> words after them
    ladders: dict               # int fact -> numbers used in conditions
    topics: dict
    linked: tuple               # (topic, linked topic, atom): easing the first brings the second into play
    swap: dict = field(default_factory=dict)   # topic -> two different requirements for precedence tasks


T, F = True, False
HOOD, ALONE, LATE, OK, OPEN = "in_fume_hood", "working_alone", "after_hours", "supervisor_approval", "container_opened"
QTY, TRAIN, TEST, EYE = "quantity_ml", "training_months_ago", "months_since_peroxide_test", "eye_protection"
HAZ = ("is_flammable", "is_corrosive", "is_toxic", "is_peroxide_former")
SMALL = (QTY, "<=", None)
RECENT = (TRAIN, "<=", None)
IN_HOOD, APPROVED, UNOPENED = (HOOD, "==", T), (OK, "==", T), (OPEN, "==", F)
COMPANY, DAYTIME, GOGGLES = (ALONE, "==", F), (LATE, "==", F), (EYE, "==", "splash_goggles")
IS_ALONE, IS_LATE, IS_OPEN = (ALONE, "==", T), (LATE, "==", T), (OPEN, "==", T)


def _ctx_tail(ctx, chemicals):
    """"(toxic chemicals) in opened containers handled alone after hours", "(work) done after hours"."""
    out = (" in opened containers" if chemicals else " with opened containers") if IS_OPEN in ctx else ""
    if IS_ALONE in ctx or IS_LATE in ctx:
        out += " handled" if chemicals else " done"
    return out + (" alone" if IS_ALONE in ctx else "") + (" after hours" if IS_LATE in ctx else "")


DOMAIN = Domain(
    name="lab_safety",
    split="train",
    facts_file=os.path.join(HERE, "facts_A.txt"),
    hazards={
        "is_flammable": ("flammable", "flammable chemicals"),
        "is_corrosive": ("corrosive", "corrosive chemicals"),
        "is_toxic": ("toxic", "toxic chemicals"),
        "is_peroxide_former": ("a peroxide former", "peroxide formers"),
    },
    all_hazards=("hazardous (flammable, corrosive, toxic, or a peroxide former)",
                 "hazardous chemicals (flammable, corrosive, toxic, or peroxide formers)"),
    clauses={
        SMALL: ["the amount is {n} mL or less", "the amount is at most {n} mL"],
        (QTY, ">", None): ["the amount is more than {n} mL", "the amount is over {n} mL"],
        RECENT: ["the person's last safety training was at most {n} months ago"],
        (TRAIN, ">", None): ["the person's last safety training was more than {n} months ago"],
        IN_HOOD: ["the work is done inside a fume hood"],
        (HOOD, "==", F): ["the work is done outside a fume hood", "the work is not done in a fume hood"],
        APPROVED: ["the supervisor has approved the work in advance"],
        (OK, "==", F): ["the supervisor has not approved the work in advance"],
        IS_ALONE: ["the person is working alone"],
        COMPANY: ["the person is not working alone"],
        IS_LATE: ["the work is done after hours"],
        DAYTIME: ["the work is done during normal hours"],
        IS_OPEN: ["the container has been opened"],
        UNOPENED: ["the container has not been opened"],
        GOGGLES: ["the person is wearing splash goggles"],
        (EYE, "!=", "splash_goggles"): ["the person is not wearing splash goggles"],
    },
    nouns={
        SMALL: "amounts of {n} mL or less",
        RECENT: "people whose last safety training was at most {n} months ago",
        IN_HOOD: "work done inside a fume hood",
        APPROVED: "work the supervisor has approved in advance",
        COMPANY: "people who are not working alone",
        DAYTIME: "work done during normal hours",
        UNOPENED: "unopened containers",
        GOGGLES: "people wearing splash goggles",
    },
    ctx_tail=_ctx_tail,
    ladders={QTY: (5, 10, 25, 50, 100, 200, 250, 500), TRAIN: (3, 6, 12)},
    topics={
        "hood": Topic(IN_HOOD, "fume-hood rule", "for", "the work must be done inside a fume hood",
                      HAZ, True, (IS_LATE, IS_ALONE, IS_OPEN), (SMALL, APPROVED, UNOPENED, COMPANY, DAYTIME),
                      may="{chems} may now be handled outside a fume hood", broken=(HOOD, "==", F)),
        "goggles": Topic(GOGGLES, "splash-goggles rule", "for", "splash goggles must be worn",
                         HAZ, True, (IS_LATE, IS_ALONE, IS_OPEN), (SMALL, IN_HOOD, UNOPENED, APPROVED),
                         may="Splash goggles are no longer needed for {chems}", broken=(EYE, "==", "safety_glasses")),
        "any_eye": Topic((EYE, "!=", "none"), "general eye-protection rule", "for", "eye protection must be worn",
                         (), False, (), (UNOPENED, DAYTIME, IN_HOOD)),
        "approval": Topic(APPROVED, "supervisor-approval rule", "for", "the supervisor must approve the work in advance",
                          HAZ, False, (IS_ALONE, IS_LATE, IS_OPEN), (SMALL, IN_HOOD, RECENT, UNOPENED, GOGGLES),
                          may="Supervisor approval is no longer needed for {chems}", broken=(OK, "==", F)),
        "not_alone": Topic(COMPANY, "rule against working alone", "with", "nobody may work alone",
                           HAZ, True, (IS_LATE, IS_OPEN), (SMALL, IN_HOOD, APPROVED, RECENT, GOGGLES),
                           may="People may now work alone with {chems}", broken=IS_ALONE),
        "daytime": Topic(DAYTIME, "rule against after-hours work", "with", "no work may be done after hours",
                         HAZ, True, (IS_ALONE, IS_OPEN), (SMALL, IN_HOOD, APPROVED, RECENT),
                         may="Work with {chems} may now be done after hours", broken=IS_LATE),
        "unopened": Topic(UNOPENED, "rule against opened containers", "of", "the container must be unopened",
                          HAZ, True, (IS_LATE, IS_ALONE), (SMALL, IN_HOOD, APPROVED, RECENT),
                          may="Opened containers of {chems} may now be handled", broken=IS_OPEN),
        "limit": Topic((QTY, "<=", None), "quantity limit", "for", "the amount must be {n} mL or less",
                       HAZ, True, (IS_LATE, IS_ALONE, IS_OPEN), (IN_HOOD, APPROVED, UNOPENED, RECENT),
                       ladder=(250, 500, 1000, 2000, 2500, 4000, 5000, 8000), unit="mL",
                       changed=("{Ref} is {raised} from {a} mL to {b} mL.",
                                "{Ref} is now {b} mL instead of {a} mL.")),
        "training": Topic((TRAIN, "<=", None), "safety-training rule", "for",
                          "the person's last safety training must be at most {n} months ago",
                          HAZ, False, (IS_ALONE, IS_LATE, IS_OPEN), (IN_HOOD, APPROVED, COMPANY, UNOPENED, SMALL),
                          ladder=(3, 6, 12, 18, 24, 36), unit="months",
                          changed=("Under {ref}, the last training must now be at most {b} months ago, instead of at most {a} months ago.",
                                   "The maximum training age in {ref} is {raised} from {a} months to {b} months.")),
        "test": Topic((TEST, "<=", None), "peroxide-testing rule", "for",
                      "the last peroxide test must be at most {n} months ago",
                      ("is_peroxide_former",), True, (IS_OPEN, IS_LATE, IS_ALONE), (SMALL, UNOPENED, IN_HOOD, APPROVED),
                      ladder=(2, 3, 6, 9, 12, 18), unit="months",
                      changed=("Under {ref}, the last test must now be at most {b} months ago, instead of at most {a} months ago.",
                               "The maximum test age in {ref} is {raised} from {a} months to {b} months.")),
    },
    linked=(
        ("not_alone", "approval", IS_ALONE), ("not_alone", "training", IS_ALONE),
        ("not_alone", "limit", IS_ALONE), ("hood", "limit", (HOOD, "==", F)), ("daytime", "approval", IS_LATE),
        ("daytime", "not_alone", IS_LATE), ("daytime", "limit", IS_LATE),
        ("unopened", "goggles", IS_OPEN), ("unopened", "hood", IS_OPEN), ("unopened", "approval", IS_OPEN),
    ),
    swap={
        "eye": ("eye-protection rule", ((EYE, "==", "splash_goggles"), (EYE, "==", "safety_glasses"))),
        "limit": ("quantity limit", None),
        "training": ("safety-training rule", None),
    },
)
