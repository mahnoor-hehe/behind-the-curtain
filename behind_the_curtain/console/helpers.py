"""
helpers.py - Input and printing helpers shared by every console menu,
plus CheckReport, which collects PASS / FAIL results for the self-checks.
"""

LINE = "=" * 70


def print_title(text):
    """Print a heading between two lines."""
    print()
    print(LINE)
    print("  " + text)
    print(LINE)


def ask(prompt):
    """Ask the user something and return the answer without extra spaces."""
    return input("  " + prompt + " > ").strip()


def ask_int(prompt):
    """Keep asking until the user types a whole number."""
    while True:
        text = ask(prompt)
        try:
            return int(text)
        except ValueError:
            print("  Please type a whole number.")


def pause():
    ask("Press Enter to continue")


def show_cost(counter):
    """Print how much work the last operation did."""
    print("  cost of that operation: " + str(counter))


def show_found(index):
    """Print the result of a search that returns an index or -1."""
    if index == -1:
        print("  not found")
    else:
        print(f"  found at position {index}")


class CheckReport:
    """Counts and prints PASS / FAIL lines for the self-checks."""

    def __init__(self):
        self.passed = 0
        self.failed = 0

    def section(self, name):
        print()
        print("  --- " + name + " ---")

    def check(self, label, ok):
        """Record one check. `ok` must be True for a PASS."""
        if ok:
            self.passed += 1
            print("  PASS  " + label)
        else:
            self.failed += 1
            print("  FAIL  " + label)

    def check_raises(self, label, action):
        """PASS if calling action() raises IndexError.
        `action` is a function we call here, for example stack.pop, or
        lambda: my_array.get(9) when the call needs arguments."""
        try:
            action()
        except IndexError:
            self.check(label, True)
            return
        self.check(label, False)

    def print_summary(self):
        total = self.passed + self.failed
        print()
        print(LINE)
        if self.failed == 0:
            print(f"  ALL {total} CHECKS PASSED")
        else:
            print(f"  {self.passed} of {total} checks passed, {self.failed} FAILED")
        print(LINE)
