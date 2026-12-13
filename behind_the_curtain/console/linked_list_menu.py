"""
linked_list_menu.py - Console menus and self-checks for dsa/linked_lists.py.
Game roles: investigation trail (singly), clue navigation (doubly) and the
evidence photo carousel (circular).
"""

from dsa.linked_lists import SinglyLinkedList, DoublyLinkedList, CircularLinkedList
from console.helpers import print_title, ask, ask_int, show_cost, show_found


# ======================================================================
#  Singly linked list - investigation trail
# ======================================================================

def run_singly_menu():
    trail = SinglyLinkedList()
    trail.add_last("Foyer")
    trail.add_last("Library")
    trail.add_last("East gallery")
    while True:
        print_title("SINGLY LINKED LIST  |  investigation trail")
        print("  trail : " + str(trail))
        print(f"  size={trail.size}")
        print("  1 add first   2 add last       3 insert at   4 remove first   5 remove last")
        print("  6 remove at   7 remove value   8 find        9 get           10 reverse")
        print("  0 back")
        choice = ask("Choose")
        if choice == "0":
            return
        trail.counter.reset()
        try:
            if choice == "1":
                trail.add_first(ask("Place"))
            elif choice == "2":
                trail.add_last(ask("Place"))
            elif choice == "3":
                index = ask_int("Index")
                trail.insert_at(index, ask("Place"))
            elif choice == "4":
                print("  removed: " + str(trail.remove_first()))
            elif choice == "5":
                print("  removed: " + str(trail.remove_last()))
            elif choice == "6":
                print("  removed: " + str(trail.remove_at(ask_int("Index"))))
            elif choice == "7":
                if not trail.remove(ask("Place to remove")):
                    print("  not found")
            elif choice == "8":
                show_found(trail.index_of(ask("Place to find")))
            elif choice == "9":
                print("  value: " + str(trail.get(ask_int("Index"))))
            elif choice == "10":
                trail.reverse()
            else:
                print("  Unknown choice.")
                continue
        except IndexError as error:
            print("  Error: " + str(error))
            continue
        show_cost(trail.counter)


# ======================================================================
#  Doubly linked list - clue navigation
# ======================================================================

def backward_text(clues):
    """The list printed from tail to head, using the prev links."""
    text = ""
    for value in clues.backward():
        if text != "":
            text += " <-> "
        text += str(value)
    if text == "":
        return "(empty)"
    return text


def run_doubly_menu():
    clues = DoublyLinkedList()
    clues.add_last("Torn ticket")
    clues.add_last("Muddy boot print")
    clues.add_last("Broken watch")
    viewing = clues.head        # the node on screen; we move it with next/prev
    while True:
        print_title("DOUBLY LINKED LIST  |  clue navigation")
        print("  forward  : " + str(clues))
        print("  backward : " + backward_text(clues))
        if viewing is None:
            print("  viewing  : (nothing)")
        else:
            print("  viewing  : " + str(viewing.value))
        print(f"  size={clues.size}")
        print("  n next clue    p previous clue    x remove the viewed clue (O(1))")
        print("  1 add first   2 add last       3 insert at   4 remove first   5 remove last")
        print("  6 remove at   7 remove value   8 find        9 get            0 back")
        choice = ask("Choose").lower()
        if choice == "0":
            return
        clues.counter.reset()
        try:
            if choice == "n":
                if viewing is not None and viewing.next is not None:
                    viewing = viewing.next
                    clues.counter.steps += 1
                else:
                    print("  This is the last clue.")
            elif choice == "p":
                if viewing is not None and viewing.prev is not None:
                    viewing = viewing.prev
                    clues.counter.steps += 1
                else:
                    print("  This is the first clue.")
            elif choice == "x":
                if viewing is None:
                    print("  Nothing to remove.")
                else:
                    neighbour = viewing.next
                    if neighbour is None:
                        neighbour = viewing.prev
                    print("  removed: " + str(clues.remove_node(viewing)))
                    viewing = neighbour
            elif choice == "1":
                clues.add_first(ask("Clue"))
            elif choice == "2":
                clues.add_last(ask("Clue"))
            elif choice == "3":
                index = ask_int("Index")
                clues.insert_at(index, ask("Clue"))
            elif choice == "4":
                print("  removed: " + str(clues.remove_first()))
                viewing = None              # go back to the first clue
            elif choice == "5":
                print("  removed: " + str(clues.remove_last()))
                viewing = None
            elif choice == "6":
                print("  removed: " + str(clues.remove_at(ask_int("Index"))))
                viewing = None
            elif choice == "7":
                if not clues.remove(ask("Clue to remove")):
                    print("  not found")
                viewing = None
            elif choice == "8":
                show_found(clues.index_of(ask("Clue to find")))
            elif choice == "9":
                print("  value: " + str(clues.get(ask_int("Index"))))
            else:
                print("  Unknown choice.")
                continue
        except IndexError as error:
            print("  Error: " + str(error))
            continue
        if viewing is None:
            viewing = clues.head
        show_cost(clues.counter)


# ======================================================================
#  Circular linked list - evidence photo carousel
# ======================================================================

def run_circular_menu():
    photos = CircularLinkedList()
    photos.add_last("Photo 1: stage door")
    photos.add_last("Photo 2: dressing room")
    photos.add_last("Photo 3: broken lock")
    while True:
        print_title("CIRCULAR LINKED LIST  |  evidence photo carousel")
        print("  circle  : " + str(photos))
        if photos.is_empty():
            print("  showing : (no photos)")
        else:
            print("  showing : " + str(photos.current()))
        print(f"  size={photos.size}")
        print("  n next photo (O(1))   p previous photo (O(n))")
        print("  1 add first   2 add last   3 remove current   4 remove value")
        print("  5 find        0 back")
        choice = ask("Choose").lower()
        if choice == "0":
            return
        photos.counter.reset()
        try:
            if choice == "n":
                photos.rotate()
            elif choice == "p":
                photos.rotate_back()
            elif choice == "1":
                photos.add_first(ask("Photo"))
            elif choice == "2":
                photos.add_last(ask("Photo"))
            elif choice == "3":
                print("  removed: " + str(photos.remove_first()))
            elif choice == "4":
                if not photos.remove(ask("Photo to remove")):
                    print("  not found")
            elif choice == "5":
                index = photos.index_of(ask("Photo to find"))
                if index == -1:
                    print("  not found")
                else:
                    print(f"  found {index} place(s) after the current photo")
            else:
                print("  Unknown choice.")
                continue
        except IndexError as error:
            print("  Error: " + str(error))
            continue
        show_cost(photos.counter)


# ======================================================================
#  Self-checks
# ======================================================================

def run_checks(report):
    check_singly(report)
    check_doubly(report)
    check_circular(report)


def check_singly(report):
    report.section("Singly linked list")
    trail = SinglyLinkedList()
    report.check("a new list is empty", trail.is_empty() and str(trail) == "(empty)")
    trail.add_last("B")
    trail.add_last("C")
    trail.add_first("A")
    report.check("add_first / add_last keep the order", str(trail) == "A -> B -> C -> None")
    trail.insert_at(1, "X")
    report.check("insert_at(1) puts the value at position 1",
                 trail.get(1) == "X" and trail.size == 4)
    report.check("remove_at(1) takes it out again",
                 trail.remove_at(1) == "X" and str(trail) == "A -> B -> C -> None")
    report.check("remove_last returns the tail", trail.remove_last() == "C")
    trail.add_last("D")
    report.check("tail is updated after remove_last", str(trail) == "A -> B -> D -> None")
    report.check("index_of and contains search the list",
                 trail.index_of("D") == 2 and not trail.contains("Q"))
    trail.reverse()
    report.check("reverse flips every link", str(trail) == "D -> B -> A -> None")
    trail.add_last("E")
    report.check("tail is updated after reverse", str(trail) == "D -> B -> A -> E -> None")
    report.check("remove deletes by value (and False when missing)",
                 trail.remove("A") and not trail.remove("Q")
                 and str(trail) == "D -> B -> E -> None")
    report.check("remove of the tail by value updates the tail",
                 trail.remove("E") and trail.tail.value == "B")
    trail.remove_first()
    trail.remove_first()
    report.check("emptied list resets head and tail",
                 trail.is_empty() and trail.head is None and trail.tail is None)
    report.check_raises("remove_first on an empty list raises IndexError", trail.remove_first)
    report.check_raises("get outside the range raises IndexError", lambda: trail.get(0))

    walk = SinglyLinkedList()
    for n in range(10):
        walk.add_last(n)
    walk.counter.reset()
    walk.add_first(-1)
    report.check("add_first costs 1 step (O(1))", walk.counter.steps == 1)
    walk.counter.reset()
    walk.remove_last()                   # 11 items: 9 hops + 1 unlink
    report.check("remove_last on 11 items costs 10 steps (O(n))", walk.counter.steps == 10)
    report.check("to_array copies the values in order",
                 str(walk.to_array()) == "[-1, 0, 1, 2, 3, 4, 5, 6, 7, 8]")


def check_doubly(report):
    report.section("Doubly linked list")
    clues = DoublyLinkedList()
    clues.add_last("B")
    clues.add_last("C")
    clues.add_first("A")
    report.check("add_first / add_last keep the order",
                 str(clues) == "None <- A <-> B <-> C -> None")
    report.check("backward() walks tail to head with prev links",
                 backward_text(clues) == "C <-> B <-> A")
    clues.insert_at(2, "X")
    report.check("insert_at(2) links both directions",
                 str(clues) == "None <- A <-> B <-> X <-> C -> None"
                 and backward_text(clues) == "C <-> X <-> B <-> A")
    report.check("get works from either end", clues.get(0) == "A" and clues.get(3) == "C")
    report.check("remove_last returns the tail", clues.remove_last() == "C")
    report.check("remove_first returns the head", clues.remove_first() == "A")
    report.check("remove deletes by value",
                 clues.remove("X") and str(clues) == "None <- B -> None")
    middle = DoublyLinkedList()
    middle.add_last("P")
    middle.add_last("Q")
    middle.add_last("R")
    middle.remove_node(middle.head.next)          # remove Q directly
    report.check("remove_node cuts out a node we hold",
                 str(middle) == "None <- P <-> R -> None" and backward_text(middle) == "R <-> P")
    clues.remove_first()
    report.check("emptied list resets head and tail",
                 clues.head is None and clues.tail is None and clues.size == 0)
    report.check_raises("remove_last on an empty list raises IndexError", clues.remove_last)

    big = DoublyLinkedList()
    for n in range(100):
        big.add_last(n)
    big.counter.reset()
    big.remove_last()
    report.check("remove_last costs 1 step (O(1))", big.counter.steps == 1)
    big.counter.reset()
    big.get(97)                          # 99 items: 1 hop back from the tail
    report.check("get near the tail walks from the tail (1 step)", big.counter.steps == 1)


def check_circular(report):
    report.section("Circular linked list")
    photos = CircularLinkedList()
    photos.add_last("A")
    report.check("a single node links to itself", photos.head.next is photos.head)
    photos.add_last("B")
    photos.add_last("C")
    report.check("one lap prints and returns to the start",
                 str(photos) == "A -> B -> C -> (back to A)")
    report.check("tail links back to the head", photos.tail.next is photos.head)
    photos.rotate()
    report.check("rotate moves to the next item",
                 photos.current() == "B" and str(photos) == "B -> C -> A -> (back to B)")
    photos.rotate()
    photos.rotate()
    report.check("rotating size times comes back to the start", photos.current() == "A")
    photos.rotate_back()
    report.check("rotate_back moves to the previous item", photos.current() == "C")
    photos.add_first("Z")
    report.check("add_first makes the new item current",
                 photos.current() == "Z" and photos.tail.next is photos.head)
    report.check("remove by value keeps the circle closed",
                 photos.remove("B") and photos.tail.next is photos.head and photos.size == 3)
    report.check("remove_first takes the current item",
                 photos.remove_first() == "Z" and photos.current() == "C")
    report.check("index_of counts places after the current item",
                 photos.index_of("A") == 1 and photos.index_of("Q") == -1)
    photos.remove("A")
    photos.remove("C")
    report.check("emptied circle resets head and tail",
                 photos.head is None and photos.tail is None and photos.size == 0)
    report.check_raises("current on an empty circle raises IndexError", photos.current)

    ring = CircularLinkedList()
    for n in range(10):
        ring.add_last(n)
    ring.counter.reset()
    ring.rotate()
    report.check("rotate costs 1 step (O(1))", ring.counter.steps == 1)
    ring.counter.reset()
    ring.rotate_back()
    report.check("rotate_back on 10 items costs 9 steps (O(n))", ring.counter.steps == 9)
