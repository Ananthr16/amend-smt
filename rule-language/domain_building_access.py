"""HELD-OUT domain: who may enter a building, and how. For evaluation only, never for training.

One situation is one visitor making one visit. The subject categories are visitor groups, and a
visitor can be in several. generator_heldout.py makes the tasks.
"""
import os

from heldout_wording import HeldoutDomain, Topic

HERE = os.path.dirname(os.path.abspath(__file__))
T, F = True, False
ESCORT, HOST, SIDE, CAMERA, LOCK = "has_escort", "host_confirmed", "side_entrance", "carrying_camera", "lockdown_active"
STAY, CHECKED, GROUP, BADGE = "visit_minutes", "days_since_screening", "group_size", "badge_type"
GROUPS = ("is_contractor", "is_journalist", "is_courier", "is_job_applicant")

SHORT, RECENT = (STAY, "<=", None), (CHECKED, "<=", None)
ESCORTED, CONFIRMED, PHOTO = (ESCORT, "==", T), (HOST, "==", T), (BADGE, "==", "photo_badge")
CALM, FRONT, NO_CAMERA = (LOCK, "==", F), (SIDE, "==", F), (CAMERA, "==", F)
IN_LOCKDOWN, BY_SIDE, WITH_CAMERA = (LOCK, "==", T), (SIDE, "==", T), (CAMERA, "==", T)


def _tail(ctx, _):
    """"(contractors) using the side entrance, carrying a camera and present during a lockdown"."""
    parts = [words for a, words in ((BY_SIDE, "using the side entrance"), (WITH_CAMERA, "carrying a camera"),
                                    (IN_LOCKDOWN, "present during a lockdown")) if a in ctx]
    return (" " + ", ".join(parts[:-1]) + (" and " if parts[1:] else "") + parts[-1]) if parts else ""


def _several(names, tail):
    if not names:
        return "visitors" + tail
    if len(names) == 1:
        return names[0] + tail
    return " or ".join(names) if not tail else f"visitors{tail} who are " + " or ".join(names)


DOMAIN = HeldoutDomain(
    name="building_access",
    split="heldout",
    facts_file=os.path.join(HERE, "facts_building_access.txt"),
    facts_json=os.path.join(HERE, "facts_building_access.json"),
    examples_file=os.path.join(HERE, "examples_building_access.txt"),
    prompt_wording=(("a laboratory safety policy", "a building access policy"),
                    ("one person doing one piece of lab work", "one visitor making one visit"),
                    ("in_fume_hood", "has_escort"), ("eye_protection != none", "badge_type != no_badge"),
                    ("quantity_ml > 10", "visit_minutes > 10")),
    prefix="BA",
    thing="the visitor",
    several=_several,
    not_also="{all} who are not also {others}",
    either_way="{all}, including those who are also {others}",
    amount={"minutes": "{n} minutes", "days": "{n} days", "people": "{n} people"},
    hazards={
        "is_contractor": ("a contractor", "contractors"),
        "is_journalist": ("a journalist", "journalists"),
        "is_courier": ("a courier", "couriers"),
        "is_job_applicant": ("a job applicant", "job applicants"),
    },
    all_hazards=("on the watch list (a contractor, journalist, courier, or job applicant)",
                 "watch-list visitors (contractors, journalists, couriers, or job applicants)"),
    clauses={
        SHORT: ["the visit lasts {n} minutes or less", "the visit is no longer than {n} minutes"],
        (STAY, ">", None): ["the visit lasts more than {n} minutes", "the visit is longer than {n} minutes"],
        RECENT: ["the visitor's background check is {n} days old or less", "the visitor's background check is no more than {n} days old"],
        (CHECKED, ">", None): ["the visitor's background check is more than {n} days old", "the visitor's background check is over {n} days old"],
        ESCORTED: ["a staff member escorts the visitor", "the visitor has a staff escort"],
        (ESCORT, "==", F): ["no staff member escorts the visitor", "the visitor has no staff escort"],
        CONFIRMED: ["the host has confirmed the visit", "the visit has been confirmed by the host"],
        (HOST, "==", F): ["the host has not confirmed the visit", "the visit has not been confirmed by the host"],
        IN_LOCKDOWN: ["a lockdown is in effect", "the building is in lockdown"],
        CALM: ["no lockdown is in effect", "the building is not in lockdown"],
        BY_SIDE: ["the visitor uses the side entrance", "the visitor comes in through the side entrance"],
        FRONT: ["the visitor does not use the side entrance", "the visitor stays away from the side entrance"],
        WITH_CAMERA: ["the visitor is carrying a camera", "the visitor has a camera"],
        NO_CAMERA: ["the visitor is not carrying a camera", "the visitor has no camera"],
        PHOTO: ["the visitor displays a photo badge", "the visitor has a photo badge on display"],
        (BADGE, "!=", "photo_badge"): ["the visitor does not display a photo badge", "the visitor has no photo badge on display"],
    },
    nouns={
        SHORT: "visits of {n} minutes or less",
        RECENT: "visitors whose background check is {n} days old or less",
        ESCORTED: "visitors with a staff escort",
        CONFIRMED: "visits the host has confirmed",
        CALM: "visits outside a lockdown",
        FRONT: "visitors who do not use the side entrance",
        NO_CAMERA: "visitors without a camera",
        PHOTO: "visitors displaying a photo badge",
    },
    ctx_tail=_tail,
    ladders={STAY: (10, 20, 30, 45, 60), CHECKED: (30, 60, 90, 180)},
    topics={
        "escort": Topic(ESCORTED, "escort rule", "for", "a staff member must escort the visitor", GROUPS, True,
                        (IN_LOCKDOWN, BY_SIDE, WITH_CAMERA), (SHORT, CONFIRMED, NO_CAMERA, CALM, RECENT),
                        may="an escort is now optional for {chems}", broken=(ESCORT, "==", F)),
        "photo": Topic(PHOTO, "photo-badge rule", "for", "a photo badge must be on display", GROUPS, True,
                       (IN_LOCKDOWN, BY_SIDE, WITH_CAMERA), (SHORT, ESCORTED, CONFIRMED, NO_CAMERA),
                       may="a photo badge is now optional for {chems}", broken=(BADGE, "==", "paper_badge")),
        "any_badge": Topic((BADGE, "!=", "no_badge"), "general badge rule", "for", "some kind of badge must be on display",
                           (), False, (), (ESCORTED, CALM, CONFIRMED)),
        "host": Topic(CONFIRMED, "host-confirmation rule", "for", "the host must confirm the visit", GROUPS, False,
                      (IN_LOCKDOWN, BY_SIDE, WITH_CAMERA), (SHORT, ESCORTED, RECENT, NO_CAMERA, PHOTO),
                      may="the host's confirmation is now optional for {chems}", broken=(HOST, "==", F)),
        "lockdown": Topic(CALM, "lockdown ban", "for", "the visit must not take place during a lockdown", GROUPS, True,
                          (BY_SIDE, WITH_CAMERA), (SHORT, ESCORTED, CONFIRMED, RECENT),
                          may="visits during a lockdown are now open to {chems}", broken=IN_LOCKDOWN),
        "side": Topic(FRONT, "side-entrance ban", "for", "the side entrance must not be used", GROUPS, True,
                      (IN_LOCKDOWN, WITH_CAMERA), (SHORT, ESCORTED, CONFIRMED, RECENT),
                      may="the side entrance is now open to {chems}", broken=BY_SIDE),
        "camera": Topic(NO_CAMERA, "camera ban", "for", "the visitor must not carry a camera", GROUPS, True,
                        (IN_LOCKDOWN, BY_SIDE), (SHORT, ESCORTED, CONFIRMED, RECENT),
                        may="cameras are now allowed for {chems}", broken=WITH_CAMERA),
        "stay": Topic((STAY, "<=", None), "visit-length limit", "for", "the visit must last {n} minutes or less", GROUPS, True,
                      (IN_LOCKDOWN, BY_SIDE, WITH_CAMERA), (ESCORTED, CONFIRMED, NO_CAMERA, RECENT),
                      ladder=(15, 40, 50, 90, 120, 150, 180, 240), unit="minutes",
                      changed=("{Ref} goes from {a} minutes to {b} minutes.", "Set {ref} to {b} minutes; it used to be {a} minutes.")),
        "check": Topic((CHECKED, "<=", None), "background-check rule", "for",
                       "the visitor's background check must be {n} days old or less", GROUPS, False,
                       (IN_LOCKDOWN, BY_SIDE, WITH_CAMERA), (SHORT, ESCORTED, CONFIRMED, NO_CAMERA),
                       ladder=(30, 60, 90, 120, 180, 365), unit="days",
                       changed=("The oldest background check that {ref} accepts goes from {a} days to {b} days.",
                                "Under {ref}, a background check may now be up to {b} days old; the old maximum was {a} days.")),
        "group": Topic((GROUP, "<=", None), "group-size limit", "for", "the group must have {n} people or fewer", GROUPS, True,
                       (IN_LOCKDOWN, BY_SIDE, WITH_CAMERA), (SHORT, ESCORTED, CONFIRMED, NO_CAMERA),
                       ladder=(2, 4, 5, 6, 8, 10, 12, 20), unit="people",
                       changed=("{Ref} goes from {a} people to {b} people.", "Set {ref} to {b} people; it used to be {a} people.")),
    },
    linked=(("camera", "escort", WITH_CAMERA), ("camera", "stay", WITH_CAMERA), ("lockdown", "host", IN_LOCKDOWN),
            ("lockdown", "group", IN_LOCKDOWN), ("side", "photo", BY_SIDE), ("escort", "stay", (ESCORT, "==", F))),
    swap={"photo": ("badge rule", (PHOTO, (BADGE, "==", "paper_badge"))), "stay": ("visit-length limit", None),
          "check": ("background-check rule", None), "group": ("group-size limit", None)},
    patterns={
        "add_rule": ("Starting now, {must} if {sit}{unless}.", "Add this requirement: if {sit}, {must}{unless}.",
                     "The policy gains a requirement: {must} if {sit}{unless}."),
        "delete_rule": ("{Ref} is abolished.", "We are dropping {ref}.", "{Ref} ends, and nothing replaces it."),
        "add_exception": ("{Ref} is now waived if {sit}.", "If {sit}, {ref} does not have to be followed any longer."),
        "may": ("{May} if {sit}.", "If {sit}, {may}."),
        "remove_exception": ("{Ref} loses its exemption for {noun}.", "{Noun} are not exempt from {ref} any longer."),
        "change_exception_number": ("{Ref} used to exempt {noun}. It will now exempt {noun2}.",
                                    "The exemption in {ref} changes from {noun} to {noun2}."),
        "exception_to_exception": ("The exemption for {noun} in {ref} cannot be used if {sit}.",
                                   "If {sit}, the exemption for {noun} in {ref} does not apply any longer."),
        "replace_exception": ("{Ref} will now exempt {noun2}, and {noun} lose their exemption.",
                              "The exemption in {ref} passes from {noun} to {noun2}."),
        "linked_rule_exception": ("{Ref} is now waived if {sit}, but {ref2} stays in force.",
                                  "If {sit}, {ref} does not have to be followed any longer, though {ref2} still does."),
        "linked_may": ("{May} if {sit}, but {ref2} stays in force.",),
        "overlap_relaxation": ("If {sit}, {ref} is now waived for {freed_only}.",
                               "{Ref} is now waived for {freed} if {sit}, unless the visitor is also {kept_is}."),
        "cross_cutting_extension": ("{Y} now fall under every rule that covers {x}.",
                                    "Every rule that covers {x} covers all {y} too, starting now and on identical terms."),
        "loosen_and_tighten": ("{Max} goes up from {A} to {B}, but down to {C} if {sit}.",
                               "{Max} becomes {B}, up from {A}. If {sit}, however, the maximum is {C}."),
        "tighten_except": ("{Max} goes down from {A} to {B}, but stays at {A} if {sit}.",
                           "{Max} becomes {B}, down from {A}. If {sit}, however, the maximum is still {A}."),
        "shared_exemption": ("Both {ref} and {ref2} are now waived if {sit}.",
                             "If {sit}, neither {ref} nor {ref2} has to be followed any longer."),
        "priority_swap": ("If a visitor is both {x_is} and {y_is}, {ref_y} now overrides {ref_x}.",
                          "Anyone who is both {x_is} and {y_is} must now follow {ref_y}, and not {ref_x}."),
        "hazard_overrides_exemption": ("{Strict} can no longer use the exemption for {noun} in {ref}. Other {lax} still can.",
                                       "In {ref}, the exemption for {noun} is closed to {strict_all}."),
    },
    easy_patterns={
        "remove_exception": ("{Ref} must now be followed even if {case}.",),
        "hazard_overrides_exemption": ("{Strict} must now follow {ref} even if {case}.",),
        "exception_to_exception": ("{Ref} must now also be followed if {both}.",),
    },
    unchanged_patterns=("{Must} if {sit}.", "If {sit}, {must}."),
    plain={
        "subject": {"photo": "{C} must keep a photo badge on display", "stay": "{C} may stay for at most {n} minutes",
                    "group": "{C} may come in groups of at most {n}"},
        "required": {"escort": "A staff escort is mandatory for {c}", "host": "Confirmation from the host is mandatory for {c}"},
        "person": {"check": "Reception must turn away {who} whose background check is more than {n} days old"},
        "leading": {"camera": "{c} must leave cameras outside", "stay": "{c} may stay for at most {n} minutes"},
    },
    plain_slots=(("subject", "photo", 3, 0), ("subject", "stay", 4, 0), ("subject", "group", 5, 1),
                 ("required", "escort", 6, 0), ("required", "host", 3, 1),
                 ("person", "check", 4, 1), ("person", "check", 5, 0),
                 ("leading", "camera", 6, 0), ("leading", "stay", 3, 1),
                 ("must_first", "escort", 4, 0), ("must_first", "side", 5, 0), ("must_first", "host", 6, 0),
                 ("case_first", "photo", 3, 0), ("case_first", "camera", 4, 0), ("case_first", "lockdown", 5, 0)),
    weaker=("weaker_badge", "photo", "any_badge"),
    one_of="one_group",
)
