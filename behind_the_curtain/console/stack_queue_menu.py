"""
stack_queue_menu.py - Console menus and self-checks for dsa/stack_queue.py.
Game roles: undo history (stack), pending leads (queue), the active lead
desk (circular queue) and the notebook (deque).
"""

from dsa.stack_queue import Stack, Queue, CircularQueue, Deque
from console.helpers import print_title, ask, show_cost


# ======================================================================
#  Stack - undo history
# ======================================================================

def run_stack_menu():
    history = Stack()
    history.push("Opened case file")
    history.push("Pinned photo to board")
    history.push("Linked Clara to Victor")
    while True:
        print_title("STACK  |  undo history (last in, first out)")
        print("  stack : " + str(history))
        print(f"  size={len(history)}")
        print("  1 push (do an action)   2 pop (undo)   3 peek   0 back")
        choice = ask("Choose")
        if choice == "0":
            return
        history.counter.reset()
        try:
            if choice == "1":
                history.push(ask("Action"))
            elif choice == "2":
                print("  undone: " + str(history.pop()))
            elif choice == "3":
                print("  top: " + str(history.peek()))
            else:
                print("  Unknown choice.")
                continue
        except IndexError as error:
            print("  Error: " + str(error))
            continue
        show_cost(history.counter)


# ======================================================================
#  Queue - pending leads
# ======================================================================

def run_queue_menu():
    leads = Queue()
    leads.enqueue("Check Victor's alibi")
    leads.enqueue("Ask the guard about 9 pm")
    leads.enqueue("Test the wine glass")
    while True:
        print_title("QUEUE  |  pending leads (first in, first out)")
        print("  queue : " + str(leads))
        print(f"  size={len(leads)}")
        print("  1 enqueue (new lead)   2 dequeue (investigate next)   3 peek   0 back")
        choice = ask("Choose")
        if choice == "0":
            return
        leads.counter.reset()
        try:
            if choice == "1":
                leads.enqueue(ask("Lead"))
            elif choice == "2":
                print("  investigating: " + str(leads.dequeue()))
            elif choice == "3":
                print("  next lead: " + str(leads.peek()))
            else:
                print("  Unknown choice.")
                continue
        except IndexError as error:
            print("  Error: " + str(error))
            continue
        show_cost(leads.counter)


# ======================================================================
#  Circular queue - active lead desk
# ======================================================================

def slots_text(desk):
    """Draw every slot, e.g. | Lead C | -- | Lead A | Lead B |"""
    text = "|"
    for slot in range(desk.capacity):
        value = desk.slots.get(slot)
        if value is None:
            text += " -- |"
        else:
            text += " " + str(value) + " |"
    return text


def run_circular_queue_menu():
    desk = CircularQueue(4)
    desk.enqueue("Lead A")
    desk.enqueue("Lead B")
    desk.enqueue("Lead C")
    while True:
        print_title("CIRCULAR QUEUE  |  active lead desk (4 slots)")
        print("  order : " + str(desk))
        print("  slots : " + slots_text(desk))
        if desk.is_empty():
            print(f"  front slot={desk.front}  count=0/{desk.capacity}")
        else:
            print(f"  front slot={desk.front}  rear slot={desk.rear_index()}"
                  f"  count={desk.count}/{desk.capacity}")
        print("  1 enqueue   2 dequeue   3 peek   0 back")
        print("  Tip: dequeue once, then enqueue twice to watch the rear wrap to slot 0.")
        choice = ask("Choose")
        if choice == "0":
            return
        desk.counter.reset()
        try:
            if choice == "1":
                desk.enqueue(ask("Lead"))
            elif choice == "2":
                print("  taken off the desk: " + str(desk.dequeue()))
            elif choice == "3":
                print("  front lead: " + str(desk.peek()))
            else:
                print("  Unknown choice.")
                continue
        except IndexError as error:
            print("  Error: " + str(error))
            continue
        show_cost(desk.counter)


# ======================================================================
#  Deque - notebook
# ======================================================================

def run_deque_menu():
    notebook = Deque()
    notebook.add_back("Window was unlocked")
    notebook.add_back("Clock stopped at 9:40")
    notebook.add_back("Guard heard a crash")
    while True:
        print_title("DEQUE  |  notebook (add or remove at both ends)")
        print("  notes : " + str(notebook))
        print(f"  size={len(notebook)}")
        print("  1 add front   2 add back   3 remove front   4 remove back")
        print("  5 peek front  6 peek back  0 back")
        choice = ask("Choose")
        if choice == "0":
            return
        notebook.counter.reset()
        try:
            if choice == "1":
                notebook.add_front(ask("Note"))
            elif choice == "2":
                notebook.add_back(ask("Note"))
            elif choice == "3":
                print("  removed: " + str(notebook.remove_front()))
            elif choice == "4":
                print("  removed: " + str(notebook.remove_back()))
            elif choice == "5":
                print("  front note: " + str(notebook.peek_front()))
            elif choice == "6":
                print("  back note: " + str(notebook.peek_back()))
            else:
                print("  Unknown choice.")
                continue
        except IndexError as error:
            print("  Error: " + str(error))
            continue
        show_cost(notebook.counter)


# ======================================================================
#  Self-checks
# ======================================================================

def run_checks(report):
    check_stack(report)
    check_queue(report)
    check_circular_queue(report)
    check_deque(report)


def check_stack(report):
    report.section("Stack")
    history = Stack()
    history.push("A")
    history.push("B")
    history.push("C")
    report.check("push puts items on top", str(history) == "bottom [A, B, C] top")
    report.check("peek shows the top without removing it",
                 history.peek() == "C" and len(history) == 3)
    report.check("pop returns the last item pushed (LIFO)",
                 history.pop() == "C" and history.pop() == "B")
    report.check("one item is left", len(history) == 1 and history.peek() == "A")
    history.pop()
    report.check_raises("pop on an empty stack raises IndexError", history.pop)
    report.check_raises("peek on an empty stack raises IndexError", history.peek)

    tall = Stack()
    for n in range(1000):
        tall.push(n)
    report.check("1000 pushes cost under 3 steps each on average (amortized O(1))",
                 tall.counter.steps < 3000)
    tall.counter.reset()
    tall.pop()
    report.check("pop costs 1 step (nothing shifts)", tall.counter.steps == 1)


def check_queue(report):
    report.section("Queue")
    leads = Queue()
    leads.enqueue("A")
    leads.enqueue("B")
    leads.enqueue("C")
    report.check("enqueue joins the back", str(leads) == "front [A, B, C] back")
    report.check("peek shows the front", leads.peek() == "A" and len(leads) == 3)
    report.check("dequeue returns the first item in (FIFO)",
                 leads.dequeue() == "A" and leads.dequeue() == "B")
    leads.dequeue()
    report.check_raises("dequeue on an empty queue raises IndexError", leads.dequeue)
    leads.enqueue("D")
    report.check("an emptied queue works again", str(leads) == "front [D] back")

    long_line = Queue()
    for n in range(1000):
        long_line.enqueue(n)
    long_line.counter.reset()
    long_line.dequeue()
    long_line.enqueue(1000)
    report.check("dequeue + enqueue on 1000 items cost 2 steps (O(1))",
                 long_line.counter.steps == 2)


def check_circular_queue(report):
    report.section("Circular queue")
    desk = CircularQueue(3)
    desk.enqueue("A")
    desk.enqueue("B")
    desk.enqueue("C")
    report.check("is_full after 3 items in 3 slots", desk.is_full())
    report.check_raises("enqueue on a full desk raises IndexError", lambda: desk.enqueue("X"))
    report.check("dequeue returns the oldest item", desk.dequeue() == "A")
    desk.enqueue("D")                    # wraps round into slot 0
    report.check("the rear wraps round to slot 0",
                 desk.rear_index() == 0 and desk.slots.get(0) == "D" and desk.front == 1)
    report.check("order is still oldest to newest", str(desk) == "front [B, C, D] rear")
    report.check("dequeue keeps FIFO order after wrapping",
                 desk.dequeue() == "B" and desk.dequeue() == "C" and desk.dequeue() == "D")
    report.check_raises("dequeue on an empty desk raises IndexError", desk.dequeue)

    desk.counter.reset()
    desk.enqueue("E")
    report.check("enqueue costs 1 step (nothing shifts)", desk.counter.steps == 1)
    desk.clear()
    report.check("clear empties every slot", desk.is_empty() and desk.slots.get(0) is None)


def check_deque(report):
    report.section("Deque")
    notebook = Deque()
    notebook.add_back("B")
    notebook.add_front("A")
    notebook.add_back("C")
    report.check("add_front and add_back", str(notebook) == "front [A, B, C] back")
    report.check("peek_front and peek_back",
                 notebook.peek_front() == "A" and notebook.peek_back() == "C")
    report.check("remove_back takes from the back", notebook.remove_back() == "C")
    report.check("remove_front takes from the front", notebook.remove_front() == "A")
    notebook.remove_back()
    report.check_raises("remove_front on an empty deque raises IndexError",
                        notebook.remove_front)
    report.check_raises("peek_back on an empty deque raises IndexError", notebook.peek_back)

    pages = Deque()
    for n in range(500):
        pages.add_back(n)
    pages.counter.reset()
    pages.remove_back()
    pages.remove_front()
    report.check("removing at both ends of 500 items costs 2 steps (O(1))",
                 pages.counter.steps == 2)
