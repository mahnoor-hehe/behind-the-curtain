"""
array_menu.py - Console menu and self-checks for dsa/array.py.
Game role: the evidence inventory.
"""

from dsa.array import Array, filled_array
from console.helpers import print_title, ask, ask_int, show_cost, show_found


def make_inventory():
    """Sample data. Capacity 4, so adding 2 more items forces a resize."""
    inventory = Array(4)
    inventory.append("Torn ticket")
    inventory.append("Muddy boot print")
    inventory.append("Broken watch")
    return inventory


def run_menu():
    inventory = make_inventory()
    while True:
        print_title("ARRAY  |  evidence inventory")
        print("  items : " + str(inventory))
        print(f"  size={inventory.size}  capacity={inventory.capacity}")
        print("  1 append    2 insert at   3 remove at   4 get    5 set")
        print("  6 find      7 swap        8 clear       0 back")
        choice = ask("Choose")
        if choice == "0":
            return
        inventory.counter.reset()
        old_capacity = inventory.capacity
        try:
            if choice == "1":
                inventory.append(ask("Evidence"))
            elif choice == "2":
                index = ask_int("Index")
                inventory.insert(index, ask("Evidence"))
            elif choice == "3":
                print("  removed: " + str(inventory.remove_at(ask_int("Index"))))
            elif choice == "4":
                print("  value: " + str(inventory.get(ask_int("Index"))))
            elif choice == "5":
                index = ask_int("Index")
                inventory.set(index, ask("New evidence"))
            elif choice == "6":
                show_found(inventory.index_of(ask("Evidence to find")))
            elif choice == "7":
                first = ask_int("First index")
                inventory.swap(first, ask_int("Second index"))
            elif choice == "8":
                inventory.clear()
            else:
                print("  Unknown choice.")
                continue
        except IndexError as error:
            print("  Error: " + str(error))
            continue
        if inventory.capacity != old_capacity:
            print(f"  the block was full, so it resized: capacity "
                  f"{old_capacity} -> {inventory.capacity} (every item copied)")
        show_cost(inventory.counter)


def run_checks(report):
    report.section("Array")
    items = Array(2)
    report.check("a new Array is empty", items.is_empty() and items.size == 0)

    items.append("A")
    items.append("B")
    items.append("C")                    # block of 2 is full -> resize
    report.check("append resizes a full block (capacity 2 -> 4)",
                 items.capacity == 4 and items.size == 3)
    report.check("get reads by index", items.get(0) == "A" and items.get(2) == "C")

    items.insert(0, "Z")
    report.check("insert at 0 shifts the rest right", str(items) == "[Z, A, B, C]")
    report.check("remove_at returns the item and closes the gap",
                 items.remove_at(1) == "A" and str(items) == "[Z, B, C]")
    report.check("index_of finds items and gives -1 when missing",
                 items.index_of("C") == 2 and items.index_of("Q") == -1)

    items.swap(0, 2)
    report.check("swap exchanges two items", str(items) == "[C, B, Z]")
    report.check("pop removes the last item", items.pop() == "Z" and str(items) == "[C, B]")
    report.check("remove deletes by value", items.remove("C") and str(items) == "[B]")
    report.check("remove gives False for a missing value", not items.remove("Q"))
    report.check_raises("get outside the range raises IndexError", lambda: items.get(5))
    report.check_raises("insert outside the range raises IndexError",
                        lambda: items.insert(9, "X"))
    report.check_raises("pop on an empty Array raises IndexError", Array().pop)

    slots = filled_array(3)
    report.check("filled_array makes 3 empty slots", slots.size == 3 and slots.get(1) is None)

    numbers = Array(10)
    for n in range(5):
        numbers.append(n)
    numbers.counter.reset()
    numbers.insert(0, 99)                # 5 shifts + 1 write
    report.check("insert at the front of 5 items costs 6 steps", numbers.counter.steps == 6)
    numbers.counter.reset()
    numbers.index_of(4)                  # 4 is the last of 6 items
    report.check("finding the last of 6 items costs 6 comparisons",
                 numbers.counter.comparisons == 6)

    twin = numbers.copy()
    twin.set(0, -1)
    report.check("copy() makes a separate Array", numbers.get(0) == 99 and twin.get(0) == -1)
    total = 0
    for value in numbers:
        total += value
    report.check("a for-loop visits every item", total == 99 + 0 + 1 + 2 + 3 + 4)
    numbers.clear()
    report.check("clear empties the Array but keeps the capacity",
                 numbers.size == 0 and numbers.capacity == 10)
