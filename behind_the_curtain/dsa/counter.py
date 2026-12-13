"""
counter.py - Counts the work our data structures and algorithms do.

Every structure in dsa/ owns one StepCounter. The game and the test console
read it to show live numbers. This is how we demonstrate complexity, e.g.
inserting at the front of an Array of n items costs n + 1 steps, but only
1 step in a linked list.

What each number means:
  comparisons - two values were compared (searching, sorting)
  swaps       - two stored items traded places (sorting, heaps)
  steps       - one unit of movement: writing a slot, shifting or copying
                an item, linking or unlinking a node, or hopping from one
                node to the next.
                Reading an Array slot by index is direct, so it is free.
"""


class StepCounter:
    """Three simple tallies of work done."""

    def __init__(self):
        self.comparisons = 0
        self.swaps = 0
        self.steps = 0

    def reset(self):
        """Start counting again from zero."""
        self.comparisons = 0
        self.swaps = 0
        self.steps = 0

    def total(self):
        """All the work added together."""
        return self.comparisons + self.swaps + self.steps

    def __str__(self):
        return (f"comparisons={self.comparisons}  "
                f"swaps={self.swaps}  steps={self.steps}")
