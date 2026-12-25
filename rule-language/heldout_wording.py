"""How a held-out domain is described: domain_lab_safety.py's Domain plus the words for whole sentences.

The training domain's sentence patterns are written inside generator.py. A held-out domain brings
its own patterns as well as its own words, so a model can't lean on either from training.
Patterns are plain strings with {slots}; generator_heldout.py lists the slots for each kind.
"""
from dataclasses import dataclass, field

from domain_lab_safety import Domain, Topic      # only the two empty containers, no lab-safety content
from generator import English

__all__ = ["HeldoutDomain", "HeldoutEnglish", "Topic"]


@dataclass(frozen=True)
class HeldoutDomain(Domain):
    facts_json: str = ""
    examples_file: str = ""
    prompt_wording: tuple = ()          # (lab-safety words in the prompt template, this domain's words)
    prefix: str = ""                    # task ids start with this
    thing: str = ""                     # what the subject categories describe: "the visitor"
    several: object = None              # function: (plural names, words after them) -> "contractors or journalists"
    not_also: str = ""                  # "{all} who are not also {others}" ({other}: the singular words)
    either_way: str = ""                # "{all}, including those who are also {others}"
    amount: dict = field(default_factory=dict)   # unit -> how a number is written with it
    patterns: dict = field(default_factory=dict)       # kind -> sentence patterns
    easy_patterns: dict = field(default_factory=dict)  # the same for the easy tasks, where they differ
    unchanged_patterns: tuple = ()      # for no-change tasks, and for the plain tasks that must look like them
    plain: dict = field(default_factory=dict)    # shape -> {topic: pattern}
    plain_slots: tuple = ()             # (shape, topic, number of rules, number of exemptions)
    weaker: tuple = ()                  # (form name, topic with the strong requirement, topic with the weak one)
    one_of: str = ""                    # name of the "said for one of two categories" no-change form


class HeldoutEnglish(English):
    """English, for things other than chemicals."""

    def clause(self, atom, also=False):
        if atom[0] in self.d.hazards:
            return f"{self.d.thing} is {'also ' if also else ''}{self.d.hazards[atom[0]][0]}"
        return super().clause(atom)

    def subject_clause(self, subj):
        if set(subj) == set(self.d.hazards):
            return f"{self.d.thing} is {self.d.all_hazards[0]}"
        words = [self.d.hazards[h][0] for h in subj]
        return f"{self.d.thing} is " + (words[0] if len(words) == 1 else " or ".join(words) + " (or both)")

    def chems(self, subj, ctx=()):
        tail = self.d.ctx_tail(ctx, bool(subj))
        if not subj:
            return self.d.several((), tail) if ctx else ""
        if set(subj) == set(self.d.hazards):
            return self.d.all_hazards[1] + tail
        return self.d.several([self.d.hazards[h][1] for h in subj], tail)

    def both(self, items):
        """'the visitor is a contractor and has a camera': the subject is said once if all share it."""
        lead = self.d.thing + " "
        if len(items) > 1 and all(x.startswith(lead) for x in items) and not any("(or both)" in x for x in items):
            items = [items[0]] + [x[len(lead):] for x in items[1:]]
        return super().both(items)

    def case(self, atoms, also=False):
        if len(atoms) > 1 and all(a[0] in self.d.hazards for a in atoms):
            return f"{self.d.thing} is both " + " and ".join(self.d.hazards[a[0]][0] for a in atoms)
        return self.both([self.clause(a, also) for a in atoms])

    def amount(self, topic, n):
        return self.d.amount[self.d.topics[topic].unit].format(n=n)
