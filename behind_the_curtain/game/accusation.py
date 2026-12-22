"""
accusation.py - Building an accusation and judging it by the game's rules.

The rules (from the project proposal)
  * You get (number of suspects - 2) tries: 3 tries for 5 suspects.
  * An accusation names a suspect and attaches three clues: one for the
    MOTIVE (why), one for the MEANS (how) and one for the OPPORTUNITY (when
    and where). If nothing is attached, or a slot is still empty, it is
    thrown out and costs no try.
  * Accusing an innocent suspect costs a try and clears them, with the
    reason they are innocent.
  * Strict checking: the right suspect with the wrong evidence also costs a
    try. They are NOT cleared, but you are told which parts did not hold up.
  * The right suspect with a correct motive, means and opportunity solves
    the case.

Accusation       the accusation being built; every change is saved on a
                 Stack first, so undo() can step back
Solution         the correct answer, read from the case file
Verdict          what happened when an accusation was made
AccusationRules  tries left, cleared suspects (HashTable) and the history of
                 accusations made (a Stack: the latest is on top)
"""

from dsa.array import Array
from dsa.hash_table import HashTable
from dsa.stack_queue import Stack

MOTIVE = "motive"
MEANS = "means"
OPPORTUNITY = "opportunity"


def slot_names():
    """The three evidence slots, in order, as an Array."""
    names = Array(3)
    names.append(MOTIVE)
    names.append(MEANS)
    names.append(OPPORTUNITY)
    return names


# ======================================================================
#  The accusation being built
# ======================================================================

class Accusation:
    def __init__(self):
        self.suspect_id = None
        self.motive = None          # evidence IDs, or None while a slot is empty
        self.means = None
        self.opportunity = None
        self.earlier = Stack()      # earlier versions, for undo

    def get(self, slot):
        """The evidence ID in a slot (None if empty)."""
        if slot == MOTIVE:
            return self.motive
        if slot == MEANS:
            return self.means
        if slot == OPPORTUNITY:
            return self.opportunity
        raise ValueError("unknown slot: " + str(slot))

    def choose_suspect(self, suspect_id):
        self._save()
        self.suspect_id = suspect_id

    def attach(self, slot, evidence_id):
        """Put a clue in a slot (evidence_id None empties the slot)."""
        self._save()
        if slot == MOTIVE:
            self.motive = evidence_id
        elif slot == MEANS:
            self.means = evidence_id
        elif slot == OPPORTUNITY:
            self.opportunity = evidence_id
        else:
            raise ValueError("unknown slot: " + str(slot))

    def clear(self):
        self._save()
        self.suspect_id = None
        self.motive = None
        self.means = None
        self.opportunity = None

    def can_undo(self):
        return not self.earlier.is_empty()

    def undo(self):
        """Go back to the version before the last change. False if there is none."""
        if self.earlier.is_empty():
            return False
        before = self.earlier.pop()
        self.suspect_id = before.suspect_id
        self.motive = before.motive
        self.means = before.means
        self.opportunity = before.opportunity
        return True

    def missing_slots(self):
        """Names of the slots that are still empty, as an Array."""
        missing = Array(3)
        for slot in slot_names():
            if self.get(slot) is None:
                missing.append(slot)
        return missing

    def copy(self):
        """A copy of the suspect and the three slots (without the undo history)."""
        twin = Accusation()
        twin.suspect_id = self.suspect_id
        twin.motive = self.motive
        twin.means = self.means
        twin.opportunity = self.opportunity
        return twin

    def _save(self):
        self.earlier.push(self.copy())


# ======================================================================
#  The answer and the result
# ======================================================================

class Solution:
    def __init__(self, culprit):
        self.culprit = culprit      # suspect ID of the thief
        self.motive = Array()       # evidence IDs accepted for each slot
        self.means = Array()
        self.opportunity = Array()
        self.summary = ""
        self.steps = Array()        # the solution, replayed one step at a time

    def accepted_for(self, slot):
        if slot == MOTIVE:
            return self.motive
        if slot == MEANS:
            return self.means
        if slot == OPPORTUNITY:
            return self.opportunity
        raise ValueError("unknown slot: " + str(slot))

    def accepts(self, slot, evidence_id):
        return self.accepted_for(slot).contains(evidence_id)


class Verdict:
    def __init__(self, outcome, headline):
        self.outcome = outcome      # "rejected", "cleared", "not proven" or "solved"
        self.headline = headline
        self.lines = Array()        # more detail, one line each
        self.costs_try = False
        self.tries_left = 0
        self.case_failed = False    # True if this used up the last try
        self.accusation = None      # a copy of what was accused


# ======================================================================
#  The rules
# ======================================================================

class AccusationRules:
    def __init__(self, suspect_count):
        self.tries_left = suspect_count - 2
        if self.tries_left < 1:
            self.tries_left = 1
        self.cleared = HashTable()  # suspect ID -> the reason they were cleared
        self.history = Stack()      # Verdicts of real accusations, latest on top
        self.solved = False
        self.failed = False

    def is_cleared(self, suspect_id):
        return self.cleared.contains(suspect_id)

    def is_over(self):
        return self.solved or self.failed

    def judge(self, accusation, case, inventory):
        """Apply the rules to an accusation and return a Verdict."""
        problem = self._reason_to_throw_out(accusation, case, inventory)
        if problem is not None:
            verdict = Verdict("rejected", "Accusation thrown out - no try lost")
            verdict.lines.append(problem)
            verdict.tries_left = self.tries_left
            return verdict
        suspect = case.suspects.get(accusation.suspect_id)
        if suspect.suspect_id != case.solution.culprit:
            verdict = self._clear(suspect)
        else:
            verdict = self._check_evidence(suspect, accusation, case.solution)
        if verdict.costs_try:
            self.tries_left -= 1
            if self.tries_left == 0:
                self.failed = True
                verdict.case_failed = True
                verdict.lines.append("That was your last try. The thief got away.")
        verdict.tries_left = self.tries_left
        verdict.accusation = accusation.copy()
        self.history.push(verdict)
        return verdict

    def _reason_to_throw_out(self, accusation, case, inventory):
        """Why this accusation does not count (free of charge), or None."""
        if self.is_over():
            return "This case is already closed."
        if accusation.suspect_id is None:
            return "Choose a suspect to accuse."
        suspect = case.suspects.get(accusation.suspect_id)
        if suspect is None:
            return "There is no suspect with the ID " + str(accusation.suspect_id) + "."
        if self.is_cleared(suspect.suspect_id):
            return suspect.name + " has already been cleared."
        missing = accusation.missing_slots()
        if missing.size == 3:
            return "No evidence attached. Attach a motive, a means and an opportunity."
        if missing.size > 0:
            text = ""
            for slot in missing:
                if text != "":
                    text += " and "
                text += slot
            return "Still missing: " + text + "."
        for slot in slot_names():
            if not inventory.has(accusation.get(slot)):
                return "You have not found evidence " + str(accusation.get(slot)) + " yet."
        return None

    def _clear(self, suspect):
        """Wrong suspect: they are cleared, and it costs a try."""
        self.cleared.put(suspect.suspect_id, suspect.cleared_reason)
        verdict = Verdict("cleared", "Wrong suspect: " + suspect.name + " is innocent")
        verdict.lines.append(suspect.cleared_reason)
        verdict.costs_try = True
        return verdict

    def _check_evidence(self, suspect, accusation, solution):
        """Right suspect: every slot must hold evidence the solution accepts."""
        all_hold = True
        details = Array(3)
        for slot in slot_names():
            if solution.accepts(slot, accusation.get(slot)):
                details.append(slot.capitalize() + ": holds up.")
            else:
                details.append(slot.capitalize() + ": does NOT hold up.")
                all_hold = False
        if all_hold:
            self.solved = True
            verdict = Verdict("solved", "Case solved! " + suspect.name + " is the thief.")
            verdict.lines.append(solution.summary)
            return verdict
        verdict = Verdict("not proven", "Your case against " + suspect.name + " falls apart")
        for line in details:
            verdict.lines.append(line)
        verdict.costs_try = True
        return verdict
