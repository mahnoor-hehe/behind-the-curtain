"""
game - the rules and data of the detective game (no Pygame here either).

Phase 3 files
  case_loader.py    reads a case file (JSON) once into our own structures
  case_manager.py   finds every case file, keeps them in order, unlocks the next
  suspects.py       Suspect and SuspectList (Array + HashTable)
  evidence.py       Evidence, the case's EvidenceCatalog and the player's
                    EvidenceInventory (Array, HashTable, doubly linked list,
                    circular linked list)
  investigation.py  one play-through: records computer (Search Lab), lead desk,
                    notebook, trail of actions
  accusation.py     building an accusation and judging it by the rules

Screens (Phase 4) and the text game (text_game.py) only call these modules,
so the rules live in one place.
"""
