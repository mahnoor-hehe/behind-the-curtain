"""
text_console.py - Text-based DSA Test Console (Phase 1).

Run it from the project folder (the folder that contains dsa/):
    python text_console.py          open the menus
    python text_console.py check    run every self-check, then exit
"""

import sys

from console import array_menu, linked_list_menu, stack_queue_menu, hash_table_menu
from console import complexity_demo, rules_check
from console.helpers import CheckReport, ask, pause, print_title


def run_all_checks():
    """Run every self-check and the rules scan. Returns True if all passed."""
    print_title("SELF-CHECKS  |  Phase 1 data structures")
    report = CheckReport()
    array_menu.run_checks(report)
    linked_list_menu.run_checks(report)
    stack_queue_menu.run_checks(report)
    hash_table_menu.run_checks(report)
    rules_check.run_checks(report)
    report.print_summary()
    return report.failed == 0


def show_main_menu():
    print_title("BEHIND THE CURTAIN: CASE FILES  |  DSA TEST CONSOLE (text)")
    print("   1  Array ................. evidence inventory")
    print("   2  Singly linked list .... investigation trail")
    print("   3  Doubly linked list .... clue navigation")
    print("   4  Circular linked list .. evidence photo carousel")
    print("   5  Stack ................. undo history")
    print("   6  Queue ................. pending leads")
    print("   7  Circular queue ........ active lead desk")
    print("   8  Deque ................. notebook")
    print("   9  Hash table ............ suspects by ID")
    print("   R  Complexity race (step counters side by side)")
    print("   T  Run all self-checks")
    print("   Q  Quit")


def main():
    while True:
        show_main_menu()
        choice = ask("Choose").lower()
        if choice == "1":
            array_menu.run_menu()
        elif choice == "2":
            linked_list_menu.run_singly_menu()
        elif choice == "3":
            linked_list_menu.run_doubly_menu()
        elif choice == "4":
            linked_list_menu.run_circular_menu()
        elif choice == "5":
            stack_queue_menu.run_stack_menu()
        elif choice == "6":
            stack_queue_menu.run_queue_menu()
        elif choice == "7":
            stack_queue_menu.run_circular_queue_menu()
        elif choice == "8":
            stack_queue_menu.run_deque_menu()
        elif choice == "9":
            hash_table_menu.run_menu()
        elif choice == "r":
            complexity_demo.run_demo()
        elif choice == "t":
            run_all_checks()
            pause()
        elif choice == "q":
            print("  Case closed. Goodbye!")
            return
        else:
            print("  Unknown choice.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        if run_all_checks():
            sys.exit(0)
        sys.exit(1)
    try:
        main()
    except (EOFError, KeyboardInterrupt):     # Ctrl+C or end of input
        print()
        print("  Console closed.")
