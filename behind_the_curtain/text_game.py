"""
text_game.py - Play the cases in the terminal (Phase 3: the working game loop).

This file only asks questions and prints answers. Every rule lives in game/,
so the Pygame screens (Phase 4) will reuse exactly the same code.

Run it from the project folder:
    python text_game.py
"""

import os
import textwrap

from dsa.counter import StepCounter
from game.accusation import Accusation, slot_names
from game.case_manager import CaseManager
from game.investigation import Investigation
from console.helpers import print_title, ask, ask_int, pause

CASES_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cases")


def say(text, indent="  "):
    """Print a long text wrapped to the screen width."""
    print(textwrap.fill(str(text), width=76, initial_indent=indent,
                        subsequent_indent=indent))


def bullet(text, mark="-"):
    """Print a wrapped line that starts with a mark; later lines line up
    under the text, not under the mark."""
    print(textwrap.fill(str(text), width=76, initial_indent="  " + mark + " ",
                        subsequent_indent="  " + " " * (len(mark) + 1)))


def show_new_evidence(investigation):
    """Announce the clues the last action found."""
    for evidence in investigation.just_found:
        print(f"  ** NEW EVIDENCE: {evidence.evidence_id} {evidence.name} **")


# ======================================================================
#  Case select and briefing
# ======================================================================

def choose_case(manager):
    while True:
        print_title("CASE SELECT")
        for position in range(manager.count()):
            entry = manager.get(position)
            status = "locked"
            if entry.solved:
                status = "SOLVED"
            elif entry.unlocked:
                status = "open"
            print(f"  {position + 1}  {entry.case.title:<34} [{status}]")
            if entry.unlocked:
                say(entry.case.tagline, "       ")
        print("  0  Quit")
        choice = ask_int("Choose a case")
        if choice == 0:
            return None
        if choice < 1 or choice > manager.count():
            print("  No such case.")
        elif not manager.get(choice - 1).unlocked:
            print("  That case is locked. Solve the case before it first.")
        else:
            return manager.get(choice - 1)


def show_briefing(case):
    print_title(f"CASE {case.number}: {case.title.upper()}")
    print(f"  {case.location}  |  {case.date}")
    print()
    for paragraph in case.briefing:
        say(paragraph)
        print()
    say("OBJECTIVE: " + case.objective)
    pause()


# ======================================================================
#  Hub
# ======================================================================

def hub_choice(investigation):
    case = investigation.case
    cleared = 0
    for suspect in case.suspects:
        if investigation.is_cleared(suspect.suspect_id):
            cleared += 1
    print_title(f"INVESTIGATION HUB  |  {case.title}")
    print(f"  Evidence {investigation.inventory.count()} of {case.evidence.count()}"
          f"   |   Leads on desk {len(investigation.leads.desk)}"
          f" ({investigation.leads.waiting_count()} waiting)"
          f"   |   Tries left {investigation.tries_left()}")
    print(f"  1  Suspects ({case.suspects.count()}, {cleared} cleared)")
    print("  2  Evidence (inventory, clue viewer, photo carousel)")
    print("  3  Records computer (Search Lab)")
    print("  4  Lead desk")
    print("  5  Notebook")
    print("  6  Investigation trail")
    print("  7  Accuse a suspect")
    print("  0  Leave the case")
    return ask("Choose")


def play_case(entry, manager):
    investigation = Investigation(entry.case)
    show_briefing(entry.case)
    while not investigation.is_over():
        choice = hub_choice(investigation)
        if choice == "1":
            suspects_panel(investigation)
        elif choice == "2":
            evidence_panel(investigation)
        elif choice == "3":
            search_lab(investigation)
        elif choice == "4":
            lead_desk(investigation)
        elif choice == "5":
            notebook(investigation)
        elif choice == "6":
            show_trail(investigation)
        elif choice == "7":
            accuse(investigation)
        elif choice == "0":
            return
        else:
            print("  Unknown choice.")
    show_result(investigation, entry, manager)


# ======================================================================
#  Suspects
# ======================================================================

def suspects_panel(investigation):
    case = investigation.case
    while True:
        print_title("SUSPECTS")
        number = 0
        for suspect in case.suspects:
            number += 1
            mark = ""
            if investigation.is_cleared(suspect.suspect_id):
                mark = "  [CLEARED]"
            print(f"  {number}  {suspect.name:<14} {suspect.role}{mark}")
        print("  0  Back")
        choice = ask_int("Read whose file")
        if choice == 0:
            return
        if choice < 1 or choice > case.suspects.count():
            print("  No such suspect.")
            continue
        suspect = case.suspects.in_order.get(choice - 1)
        print_title(f"{suspect.name.upper()}, {suspect.age}  |  {suspect.role}")
        say(suspect.profile)
        say("Background: " + suspect.background)
        say("Statement: \"" + suspect.statement + "\"")
        say("Why suspected: " + suspect.why_suspected)
        if investigation.is_cleared(suspect.suspect_id):
            say("CLEARED: " + suspect.cleared_reason)
        pause()


# ======================================================================
#  Evidence
# ======================================================================

def show_evidence(evidence):
    print(f"  {evidence.evidence_id}  {evidence.name}  [{evidence.kind}]")
    say(evidence.description, "      ")


def evidence_panel(investigation):
    inventory = investigation.inventory
    while True:
        print_title(f"EVIDENCE  |  {inventory.count()} found")
        for evidence in inventory:
            print(f"  {evidence.evidence_id:<4} {evidence.name}")
        print("  1  Read every clue")
        print("  2  Clue viewer: one at a time, next / back (doubly linked list)")
        print("  3  Photo carousel: wraps round (circular linked list)")
        print("  0  Back")
        choice = ask("Choose")
        if choice == "0":
            return
        if choice == "1":
            for evidence in inventory:
                show_evidence(evidence)
            pause()
        elif choice == "2":
            clue_viewer(inventory)
        elif choice == "3":
            photo_carousel(inventory)
        else:
            print("  Unknown choice.")


def clue_viewer(inventory):
    node = inventory.viewer.head
    while node is not None:
        print()
        show_evidence(node.value)
        choice = ask("n next, b back, 0 done").lower()
        if choice == "n":
            if node.next is None:
                print("  That was the last clue.")
            else:
                node = node.next
        elif choice == "b":
            if node.prev is None:
                print("  That was the first clue.")
            else:
                node = node.prev
        elif choice == "0":
            return


def photo_carousel(inventory):
    photos = inventory.photos
    if photos.is_empty():
        print("  No photos yet.")
        return
    while True:
        evidence = photos.current()
        print()
        print(f"  [photo {evidence.photo}]")
        show_evidence(evidence)
        choice = ask("n next photo, b previous photo, 0 done").lower()
        if choice == "n":
            photos.rotate()
        elif choice == "b":
            photos.rotate_back()
        elif choice == "0":
            return


# ======================================================================
#  Search Lab
# ======================================================================

def search_lab(investigation):
    computer = investigation.case.records
    while True:
        print_title(f"RECORDS COMPUTER (SEARCH LAB)  |  {computer.count()} records")
        print("  1  Search by name (linear AND binary, side by side)")
        print("  2  Look up a record number (index trees)")
        print("  0  Back")
        choice = ask("Choose")
        if choice == "0":
            return
        if choice == "1":
            name = ask("Name to search for")
            linear = StepCounter()
            binary = StepCounter()
            computer.search_by_name(name, False, linear)     # measure linear search
            records = investigation.search_records(name, True, binary)
            print(f"  linear search: {linear.comparisons} comparisons  |  "
                  f"binary search: {binary.comparisons} comparisons")
            if records.size == 0:
                print("  No records found. Check the spelling.")
            for record in records:
                print(f"  #{record.number}  {record.subject} - {record.kind}")
                say(record.text, "      ")
            show_new_evidence(investigation)
            pause()
        elif choice == "2":
            number = ask_int("Record number")
            computer.plain_index.counter.reset()
            computer.balanced_index.counter.reset()
            computer.look_up(number, False)                    # measure the plain BST
            record = investigation.look_up_record(number, True)
            print(f"  plain BST: {computer.plain_index.counter.comparisons} comparisons "
                  f"(height {computer.plain_index.height()})  |  "
                  f"AVL tree: {computer.balanced_index.counter.comparisons} comparisons "
                  f"(height {computer.balanced_index.height()})")
            if record is None:
                print("  No record with that number.")
            else:
                print(f"  #{record.number}  {record.subject} - {record.kind}")
                say(record.text, "      ")
            show_new_evidence(investigation)
            pause()
        else:
            print("  Unknown choice.")


# ======================================================================
#  Lead desk, notebook, trail
# ======================================================================

def lead_desk(investigation):
    leads = investigation.leads
    while True:
        print_title("LEAD DESK  |  3 folders fit on the desk")
        if leads.desk.is_empty():
            print("  The desk is empty.")
        number = 0
        for lead in leads.desk:
            number += 1
            print(f"  folder {number}: {lead}")
        print(f"  waiting: {len(leads.urgent)} urgent, {len(leads.routine)} routine")
        print("  1  Follow the lead in folder 1")
        print("  0  Back")
        choice = ask("Choose")
        if choice == "0":
            return
        if choice != "1":
            print("  Unknown choice.")
            continue
        lead = investigation.follow_next_lead()
        if lead is None:
            print("  No leads left to follow.")
            continue
        print(f"  LEAD: {lead.title}")
        say(lead.text, "      ")
        if lead.note != "":
            say("Note: " + lead.note, "      ")
        show_new_evidence(investigation)
        pause()


def notebook(investigation):
    book = investigation.notebook
    while True:
        print_title(f"NOTEBOOK  |  {len(book)} notes, newest first")
        for note in book:
            bullet(note)
        print("  1  Write a note   2  Tear out the newest   3  Tear out the oldest   0  Back")
        choice = ask("Choose")
        if choice == "0":
            return
        if choice == "1":
            investigation.add_note(ask("Your note"))
        elif choice in ("2", "3") and book.is_empty():
            print("  The notebook is empty.")
        elif choice == "2":
            book.remove_front()
        elif choice == "3":
            book.remove_back()
        else:
            print("  Unknown choice.")


def show_trail(investigation):
    print_title(f"INVESTIGATION TRAIL  |  {investigation.actions} actions")
    step = 0
    for line in investigation.trail:
        step += 1
        bullet(line, f"{step:>3}.")
    pause()


# ======================================================================
#  Accusation
# ======================================================================

def describe(investigation, accusation):
    case = investigation.case
    suspect = case.suspects.get(accusation.suspect_id)
    name = "(none)"
    if suspect is not None:
        name = suspect.name
    print(f"  Suspect     : {name}")
    for slot in slot_names():
        evidence = investigation.inventory.get(accusation.get(slot))
        text = "(empty)"
        if evidence is not None:
            text = str(evidence)
        print(f"  {slot.capitalize():<12}: {text}")


def pick_suspect(investigation, accusation):
    number = 0
    for suspect in investigation.case.suspects:
        number += 1
        mark = ""
        if investigation.is_cleared(suspect.suspect_id):
            mark = "  [cleared]"
        print(f"  {number}  {suspect.name}{mark}")
    choice = ask_int("Accuse who (0 = nobody)")
    if 1 <= choice <= investigation.case.suspects.count():
        accusation.choose_suspect(investigation.case.suspects.in_order.get(choice - 1).suspect_id)
    elif choice == 0:
        accusation.choose_suspect(None)


def pick_evidence(investigation, accusation, slot):
    inventory = investigation.inventory
    for number in range(inventory.count()):
        print(f"  {number + 1:>2}  {inventory.items.get(number)}")
    choice = ask_int(f"Clue for the {slot} (0 = empty the slot)")
    if 1 <= choice <= inventory.count():
        accusation.attach(slot, inventory.items.get(choice - 1).evidence_id)
    elif choice == 0:
        accusation.attach(slot, None)


def accuse(investigation):
    accusation = Accusation()
    while True:
        print_title(f"ACCUSATION  |  {investigation.tries_left()} tries left")
        describe(investigation, accusation)
        print("  1 suspect   2 motive   3 means   4 opportunity")
        print("  u undo   c clear   a MAKE THE ACCUSATION   0 back")
        choice = ask("Choose").lower()
        if choice == "0":
            return
        if choice == "1":
            pick_suspect(investigation, accusation)
        elif choice in ("2", "3", "4"):
            pick_evidence(investigation, accusation, slot_names().get(int(choice) - 2))
        elif choice == "u":
            if not accusation.undo():
                print("  Nothing to undo.")
        elif choice == "c":
            accusation.clear()
        elif choice == "a":
            verdict = investigation.accuse(accusation)
            print()
            print("  " + verdict.headline.upper())
            for line in verdict.lines:
                say(line)
            if verdict.outcome != "rejected":
                if verdict.costs_try:
                    print(f"  Tries left: {verdict.tries_left}")
                pause()
                return
        else:
            print("  Unknown choice.")


# ======================================================================
#  Result
# ======================================================================

def show_result(investigation, entry, manager):
    case = investigation.case
    if investigation.rules.failed:
        print_title("CASE FAILED")
        say("You ran out of tries and the thief walked free. Choose the case "
            "again from case select to start a fresh investigation.")
        pause()
        return
    print_title(f"CASE SOLVED  |  {case.title}")
    say(case.solution.summary)
    print()
    print("  How it happened (press Enter for each step):")
    for step in case.solution.steps:
        bullet(step, ">")
        input()
    print("  Why the others were innocent:")
    for suspect in case.suspects:
        if suspect.suspect_id != case.solution.culprit:
            bullet(f"{suspect.name}: {suspect.cleared_reason}")
    print()
    print(f"  Clues found: {investigation.inventory.count()} of {case.evidence.count()}"
          f"   Actions: {investigation.actions}"
          f"   Tries used: {case.tries_allowed() - investigation.tries_left()}")
    unlocked = manager.mark_solved(case.case_id)
    if unlocked is not None:
        print(f"  NEW CASE UNLOCKED: {unlocked.case.title}")
    pause()


def main():
    manager = CaseManager(CASES_FOLDER)
    for message in manager.errors:
        print("  Problem with a case file: " + message)
    if manager.count() == 0:
        print("  No cases to play.")
        return
    while True:
        entry = choose_case(manager)
        if entry is None:
            print("  Case closed. Goodbye!")
            return
        play_case(entry, manager)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):     # Ctrl+C or end of input
        print()
        print("  Game closed.")
