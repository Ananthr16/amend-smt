"""TRAINING domain: who may do what at a sports club.

One situation is one member coming to the club for one session. The subject categories are kinds of
member, and a member can be of several kinds. generator_newdomains.py makes the tasks. The container
class is the one the held-out domains use (it holds a domain's own sentence patterns); none of their
wording is used here.
"""
import os

from heldout_wording import HeldoutDomain as PatternDomain, Topic

HERE = os.path.dirname(os.path.abspath(__file__))
T, F = True, False
WAIVER, DUES, POOL, PEAK = "waiver_signed", "dues_settled", "uses_pool", "peak_session"
GUESTS, CLASSES, AGE, TIER, BOOKING = "guests_brought", "class_signups", "member_age", "membership_tier", "booking_channel"
MEMBERS = ("is_student", "is_trial_member", "is_squad_player", "is_volunteer")

YOUNG, FEW_GUESTS, FEW_CLASSES = (AGE, "<=", None), (GUESTS, "<=", None), (CLASSES, "<=", None)
SIGNED, SETTLED, GOLD, BY_APP = (WAIVER, "==", T), (DUES, "==", T), (TIER, "==", "gold"), (BOOKING, "==", "app")
DRY, OFF_PEAK = (POOL, "==", F), (PEAK, "==", F)
BEHIND, SWIMS, AT_PEAK, BRONZE, BY_PHONE = (DUES, "==", F), (POOL, "==", T), (PEAK, "==", T), (TIER, "==", "bronze"), (BOOKING, "==", "phone")


def _tail(ctx, _):
    """"(students) on the bronze tier with overdue fees who swim at peak time"."""
    out = (" on the bronze tier" if BRONZE in ctx else "") + (" with overdue dues" if BEHIND in ctx else "")
    acts = [w for a, w in ((BY_PHONE, "book by phone"), (SWIMS, "swim")) if a in ctx]
    if acts:
        return out + " who " + " and ".join(acts) + (" at peak time" if AT_PEAK in ctx else "")
    return out + (" who come at peak time" if AT_PEAK in ctx else "")


def _several(names, tail):
    return (" or ".join(names) if names else "members") + tail


DOMAIN = PatternDomain(
    name="club_membership",
    split="train",
    facts_file=os.path.join(HERE, "facts_club_membership.txt"),
    facts_json=os.path.join(HERE, "facts_club_membership.json"),
    examples_file=os.path.join(HERE, "examples_club_membership.txt"),
    prompt_wording=(("a laboratory safety policy", "a sports club's membership policy"),
                    ("one person doing one piece of lab work", "one member coming to the club for one session"),
                    ("in_fume_hood", "waiver_signed"), ("eye_protection != none", "membership_tier != bronze"),
                    ("quantity_ml > 10", "class_signups > 10")),
    prefix="CM",
    thing="the member",
    several=_several,
    not_also="{all} who are not {others} as well",
    either_way="{all}, whether {others} or not",
    amount={"guests": "{n} guests", "sign-ups": "{n} sign-ups"},
    hazards={
        "is_student": ("a student", "students"),
        "is_trial_member": ("a trial member", "trial members"),
        "is_squad_player": ("a squad player", "squad players"),
        "is_volunteer": ("a volunteer", "volunteers"),
    },
    all_hazards=("in one of the special programs (student, trial member, squad player, or volunteer)",
                 "special-program members (students, trial members, squad players, or volunteers)"),
    clauses={
        YOUNG: ["the member is {n} years old or younger", "the member is aged {n} or under"],
        (AGE, ">", None): ["the member is more than {n} years old", "the member is older than {n}"],
        FEW_GUESTS: ["the member brings {n} guests or fewer", "the member brings at most {n} guests"],
        (GUESTS, ">", None): ["the member brings more than {n} guests", "the member brings over {n} guests"],
        FEW_CLASSES: ["the member has {n} class sign-ups or fewer", "the member is signed up for at most {n} classes"],
        (CLASSES, ">", None): ["the member has more than {n} class sign-ups", "the member is signed up for over {n} classes"],
        SIGNED: ["the member has signed a waiver", "the member has a signed waiver on file"],
        (WAIVER, "==", F): ["the member has not signed a waiver", "the member has no signed waiver on file"],
        SETTLED: ["the member has settled their dues", "the member is up to date with their dues"],
        BEHIND: ["the member has overdue dues", "the member is behind on their dues"],
        GOLD: ["the member is on the gold tier", "the member has a gold membership"],
        (TIER, "!=", "gold"): ["the member is not on the gold tier", "the member does not have a gold membership"],
        BRONZE: ["the member is on the bronze tier", "the member has a bronze membership"],
        BY_APP: ["the member books in the app", "the member uses the app to book"],
        (BOOKING, "!=", "app"): ["the member does not book in the app", "the member books outside the app"],
        BY_PHONE: ["the member books by phone", "the member uses the phone line to book"],
        DRY: ["the member stays out of the pool", "the member does not swim"],
        SWIMS: ["the member uses the pool", "the member swims"],
        OFF_PEAK: ["the member comes at an off-peak time", "the member avoids peak time"],
        AT_PEAK: ["the member comes at peak time", "the member picks a peak-time session"],
    },
    nouns={
        YOUNG: "members aged {n} or under",
        FEW_GUESTS: "members who bring at most {n} guests",
        FEW_CLASSES: "members with at most {n} class sign-ups",
        SIGNED: "members with a signed waiver",
        SETTLED: "members who have settled their dues",
        GOLD: "gold-tier members",
        BY_APP: "members who book in the app",
        DRY: "members who stay out of the pool",
        OFF_PEAK: "members who come at off-peak times",
    },
    ctx_tail=_tail,
    ladders={AGE: (12, 14, 16, 18, 21), GUESTS: (1, 2, 3), CLASSES: (2, 3, 4)},
    topics={
        "waiver": Topic(SIGNED, "waiver requirement", "for", "the member must have a signed waiver", MEMBERS, True,
                        (SWIMS, AT_PEAK, BEHIND, BRONZE, BY_PHONE), (YOUNG, FEW_GUESTS, SETTLED, GOLD, BY_APP, DRY),
                        may="the waiver becomes voluntary for {chems}", broken=(WAIVER, "==", F)),
        "dues": Topic(SETTLED, "dues requirement", "for", "the member must have settled their dues", MEMBERS, True,
                      (SWIMS, AT_PEAK, BRONZE, BY_PHONE), (YOUNG, FEW_GUESTS, FEW_CLASSES, SIGNED, GOLD, OFF_PEAK),
                      may="the club stops asking about overdue dues for {chems}", broken=BEHIND),
        "pool": Topic(DRY, "pool ban", "for", "the member must stay out of the pool", MEMBERS, True,
                      (AT_PEAK, BEHIND, BRONZE, BY_PHONE), (YOUNG, FEW_GUESTS, SIGNED, SETTLED, GOLD, OFF_PEAK),
                      may="the pool opens its doors to {chems}", broken=SWIMS),
        "peak": Topic(OFF_PEAK, "peak-time ban", "for", "the member must come at an off-peak time", MEMBERS, True,
                      (SWIMS, BEHIND, BRONZE, BY_PHONE), (YOUNG, FEW_GUESTS, FEW_CLASSES, SIGNED, SETTLED, GOLD, BY_APP),
                      may="peak-time sessions become available to {chems}", broken=AT_PEAK),
        "tier": Topic(GOLD, "gold-tier requirement", "for", "the member must be on the gold tier", MEMBERS, True,
                      (SWIMS, AT_PEAK, BEHIND, BY_PHONE), (YOUNG, FEW_GUESTS, FEW_CLASSES, SIGNED, SETTLED, BY_APP),
                      may="the club accepts any tier for {chems}", broken=(TIER, "==", "silver")),
        "book": Topic(BY_APP, "app-booking requirement", "for", "the member must book in the app", MEMBERS, False,
                      (SWIMS, AT_PEAK, BEHIND, BRONZE), (YOUNG, FEW_GUESTS, FEW_CLASSES, SIGNED, SETTLED, GOLD),
                      may="booking in the app becomes voluntary for {chems}", broken=(BOOKING, "==", "front_desk")),
        "no_phone": Topic((BOOKING, "!=", "phone"), "general phone-booking ban", "for", "the member must not book by phone", (), False, (),
                          (SIGNED, SETTLED, GOLD)),
        "guests": Topic((GUESTS, "<=", None), "guest cap", "for", "the member must bring {n} guests or fewer", MEMBERS, True,
                        (SWIMS, AT_PEAK, BEHIND, BRONZE, BY_PHONE), (YOUNG, FEW_CLASSES, SIGNED, SETTLED, GOLD, OFF_PEAK, BY_APP),
                        ladder=(1, 2, 3, 4, 5, 6, 8), unit="guests",
                        changed=("The club changes {ref} to {b} guests, replacing the old figure of {a}.", "{Ref} is rewritten: {b} guests at most, where it once said {a}.",
                                 "The club shifts {ref} from {a} guests to {b}.")),
        "classes": Topic((CLASSES, "<=", None), "class sign-up cap", "for", "the member must have {n} class sign-ups or fewer", MEMBERS, False,
                         (SWIMS, AT_PEAK, BEHIND, BRONZE, BY_PHONE), (YOUNG, FEW_GUESTS, SIGNED, SETTLED, GOLD, OFF_PEAK, BY_APP),
                         ladder=(2, 3, 4, 5, 6, 8, 10, 12), unit="sign-ups",
                         changed=("The club changes {ref} to {b} sign-ups, replacing the old figure of {a}.", "{Ref} is rewritten: {b} sign-ups at most, where it once said {a}.",
                                  "The club shifts {ref} from {a} sign-ups to {b}.")),
    },
    linked=(("dues", "waiver", BEHIND), ("dues", "guests", BEHIND), ("dues", "classes", BEHIND), ("pool", "waiver", SWIMS),
            ("pool", "guests", SWIMS), ("peak", "guests", AT_PEAK), ("peak", "book", AT_PEAK), ("peak", "classes", AT_PEAK)),
    swap={"book": ("booking rule", (BY_APP, (BOOKING, "==", "front_desk"))), "tier": ("tier requirement", (GOLD, (TIER, "==", "silver"))),
          "guests": ("guest cap", None), "classes": ("class sign-up cap", None)},
    patterns={
        "add_rule": ("The club introduces a requirement: {must} any time {sit}{unless}.", "Starting this season, {must} any time {sit}{unless}.",
                     "Members should note a change. Any time {sit}, {must}{unless}.", "The club now asks for one thing more: any time {sit}, {must}{unless}."),
        "delete_rule": ("The club repeals {ref}.", "{Ref} is struck from the rulebook.", "Members can forget about {ref}.",
                        "The club calls time on {ref}."),
        "add_exception": ("{Ref} is suspended any time {sit}.", "Any time {sit}, the club turns off {ref}.",
                          "The club carves out an exemption from {ref}, good any time {sit}."),
        "may": ("{May} any time {sit}.", "Any time {sit}, {may}."),
        "remove_exception": ("The club withdraws the exemption from {ref} that {noun} had.", "{Noun} have to meet {ref} like everyone else.",
                             "The club closes the loophole in {ref} for {noun}."),
        "change_exception_number": ("{Noun2} are exempt from {ref}; previously it was {noun}.",
                                    "The club resets the exemption from {ref}, moving it from {noun} to {noun2}."),
        "exception_to_exception": ("Any time {sit}, {noun} are back under {ref}.",
                                   "The club denies {noun} their exemption from {ref} any time {sit}."),
        "replace_exception": ("The club updates the list of who is exempt from {ref}: {noun} come off and {noun2} go on.",
                              "{Noun2} take over from {noun} as the ones exempt from {ref}."),
        "linked_rule_exception": ("{Ref} is suspended any time {sit}, with {ref2} unaffected.",
                                  "Any time {sit}, the club turns off {ref} but keeps {ref2} switched on."),
        "linked_may": ("{May} any time {sit}, with {ref2} unaffected.",),
        "overlap_relaxation": ("Any time {sit}, {freed_only} are let off {ref}.",
                               "Any time {sit}, the club narrows {ref} down to {kept_all}.",
                               "The club suspends {ref} for {freed_only} any time {sit}."),
        "cross_cutting_extension": ("The club holds {y} to every rule it has for {x}.", "Each rule that names {x} is rewritten to name {y} too.",
                                    "{Y} are bound by all the rules that bind {x}, starting this season.",
                                    "The club copies all its rules for {x} over to {y}."),
        "loosen_and_tighten": ("The club moves {max} up from {A} to {B}, and down to {C} any time {sit}.",
                               "{Max} grows from {A} to {B}, with a tighter figure of {C} any time {sit}."),
        "tighten_except": ("The club trims {max} from {A} to {B}, keeping it at {A} any time {sit}.",
                           "{Max} tightens from {A} to {B}, with the old figure of {A} kept any time {sit}."),
        "shared_exemption": ("Any time {sit}, members are free of both {ref} and {ref2}.",
                             "The club suspends {ref} as well as {ref2} any time {sit}."),
        "priority_swap": ("Someone who is both {x_is} and {y_is} answers to {ref_y} from this season, no longer to {ref_x}.",
                          "The club now puts {ref_y} ahead of {ref_x} for a member who is both {x_is} and {y_is}.",
                          "Any time a member is both {x_is} and {y_is}, the club swaps {ref_x} for {ref_y}."),
        "hazard_overrides_exemption": ("The exemption from {ref} for {noun} becomes off limits to {strict_all}.",
                                       "{Strict_all}, give up the exemption from {ref} for {noun}, which other {lax} keep."),
    },
    easy_patterns={
        "remove_exception": ("The club starts enforcing {ref} even when {case}.",),
        "hazard_overrides_exemption": ("The club starts enforcing {ref} on {strict} even when {case}.",),
        "exception_to_exception": ("The club also starts enforcing {ref} when {both}.",),
    },
    unchanged_patterns=("{Must} any time {sit}.", "Any time {sit}, {must}."),
    plain={
        "subject": {"waiver": "{C} need a signed waiver on file", "guests": "{C} can bring {n} guests at most",
                    "classes": "{C} can sign up for {n} classes at most"},
        "required": {"book": "Booking in the app is obligatory for {c}", "dues": "Settled dues are obligatory for {c}"},
        "person": {"pool": "Lifeguards must keep {who} out of the pool", "peak": "The front desk must turn {who} away at peak time"},
        "leading": {"tier": "{c} need a gold membership", "guests": "{c} can bring {n} guests at most"},
    },
    plain_slots=(("subject", "waiver", 3, 0), ("subject", "guests", 4, 0), ("subject", "classes", 5, 1),
                 ("required", "book", 6, 0), ("required", "dues", 3, 1),
                 ("person", "pool", 4, 1), ("person", "peak", 5, 0),
                 ("leading", "tier", 6, 0), ("leading", "guests", 3, 1),
                 ("must_first", "waiver", 4, 0), ("must_first", "pool", 5, 0), ("must_first", "book", 6, 0),
                 ("case_first", "dues", 3, 0), ("case_first", "tier", 4, 0), ("case_first", "peak", 5, 0)),
    weaker=("weaker_booking", "book", "no_phone"),
    one_of="one_member_kind",
)
