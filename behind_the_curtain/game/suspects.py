"""
suspects.py - The people under suspicion.

Suspect      one person's profile card, read from the case file
SuspectList  every suspect in a case:
               in_order  an Array, in the case file's order (the suspects panel)
               by_id     a HashTable, to find a suspect by ID in O(1)
                         (e.g. "S2" -> Victor Hale)

Whether a suspect has been CLEARED belongs to one play-through, so that is
kept by AccusationRules (accusation.py), not here.
"""

from dsa.array import Array
from dsa.hash_table import HashTable


class Suspect:
    def __init__(self, suspect_id, name):
        self.suspect_id = suspect_id
        self.name = name
        self.age = 0
        self.role = ""            # e.g. "Head curator"
        self.photo = ""           # image file inside assets/
        self.profile = ""         # who they are, in a sentence
        self.background = ""
        self.statement = ""       # what they told the police
        self.why_suspected = ""   # the reason they look guilty
        self.cleared_reason = ""  # why they are innocent (empty for the culprit)

    def __str__(self):
        return self.name


class SuspectList:
    def __init__(self):
        self.in_order = Array()
        self.by_id = HashTable()

    def add(self, suspect):
        """Add a suspect. Returns False if their ID is already taken."""
        if self.by_id.contains(suspect.suspect_id):
            return False
        self.in_order.append(suspect)
        self.by_id.put(suspect.suspect_id, suspect)
        return True

    def get(self, suspect_id):
        """The suspect with this ID, or None. O(1) thanks to the hash table."""
        return self.by_id.get(suspect_id)

    def count(self):
        return self.in_order.size

    def __iter__(self):
        """Loop over the suspects in the case file's order."""
        for suspect in self.in_order:
            yield suspect
