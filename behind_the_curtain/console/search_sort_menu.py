"""
search_sort_menu.py - Console menus and self-checks for dsa/searching.py
and dsa/sorting.py.
Game roles: the Search Lab's records computer and the Timeline Wall.
"""

import random

from dsa.array import Array
from dsa.counter import StepCounter
from dsa.searching import linear_search, binary_search, linear_search_all, binary_search_all
from dsa.sorting import merge_sort, run_sort, sort_names, is_sorted
from dsa.stack_queue import Queue
from console.helpers import print_title, ask, ask_int, show_cost


# ======================================================================
#  Searching - the records computer
# ======================================================================

NAMES = ("Victor Hale", "Ada Finch", "Otto Reed", "Clara Voss", "Leo Marsh",
         "Iris Kane", "Mara Quill", "Bruno Kale", "Nina Holt", "Felix Moor",
         "Greta Shaw", "Hugo Brandt", "Edith Crane", "Jonas Pike", "Dmitri Lowe")


def make_records():
    """The records computer's name index. It is kept sorted (with our merge
    sort) because binary search only works on sorted data."""
    records = Array(16)
    for name in NAMES:
        records.append(name)
    merge_sort(records)
    return records


def print_records(records):
    line = ""
    for i in range(records.size):
        line += f"{i:>3} {records.get(i):<13}"
        if i % 5 == 4:
            print(line)
            line = ""
    if line != "":
        print(line)


def describe_looks(records, events):
    """Turn the recorded search events into readable lines."""
    looks = 0
    while not events.is_empty():
        event = events.dequeue()
        if event.kind == "range":
            print(f"    searching positions {event.first} to {event.second}")
        elif event.kind == "check":
            looks += 1
            print(f"    look {looks}: position {event.first} = {records.get(event.first)}")


def search_once(records, name, use_binary):
    counter = StepCounter()
    events = Queue()
    if use_binary:
        print("  BINARY SEARCH (halve the range each look):")
        index = binary_search(records, name, counter=counter, events=events)
    else:
        print("  LINEAR SEARCH (one by one from the start):")
        index = linear_search(records, name, counter=counter, events=events)
    describe_looks(records, events)
    if index == -1:
        print("    result: not found")
    else:
        print(f"    result: found at position {index}")
    show_cost(counter)


def run_search_menu():
    records = make_records()
    while True:
        print_title("SEARCHING  |  records computer (15 names, sorted A-Z)")
        print_records(records)
        print("  1 linear search   2 binary search   3 both, side by side   0 back")
        choice = ask("Choose")
        if choice == "0":
            return
        if choice not in ("1", "2", "3"):
            print("  Unknown choice.")
            continue
        name = ask("Name to find (exactly as listed)")
        if choice == "1" or choice == "3":
            search_once(records, name, False)
        if choice == "2" or choice == "3":
            search_once(records, name, True)


# ======================================================================
#  Sorting - the Timeline Wall
# ======================================================================

class TimelineEvent:
    """One event on the wall. `minutes` (since midnight) is what we sort by."""

    def __init__(self, time_text, what):
        self.time_text = time_text
        self.minutes = int(time_text[0:2]) * 60 + int(time_text[3:5])
        self.what = what

    def __str__(self):
        return self.time_text + "  " + self.what


def event_minutes(event):
    """Key function: sort timeline events by their time."""
    return event.minutes


def make_wall():
    """The events in the jumbled order the player first sees them."""
    wall = Array(8)
    wall.append(TimelineEvent("21:40", "Clock in the study stops"))
    wall.append(TimelineEvent("20:15", "Guests arrive for the private viewing"))
    wall.append(TimelineEvent("22:05", "Guard finds the display case broken"))
    wall.append(TimelineEvent("21:10", "Clara leaves the dining room"))
    wall.append(TimelineEvent("20:50", "Lights flicker in the gallery"))
    wall.append(TimelineEvent("21:25", "Victor is seen near the cellar stairs"))
    wall.append(TimelineEvent("19:30", "Museum closes to the public"))
    wall.append(TimelineEvent("21:55", "Iris calls a taxi"))
    return wall


def print_wall(wall):
    for event in wall:
        print("    " + str(event))


def print_moves(events, how_many):
    """Show the first few recorded moves (a screen would animate these)."""
    total = len(events)
    text = ""
    shown = 0
    while not events.is_empty() and shown < how_many:
        text += str(events.dequeue()) + ", "
        shown += 1
    print(f"  {total} moves recorded for the animation. First {shown}:")
    print("    " + text + "...")


def race_on(original, key, label):
    """Sort a fresh copy of `original` with each algorithm; print the costs."""
    print()
    print("  " + label)
    print(f"  {'algorithm':<10} {'comparisons':>12} {'swaps':>8} {'steps':>8}")
    for name in sort_names():
        items = original.copy()
        counter = run_sort(name, items, key)
        print(f"  {name:<10} {counter.comparisons:>12} {counter.swaps:>8} {counter.steps:>8}")


def random_numbers(count):
    numbers = Array(count)
    generator = random.Random(count)            # same numbers every time
    for _ in range(count):
        numbers.append(generator.randint(1, 9999))
    return numbers


def run_sort_menu():
    while True:
        print_title("SORTING  |  timeline wall (sort the events by time)")
        print("  the wall as found:")
        print_wall(make_wall())
        print("  1 bubble   2 selection   3 insertion   4 merge   5 quick   6 heap")
        print("  7 race all six on the timeline   8 race all six on random numbers   0 back")
        choice = ask("Choose")
        if choice == "0":
            return
        if choice in ("1", "2", "3", "4", "5", "6"):
            name = sort_names().get(int(choice) - 1)
            wall = make_wall()
            events = Queue()
            counter = run_sort(name, wall, event_minutes, events)
            print(f"  after {name} sort:")
            print_wall(wall)
            show_cost(counter)
            print_moves(events, 10)
        elif choice == "7":
            race_on(make_wall(), event_minutes, "8 timeline events:")
        elif choice == "8":
            count = ask_int("How many numbers (up to 2000)")
            if count < 1 or count > 2000:
                print("  Please choose 1 to 2000.")
                continue
            race_on(random_numbers(count), None, f"{count} random numbers:")
        else:
            print("  Unknown choice.")


# ======================================================================
#  Self-checks
# ======================================================================

def run_checks(report):
    check_searching(report)
    check_sorting(report)


def check_searching(report):
    report.section("Searching")
    records = make_records()
    report.check("the records are sorted A-Z for binary search", is_sorted(records))
    counter = StepCounter()
    report.check("linear search finds a name",
                 linear_search(records, "Leo Marsh", counter=counter) == 10)
    report.check("linear search looked at 11 names to reach position 10",
                 counter.comparisons == 11)
    counter = StepCounter()
    report.check("binary search finds the same name",
                 binary_search(records, "Leo Marsh", counter=counter) == 10)
    report.check("binary search needed at most 4 looks for 15 names", counter.comparisons <= 4)
    report.check("both give -1 for a missing name",
                 linear_search(records, "Nobody") == -1
                 and binary_search(records, "Nobody") == -1)

    numbers = Array(1000)
    for n in range(0, 2000, 2):         # 1000 sorted even numbers
        numbers.append(n)
    counter = StepCounter()
    binary_search(numbers, 1998, counter=counter)
    report.check("binary search on 1000 items needs at most 10 looks (O(log n))",
                 counter.comparisons <= 10)
    counter = StepCounter()
    linear_search(numbers, 1998, counter=counter)
    report.check("linear search for the last of 1000 items needs 1000 looks (O(n))",
                 counter.comparisons == 1000)

    wall = make_wall()
    merge_sort(wall, key=event_minutes)
    report.check("searching with a key: find the event at 21:25",
                 binary_search(wall, 21 * 60 + 25, key=event_minutes) == 4)

    repeats = Array(10)
    for n in (1, 3, 3, 3, 4, 6, 7, 7, 8, 9):
        repeats.append(n)
    linear = StepCounter()
    binary = StepCounter()
    report.check("find-all searches return every match",
                 str(linear_search_all(repeats, 3, counter=linear)) == "[1, 2, 3]"
                 and str(binary_search_all(repeats, 3, counter=binary)) == "[1, 2, 3]")
    report.check("finding all matches: linear looks at all 10, binary far fewer",
                 linear.comparisons == 10 and binary.comparisons < 10)
    report.check("find-all gives an empty Array when nothing matches",
                 linear_search_all(repeats, 5).size == 0
                 and binary_search_all(repeats, 5).size == 0)


def check_sorting(report):
    report.section("Sorting")
    for name in sort_names():
        numbers = Array(10)
        for n in (5, -2, 9, 0, 5, 3, 12, -7, 1, 5):
            numbers.append(n)
        run_sort(name, numbers)
        report.check(f"{name} sort orders numbers with repeats and negatives",
                     str(numbers) == "[-7, -2, 0, 1, 3, 5, 5, 5, 9, 12]")

    for name in sort_names():
        wall = make_wall()
        run_sort(name, wall, event_minutes)
        report.check(f"{name} sort orders the timeline by time",
                     is_sorted(wall, event_minutes) and wall.get(0).time_text == "19:30")

    tied = Array(4)
    tied.append(TimelineEvent("21:00", "first"))
    tied.append(TimelineEvent("20:00", "early"))
    tied.append(TimelineEvent("21:00", "second"))
    tied.append(TimelineEvent("21:00", "third"))
    merge_sort(tied, key=event_minutes)
    report.check("merge sort is stable (equal times keep their order)",
                 tied.get(1).what == "first" and tied.get(2).what == "second"
                 and tied.get(3).what == "third")

    ordered = Array(100)
    for n in range(100):
        ordered.append(n)
    counter = run_sort("bubble", ordered)
    report.check("bubble sort on sorted data: 99 comparisons, 0 swaps (best case O(n))",
                 counter.comparisons == 99 and counter.swaps == 0)

    events = Queue()
    counter = run_sort("quick", make_wall(), event_minutes, events)
    report.check("every counted move is recorded for the animation",
                 len(events) == counter.comparisons + counter.swaps + counter.steps)

    empty = Array()
    run_sort("merge", empty)
    single = Array()
    single.append(42)
    run_sort("quick", single)
    report.check("empty and one-item Arrays are fine", empty.size == 0 and single.get(0) == 42)
    try:
        run_sort("magic", Array())
        report.check("an unknown sort name raises ValueError", False)
    except ValueError:
        report.check("an unknown sort name raises ValueError", True)
