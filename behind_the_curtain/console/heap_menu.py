"""
heap_menu.py - Console menu and self-checks for dsa/heap.py.
Game role: leads ranked by urgency (5 = most urgent).
"""

from dsa.heap import Heap, PriorityQueue
from console.helpers import print_title, ask, ask_int, show_cost, tree_picture


class HeapSpot:
    """A throw-away node, so tree_picture can draw the heap's Array as a tree."""

    def __init__(self, text):
        self.text = text
        self.left = None
        self.right = None


def spot_label(spot):
    return spot.text


def heap_as_tree(leads):
    """Link up the heap's positions: the children of i are 2i+1 and 2i+2."""
    spots = []
    for item in leads:
        spots.append(HeapSpot(str(item.priority)))
    for i in range(len(spots)):
        if 2 * i + 1 < len(spots):
            spots[i].left = spots[2 * i + 1]
        if 2 * i + 2 < len(spots):
            spots[i].right = spots[2 * i + 2]
    if len(spots) == 0:
        return None
    return spots[0]


def make_leads():
    leads = PriorityQueue(highest_first=True)
    leads.push("Check Victor's alibi", 4)
    leads.push("Test the wine glass", 2)
    leads.push("Ask the guard about 9 pm", 3)
    leads.push("Search the cellar", 5)
    leads.push("Call the insurer", 1)
    return leads


def run_menu():
    leads = make_leads()
    while True:
        print_title("PRIORITY QUEUE (max-heap)  |  leads ranked by urgency, 5 = most urgent")
        print("  heap Array : " + str(leads))
        print("  the same heap drawn as a tree (urgency numbers):")
        print(tree_picture(heap_as_tree(leads), spot_label))
        print(f"  size={len(leads)}")
        print("  1 add a lead   2 take the most urgent lead   3 peek   0 back")
        choice = ask("Choose")
        if choice == "0":
            return
        leads.counter.reset()
        try:
            if choice == "1":
                name = ask("Lead")
                leads.push(name, ask_int("Urgency (1-5)"))
            elif choice == "2":
                print("  investigate now: " + str(leads.pop()))
            elif choice == "3":
                print(f"  most urgent: {leads.peek()} (urgency {leads.peek_priority()})")
            else:
                print("  Unknown choice.")
                continue
        except IndexError as error:
            print("  Error: " + str(error))
            continue
        show_cost(leads.counter)


# ======================================================================
#  Self-checks
# ======================================================================

def heap_rule_holds(heap):
    """True if every parent belongs above its children."""
    items = []
    for item in heap:
        items.append(item)
    for child in range(1, len(items)):
        parent = (child - 1) // 2
        if heap.max_heap and items[parent] < items[child]:
            return False
        if not heap.max_heap and items[parent] > items[child]:
            return False
    return True


def run_checks(report):
    report.section("Heap and priority queue")
    smallest_first = Heap()
    for n in (5, 3, 8, 1, 9, 2):
        smallest_first.push(n)
    report.check("min-heap keeps the smallest item on top", smallest_first.peek() == 1)
    report.check("heap rule: every parent <= its children", heap_rule_holds(smallest_first))
    order = ""
    while not smallest_first.is_empty():
        order += str(smallest_first.pop()) + " "
    report.check("popping a min-heap gives the items in sorted order", order == "1 2 3 5 8 9 ")
    report.check_raises("pop on an empty heap raises IndexError", smallest_first.pop)

    biggest_first = Heap(max_heap=True)
    for n in (5, 3, 8, 1, 9, 2):
        biggest_first.push(n)
    report.check("max-heap rule holds", heap_rule_holds(biggest_first))
    report.check("max-heap gives the biggest first",
                 biggest_first.pop() == 9 and biggest_first.pop() == 8)

    leads = make_leads()
    report.check("priority queue: urgency 5 comes out first", leads.pop() == "Search the cellar")
    report.check("then urgency 4, then 3", leads.pop() == "Check Victor's alibi"
                 and leads.pop() == "Ask the guard about 9 pm")
    lowest = PriorityQueue()
    lowest.push("later", 7)
    lowest.push("first", 1)
    lowest.push("middle", 4)
    report.check("default priority queue: lowest number first",
                 lowest.pop() == "first" and lowest.peek_priority() == 4)

    big = Heap()
    for n in range(1023, 0, -1):        # 1023 items fill 10 levels exactly
        big.push(n)
    big.counter.reset()
    big.push(0)                         # rises from level 11 to the top
    report.check("push into 1023 items costs 10 comparisons (O(log n))",
                 big.counter.comparisons == 10)
    big.counter.reset()
    big.pop()
    report.check("pop from 1024 items costs at most 2 comparisons per level (O(log n))",
                 big.counter.comparisons <= 20)
