"""
evidence.py - Clues: every clue in the case, and the ones the player has found.

Evidence           one clue, read from the case file
EvidenceCatalog    every clue in the case:
                     in_order  Array in the case file's order
                     by_id     HashTable, ID -> Evidence in O(1)
EvidenceInventory  the clues found so far in one play-through:
                     items   Array in the order they were found (the inventory)
                     found   HashTable, so "have we got E5?" is O(1)
                     viewer  DoublyLinkedList: clue navigation, next AND back
                     photos  CircularLinkedList: a photo carousel that wraps
                             round from the last photo to the first
"""

from dsa.array import Array
from dsa.hash_table import HashTable
from dsa.linked_lists import DoublyLinkedList, CircularLinkedList


class Evidence:
    def __init__(self, evidence_id, name):
        self.evidence_id = evidence_id
        self.name = name
        self.kind = ""            # e.g. "Photo", "Document", "Record"
        self.description = ""
        self.photo = ""           # image file inside assets/ ("" if none)
        self.starts_found = False # True for clues found at the crime scene

    def __str__(self):
        return self.evidence_id + " " + self.name


class EvidenceCatalog:
    def __init__(self):
        self.in_order = Array()
        self.by_id = HashTable()

    def add(self, evidence):
        """Add a clue. Returns False if its ID is already taken."""
        if self.by_id.contains(evidence.evidence_id):
            return False
        self.in_order.append(evidence)
        self.by_id.put(evidence.evidence_id, evidence)
        return True

    def get(self, evidence_id):
        return self.by_id.get(evidence_id)

    def contains(self, evidence_id):
        return self.by_id.contains(evidence_id)

    def count(self):
        return self.in_order.size

    def __iter__(self):
        for evidence in self.in_order:
            yield evidence


class EvidenceInventory:
    def __init__(self):
        self.items = Array()
        self.found = HashTable()
        self.viewer = DoublyLinkedList()
        self.photos = CircularLinkedList()

    def add(self, evidence):
        """Keep a newly found clue. Returns False if we already had it."""
        if self.found.contains(evidence.evidence_id):
            return False
        self.items.append(evidence)
        self.found.put(evidence.evidence_id, evidence)
        self.viewer.add_last(evidence)
        if evidence.photo != "":
            self.photos.add_last(evidence)
        return True

    def has(self, evidence_id):
        return self.found.contains(evidence_id)

    def get(self, evidence_id):
        """The found clue with this ID, or None if it has not been found."""
        return self.found.get(evidence_id)

    def count(self):
        return self.items.size

    def __iter__(self):
        """Loop over the found clues in the order they were found."""
        for evidence in self.items:
            yield evidence
