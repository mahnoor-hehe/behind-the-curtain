"""
case_loader.py - Reads one case file (JSON) and turns it into a Case built
from our own data structures.

The json module gives back Python dicts and lists. We read them ONCE, copy
everything into our own classes (Array, HashTable, trees ...) and then let
the dicts go. The rest of the game never sees them.

A mistake in a case file raises CaseFileError with a clear message, e.g.
    case_01.json, lead 5: 'unlocked_by' names E99, but there is no evidence E99
The loader also checks the case can actually be solved with the tools the
game has (see findable_evidence).
"""

import json
import os

from dsa.array import Array
from dsa.hash_table import HashTable
from game.accusation import Solution, slot_names
from game.evidence import Evidence, EvidenceCatalog
from game.investigation import Record, Lead, RecordsComputer
from game.suspects import Suspect, SuspectList


class CaseFileError(Exception):
    """A case file is missing something, or points at something that does not exist."""


class Case:
    """Everything about one case. Built once; a play-through never changes it."""

    def __init__(self, source):
        self.source = source            # the file name, for error messages
        self.case_id = ""
        self.number = 0                 # order in the case select screen
        self.title = ""
        self.tagline = ""               # one-line summary for the case folder
        self.location = ""
        self.date = ""
        self.briefing = Array()         # paragraphs of the story
        self.objective = ""
        self.suspects = SuspectList()
        self.evidence = EvidenceCatalog()
        self.records = None             # a RecordsComputer
        self.leads = Array()
        self.leads_unlocked_by = HashTable()   # evidence ID -> Array of Leads it unlocks
        self.solution = None

    def tries_allowed(self):
        return self.suspects.count() - 2


# ======================================================================
#  Loading
# ======================================================================

def load_case(path):
    """Read one case file and return a Case. Raises CaseFileError."""
    name = os.path.basename(path)
    try:
        with open(path, encoding="utf-8") as file:
            raw = json.load(file)
    except OSError as error:
        raise CaseFileError(f"{name}: cannot open the file ({error})")
    except json.JSONDecodeError as error:
        raise CaseFileError(f"{name}: not valid JSON (line {error.lineno}: {error.msg})")
    return build_case(raw, name)


def build_case(raw, source):
    """Turn already-parsed JSON (dicts and lists) into a Case."""
    if not isinstance(raw, dict):
        raise CaseFileError(source + ": the file must hold one { ... } object")
    case = Case(source)
    case.case_id = need_text(raw, "id", source)
    case.number = need_number(raw, "number", source)
    case.title = need_text(raw, "title", source)
    case.tagline = need_text(raw, "tagline", source)
    case.objective = need_text(raw, "objective", source)
    case.location = optional_text(raw, "location")
    case.date = optional_text(raw, "date")
    for paragraph in need_list(raw, "briefing", source):
        case.briefing.append(str(paragraph))

    position = 0
    for item in need_list(raw, "suspects", source):
        position += 1
        suspect = read_suspect(item, f"{source}, suspect {position}")
        if not case.suspects.add(suspect):
            raise CaseFileError(f"{source}: two suspects share the ID {suspect.suspect_id}")

    position = 0
    for item in need_list(raw, "evidence", source):
        position += 1
        evidence = read_evidence(item, f"{source}, evidence {position}")
        if not case.evidence.add(evidence):
            raise CaseFileError(f"{source}: two clues share the ID {evidence.evidence_id}")

    records = Array()
    numbers_used = HashTable()
    position = 0
    for item in need_list(raw, "records", source):
        position += 1
        record = read_record(item, f"{source}, record {position}")
        if numbers_used.contains(record.number):
            raise CaseFileError(f"{source}: two records share the number {record.number}")
        numbers_used.put(record.number, True)
        records.append(record)
    case.records = RecordsComputer(records)

    lead_ids = HashTable()
    position = 0
    for item in need_list(raw, "leads", source):
        position += 1
        lead = read_lead(item, f"{source}, lead {position}")
        if lead_ids.contains(lead.lead_id):
            raise CaseFileError(f"{source}: two leads share the ID {lead.lead_id}")
        lead_ids.put(lead.lead_id, True)
        case.leads.append(lead)

    case.solution = read_solution(need(raw, "solution", source), source + ", solution")
    check_links(case)
    index_leads(case)
    check_solvable(case)
    return case


# ======================================================================
#  Reading each part
# ======================================================================

def read_suspect(item, where):
    suspect = Suspect(need_text(item, "id", where), need_text(item, "name", where))
    suspect.role = need_text(item, "role", where)
    suspect.statement = need_text(item, "statement", where)
    suspect.why_suspected = need_text(item, "why_suspected", where)
    suspect.age = optional_number(item, "age", where)
    suspect.photo = optional_text(item, "photo")
    suspect.profile = optional_text(item, "profile")
    suspect.background = optional_text(item, "background")
    suspect.cleared_reason = optional_text(item, "cleared_reason")
    return suspect


def read_evidence(item, where):
    evidence = Evidence(need_text(item, "id", where), need_text(item, "name", where))
    evidence.kind = need_text(item, "kind", where)
    evidence.description = need_text(item, "description", where)
    evidence.photo = optional_text(item, "photo")
    evidence.starts_found = item.get("start", False) is True
    return evidence


def read_record(item, where):
    record = Record(need_number(item, "number", where), need_text(item, "subject", where),
                    need_text(item, "kind", where), need_text(item, "text", where))
    reveals = optional_text(item, "reveals")
    if reveals != "":
        record.reveals = reveals
    return record


def read_lead(item, where):
    lead = Lead(need_text(item, "id", where), need_text(item, "title", where))
    lead.text = need_text(item, "text", where)
    lead.urgency = optional_number(item, "urgency", where)
    if lead.urgency < 0 or lead.urgency > 5:
        raise CaseFileError(where + ": 'urgency' must be from 0 to 5")
    unlocked_by = optional_text(item, "unlocked_by")
    if unlocked_by != "":
        lead.unlocked_by = unlocked_by
    for evidence_id in optional_list(item, "reveals", where):
        lead.reveals.append(str(evidence_id))
    lead.note = optional_text(item, "note")
    return lead


def read_solution(item, where):
    solution = Solution(need_text(item, "culprit", where))
    for slot in slot_names():
        accepted = solution.accepted_for(slot)
        for evidence_id in need_list(item, slot, where):
            accepted.append(str(evidence_id))
        if accepted.size == 0:
            raise CaseFileError(f"{where}: '{slot}' needs at least one evidence ID")
    solution.summary = optional_text(item, "summary")
    for step in optional_list(item, "steps", where):
        solution.steps.append(str(step))
    return solution


# ======================================================================
#  Checking the case makes sense
# ======================================================================

def check_links(case):
    """Every ID a case file mentions must exist."""
    source = case.source
    if case.suspects.count() < 3:
        raise CaseFileError(source + ": a case needs at least 3 suspects (tries = suspects - 2)")
    for record in case.records.in_order:
        must_be_evidence(case, record.reveals, f"{source}, record {record.number}: 'reveals'")
    for lead in case.leads:
        where = f"{source}, lead {lead.lead_id}"
        must_be_evidence(case, lead.unlocked_by, where + ": 'unlocked_by'")
        for evidence_id in lead.reveals:
            must_be_evidence(case, evidence_id, where + ": 'reveals'")
    solution = case.solution
    if case.suspects.get(solution.culprit) is None:
        raise CaseFileError(f"{source}, solution: there is no suspect {solution.culprit}")
    for slot in slot_names():
        for evidence_id in solution.accepted_for(slot):
            must_be_evidence(case, evidence_id, f"{source}, solution '{slot}'")
    for suspect in case.suspects:
        if suspect.suspect_id != solution.culprit and suspect.cleared_reason == "":
            raise CaseFileError(f"{source}, suspect {suspect.suspect_id}: an innocent "
                                f"suspect needs a 'cleared_reason'")


def must_be_evidence(case, evidence_id, where):
    if evidence_id is not None and not case.evidence.contains(evidence_id):
        raise CaseFileError(f"{where} names {evidence_id}, but there is no evidence {evidence_id}")


def index_leads(case):
    """Build the HashTable: evidence ID -> Array of the leads it unlocks."""
    for lead in case.leads:
        if lead.unlocked_by is not None:
            waiting = case.leads_unlocked_by.get(lead.unlocked_by)
            if waiting is None:
                waiting = Array()
                case.leads_unlocked_by.put(lead.unlocked_by, waiting)
            waiting.append(lead)


def findable_evidence(case):
    """Every evidence ID a player can reach with the records computer and
    the lead desk, as a HashTable (ID -> True). It starts from the
    crime-scene clues and every record, then keeps following the leads
    those unlock until nothing new turns up."""
    found = HashTable()
    for evidence in case.evidence:
        if evidence.starts_found:
            found.put(evidence.evidence_id, True)
    for record in case.records.in_order:
        if record.reveals is not None:
            found.put(record.reveals, True)
    followed = HashTable()
    changed = True
    while changed:
        changed = False
        for lead in case.leads:
            if followed.contains(lead.lead_id):
                continue
            if lead.unlocked_by is None or found.contains(lead.unlocked_by):
                followed.put(lead.lead_id, True)
                changed = True
                for evidence_id in lead.reveals:
                    found.put(evidence_id, True)
    return found


def check_solvable(case):
    """Each slot of the solution needs at least one clue a player can find."""
    found = findable_evidence(case)
    for slot in slot_names():
        reachable = False
        for evidence_id in case.solution.accepted_for(slot):
            if found.contains(evidence_id):
                reachable = True
        if not reachable:
            raise CaseFileError(f"{case.source}: this case cannot be solved - no clue for "
                                f"the {slot} can ever be found")


# ======================================================================
#  Field helpers: read a value or explain exactly what is wrong
# ======================================================================

def need(data, field, where):
    if not isinstance(data, dict):
        raise CaseFileError(where + ": expected a { ... } section")
    if field not in data:
        raise CaseFileError(where + ": missing '" + field + "'")
    return data[field]


def need_text(data, field, where):
    value = need(data, field, where)
    if not isinstance(value, str) or value.strip() == "":
        raise CaseFileError(where + ": '" + field + "' must be some text")
    return value.strip()


def need_number(data, field, where):
    value = need(data, field, where)
    if not isinstance(value, int) or isinstance(value, bool):
        raise CaseFileError(where + ": '" + field + "' must be a whole number")
    return value


def need_list(data, field, where):
    value = need(data, field, where)
    if not isinstance(value, list):
        raise CaseFileError(where + ": '" + field + "' must be a list [ ... ]")
    return value


def optional_text(data, field):
    value = data.get(field)
    if value is None:
        return ""
    return str(value).strip()


def optional_number(data, field, where):
    if data.get(field) is None:
        return 0
    return need_number(data, field, where)


def optional_list(data, field, where):
    if data.get(field) is None:
        return []
    return need_list(data, field, where)
