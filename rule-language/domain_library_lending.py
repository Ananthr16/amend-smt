"""TRAINING domain: what a library lends, to whom, and for how long.

One situation is one borrower taking out one item. The subject categories are kinds of item, and an
item can be of several kinds. generator_newdomains.py makes the tasks. The container class is the one
the held-out domains use (it holds a domain's own sentence patterns); none of their wording is used here.
"""
import os

from heldout_wording import HeldoutDomain as PatternDomain, Topic

HERE = os.path.dirname(os.path.abspath(__file__))
T, F = True, False
RESERVED, ROOM, PAID, FINES = "reserved_by_other", "kept_in_reading_room", "deposit_paid", "owes_fines"
WEEKS, RENEWALS, OUT, READER, PICKUP = "loan_weeks", "renewals_used", "titles_out", "reader_type", "pickup_method"
ITEMS = ("is_rare_edition", "is_new_release", "is_reference_work", "is_local_history")

BRIEF, FEW_OUT = (WEEKS, "<=", None), (OUT, "<=", None)
IN_ROOM, DEPOSIT, RESEARCHER, COUNTER = (ROOM, "==", T), (PAID, "==", T), (READER, "==", "researcher"), (PICKUP, "==", "counter")
FREE, NO_FINES = (RESERVED, "==", F), (FINES, "==", F)
ON_HOLD, WITH_FINES, JUNIOR, BY_MAIL = (RESERVED, "==", T), (FINES, "==", T), (READER, "==", "junior"), (PICKUP, "==", "mail")
TAKEN_OUT = (ROOM, "==", F)
CTX = (ON_HOLD, WITH_FINES, JUNIOR, BY_MAIL)


def _tail(ctx, _):
    """"(rare editions) reserved by someone else and lent to junior readers with unpaid fines"."""
    who = "junior readers" if JUNIOR in ctx else "borrowers" if WITH_FINES in ctx else ""
    parts = [words for a, words in ((ON_HOLD, "reserved by someone else"), (BY_MAIL, "sent by mail"),
                                    (TAKEN_OUT, "taken out of the reading room")) if a in ctx]
    if who:
        parts.append(f"lent to {who}" + (" with unpaid fines" if WITH_FINES in ctx else ""))
    return (" " + ", ".join(parts[:-1]) + (" and " if parts[1:] else "") + parts[-1]) if parts else ""


def _several(names, tail):
    return (" or ".join(names) if names else "items") + tail


DOMAIN = PatternDomain(
    name="library_lending",
    split="train",
    facts_file=os.path.join(HERE, "facts_library_lending.txt"),
    facts_json=os.path.join(HERE, "facts_library_lending.json"),
    examples_file=os.path.join(HERE, "examples_library_lending.txt"),
    prompt_wording=(("a laboratory safety policy", "a library lending policy"),
                    ("one person doing one piece of lab work", "one borrower taking out one item"),
                    ("in_fume_hood", "deposit_paid"), ("eye_protection != none", "pickup_method != mail"),
                    ("quantity_ml > 10", "loan_weeks > 10")),
    prefix="LL",
    thing="the item",
    several=_several,
    not_also="{all} that do not double as {others}",
    either_way="{all}, even ones that double as {others}",
    amount={"weeks": "{n} weeks", "renewals": "{n} renewals", "titles": "{n} titles"},
    hazards={
        "is_rare_edition": ("a rare edition", "rare editions"),
        "is_new_release": ("a new release", "new releases"),
        "is_reference_work": ("a reference work", "reference works"),
        "is_local_history": ("a local-history title", "local-history titles"),
    },
    all_hazards=("in a special collection (a rare edition, new release, reference work, or local-history title)",
                 "special-collection items (rare editions, new releases, reference works, or local-history titles)"),
    clauses={
        BRIEF: ["the loan runs for {n} weeks or less", "the loan is for at most {n} weeks"],
        (WEEKS, ">", None): ["the loan runs for more than {n} weeks", "the loan is longer than {n} weeks"],
        FEW_OUT: ["the borrower has {n} titles or fewer on loan", "the borrower has at most {n} titles out"],
        (OUT, ">", None): ["the borrower has more than {n} titles on loan", "the borrower has over {n} titles out"],
        IN_ROOM: ["the item stays in the reading room", "the item is only used in the reading room"],
        TAKEN_OUT: ["the item leaves the reading room", "the item is taken out of the reading room"],
        DEPOSIT: ["the borrower has paid a deposit", "a deposit has been paid"],
        (PAID, "==", F): ["the borrower has paid no deposit", "no deposit has been paid"],
        RESEARCHER: ["the borrower is a researcher", "the borrower has a researcher account"],
        (READER, "!=", "researcher"): ["the borrower is not a researcher", "the borrower has no researcher account"],
        JUNIOR: ["the borrower is a junior reader", "the borrower has a junior account"],
        COUNTER: ["the item is picked up at the counter", "the borrower collects the item at the counter"],
        (PICKUP, "!=", "counter"): ["the item is not picked up at the counter", "the borrower does not collect the item at the counter"],
        BY_MAIL: ["the item is sent by mail", "the library mails the item"],
        FREE: ["nobody else has reserved the item", "the item is not reserved by someone else"],
        ON_HOLD: ["someone else has reserved the item", "the item is reserved by someone else"],
        NO_FINES: ["the borrower has no unpaid fines", "the borrower owes no fines"],
        WITH_FINES: ["the borrower has unpaid fines", "the borrower owes fines"],
    },
    nouns={
        BRIEF: "loans of {n} weeks or less",
        FEW_OUT: "borrowers with at most {n} titles out",
        IN_ROOM: "items that stay in the reading room",
        DEPOSIT: "loans with a paid deposit",
        RESEARCHER: "researchers",
        COUNTER: "items picked up at the counter",
        FREE: "items nobody else has reserved",
        NO_FINES: "borrowers without unpaid fines",
    },
    ctx_tail=_tail,
    ladders={WEEKS: (1, 2, 3, 4), OUT: (2, 3, 4, 6, 8)},
    topics={
        "deposit": Topic(DEPOSIT, "deposit requirement", "for", "the borrower must pay a deposit", ITEMS, True,
                         CTX, (BRIEF, FEW_OUT, IN_ROOM, RESEARCHER, COUNTER, NO_FINES),
                         may="borrowers can now skip the deposit for {chems}", broken=(PAID, "==", F)),
        "room": Topic(IN_ROOM, "reading-room rule", "for", "the item must stay in the reading room", ITEMS, True,
                      CTX, (BRIEF, FEW_OUT, DEPOSIT, RESEARCHER, NO_FINES),
                      may="borrowers can now take home {chems}", broken=TAKEN_OUT),
        "counter": Topic(COUNTER, "counter-pickup rule", "for", "the item must be picked up at the counter", ITEMS, False,
                         (ON_HOLD, WITH_FINES, JUNIOR, TAKEN_OUT), (BRIEF, FEW_OUT, DEPOSIT, RESEARCHER, NO_FINES),
                         may="borrowers now have a free choice of pickup method for {chems}", broken=(PICKUP, "==", "locker")),
        "no_mail": Topic((PICKUP, "!=", "mail"), "general mailing ban", "for", "the item must not be sent by mail", (), False, (),
                         (DEPOSIT, RESEARCHER, NO_FINES)),
        "hold": Topic(FREE, "reserved-item ban", "for", "the item must not be reserved by someone else", ITEMS, True,
                      (WITH_FINES, JUNIOR, BY_MAIL, TAKEN_OUT), (BRIEF, FEW_OUT, IN_ROOM, DEPOSIT, RESEARCHER),
                      may="borrowers can now take out reserved copies of {chems}", broken=ON_HOLD),
        "fines": Topic(NO_FINES, "unpaid-fines ban", "for", "the borrower must have no unpaid fines", ITEMS, True,
                       (ON_HOLD, JUNIOR, BY_MAIL, TAKEN_OUT), (BRIEF, FEW_OUT, IN_ROOM, DEPOSIT, RESEARCHER, COUNTER),
                       may="borrowers with unpaid fines can now take out {chems}", broken=WITH_FINES),
        "researcher": Topic(RESEARCHER, "researchers-only rule", "for", "the borrower must be a researcher", ITEMS, True,
                            (ON_HOLD, WITH_FINES, BY_MAIL, TAKEN_OUT), (BRIEF, FEW_OUT, IN_ROOM, DEPOSIT, COUNTER, NO_FINES),
                            may="borrowers of every kind can now take out {chems}", broken=(READER, "==", "adult")),
        "weeks": Topic((WEEKS, "<=", None), "loan-length cap", "for", "the loan must run for {n} weeks or less", ITEMS, True,
                       CTX, (FEW_OUT, IN_ROOM, DEPOSIT, RESEARCHER, COUNTER, NO_FINES),
                       ladder=(2, 3, 4, 6, 8, 10, 12, 16), unit="weeks",
                       changed=("{Ref} is reset from {a} weeks to {b} weeks.", "The library is moving {ref} from {a} weeks to {b}.",
                                "Under {ref}, loans can run for {b} weeks at most, in place of {a}.")),
        "renewals": Topic((RENEWALS, "<=", None), "renewal cap", "for", "the loan must have {n} renewals or fewer", ITEMS, False,
                          CTX, (BRIEF, FEW_OUT, DEPOSIT, RESEARCHER, COUNTER, NO_FINES),
                          ladder=(2, 3, 4, 5, 6, 8), unit="renewals",
                          changed=("{Ref} is reset from {a} renewals to {b} renewals.", "The library is moving {ref} from {a} renewals to {b}.",
                                   "Under {ref}, a loan can be renewed {b} times at most, in place of {a}.")),
        "out": Topic((OUT, "<=", None), "titles-out cap", "for", "the borrower must have {n} titles or fewer on loan", ITEMS, True,
                     CTX, (BRIEF, IN_ROOM, DEPOSIT, RESEARCHER, COUNTER, NO_FINES),
                     ladder=(3, 5, 8, 10, 12, 15, 20, 25), unit="titles",
                     changed=("{Ref} is reset from {a} titles to {b} titles.", "The library is moving {ref} from {a} titles to {b}.",
                              "Under {ref}, a borrower can have {b} titles out at most, in place of {a}.")),
    },
    linked=(("room", "deposit", TAKEN_OUT), ("room", "weeks", TAKEN_OUT), ("room", "renewals", TAKEN_OUT), ("hold", "weeks", ON_HOLD),
            ("hold", "deposit", ON_HOLD), ("fines", "deposit", WITH_FINES), ("fines", "out", WITH_FINES),
            ("fines", "weeks", WITH_FINES), ("researcher", "out", (READER, "!=", "researcher"))),
    swap={"counter": ("pickup rule", (COUNTER, (PICKUP, "==", "locker"))), "researcher": ("reader rule", (RESEARCHER, (READER, "==", "adult"))),
          "weeks": ("loan-length cap", None), "renewals": ("renewal cap", None), "out": ("titles-out cap", None)},
    patterns={
        "add_rule": ("From next term, {must} where {sit}{unless}.", "The library adds a condition: {must} where {sit}{unless}.",
                     "Lending comes with a fresh condition. Where {sit}, {must}{unless}.",
                     "Staff should enforce this from today: {must} where {sit}{unless}."),
        "delete_rule": ("{Ref} is retired.", "The library does away with {ref}.", "{Ref} comes off the books.",
                        "The library has decided to live without {ref}."),
        "add_exception": ("{Ref} is set aside where {sit}.", "Where {sit}, the library does not insist on {ref} from today.",
                          "The library makes room for an exemption: {ref} is not enforced where {sit}."),
        "may": ("{May} where {sit}.", "Where {sit}, {may}."),
        "remove_exception": ("The library cancels the exemption for {noun} under {ref}.", "Under {ref}, {noun} are no longer exempt.",
                             "{Noun} get no more special treatment under {ref}."),
        "change_exception_number": ("Under {ref}, the exemption shifts from {noun} to {noun2}.",
                                    "The library redraws the exemption under {ref}: it was for {noun} and is now for {noun2}."),
        "exception_to_exception": ("The exemption for {noun} under {ref} lapses where {sit}.",
                                   "Where {sit}, {noun} get no exemption under {ref} from today.",
                                   "The library honors the exemption for {noun} under {ref} less widely: not where {sit}."),
        "replace_exception": ("Under {ref}, {noun} hand their exemption over to {noun2}.",
                              "The library trades the exemption for {noun} under {ref} for one covering {noun2}."),
        "linked_rule_exception": ("{Ref} is set aside where {sit}, while {ref2} holds as before.",
                                  "Where {sit}, the library does not insist on {ref} from today, but still insists on {ref2}."),
        "linked_may": ("{May} where {sit}, while {ref2} holds as before.",),
        "overlap_relaxation": ("Where {sit}, {ref} is set aside for {freed_only}.", "Where {sit}, {ref} shrinks to cover just {kept_all}.",
                               "The library sets aside {ref} for {freed_only} where {sit}."),
        "cross_cutting_extension": ("{Y} take on all the rules written for {x}.",
                                    "Whatever the library requires for {x}, it requires for {y} too from today.",
                                    "All rules for {x} are widened to take in {y}.", "The library puts {y} under each rule it has for {x}."),
        "loosen_and_tighten": ("{Max} climbs from {A} to {B}, but drops to {C} where {sit}.",
                               "The library stretches {max} from {A} to {B} and shortens it to {C} where {sit}."),
        "tighten_except": ("{Max} drops from {A} to {B}, though it holds at {A} where {sit}.",
                           "The library shortens {max} from {A} to {B} but leaves {A} in place where {sit}."),
        "shared_exemption": ("Where {sit}, the library enforces neither {ref} nor {ref2} from today.",
                             "{Ref} is set aside where {sit}, and so is {ref2}."),
        "priority_swap": ("An item that is both {x_is} and {y_is} comes under {ref_y} from today, not under {ref_x}.",
                          "{Ref_y} now outranks {ref_x} for an item that is both {x_is} and {y_is}.",
                          "Where an item is both {x_is} and {y_is}, the library switches from {ref_x} to {ref_y}."),
        "hazard_overrides_exemption": ("From today, the exemption for {noun} under {ref} leaves out {strict_all}.",
                                       "{Strict_all}, forfeit the exemption for {noun} under {ref}, while other {lax} retain it."),
    },
    easy_patterns={
        "remove_exception": ("From today, {ref} holds even where {case}.",),
        "hazard_overrides_exemption": ("From today, {ref} holds for {strict} even where {case}.",),
        "exception_to_exception": ("From today, {ref} holds where {both} as well.",),
    },
    unchanged_patterns=("{Must} where {sit}.", "Where {sit}, {must}."),
    plain={
        "subject": {"weeks": "{C} go out for {n} weeks at most", "renewals": "{C} can be renewed at most {n} times",
                    "room": "{C} cannot leave the reading room"},
        "required": {"deposit": "A deposit is compulsory for {c}", "counter": "Pickup at the counter is compulsory for {c}"},
        "person": {"fines": "Borrowers must clear their fines before taking out {who}",
                   "out": "Borrowers must keep to {n} titles on loan when they take out {who}"},
        "leading": {"researcher": "{c} are for researchers only", "weeks": "{c} go out for {n} weeks at most"},
    },
    plain_slots=(("subject", "weeks", 3, 0), ("subject", "renewals", 4, 1), ("subject", "room", 5, 0),
                 ("required", "deposit", 6, 0), ("required", "counter", 3, 1),
                 ("person", "fines", 4, 0), ("person", "out", 5, 1),
                 ("leading", "researcher", 6, 0), ("leading", "weeks", 3, 1),
                 ("must_first", "deposit", 4, 0), ("must_first", "counter", 5, 0), ("must_first", "hold", 6, 0),
                 ("case_first", "room", 3, 0), ("case_first", "fines", 4, 0), ("case_first", "researcher", 5, 0)),
    weaker=("weaker_pickup", "counter", "no_mail"),
    one_of="one_item_kind",
)
