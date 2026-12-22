"""
counter.py - Small tools that every structure and algorithm shares.

  StepCounter   counts the work done, so the game can show live numbers
  TraceEvent    one recorded move of an algorithm (e.g. "compare 3 and 4"),
                so the game can replay it later as an animation
  record_event  adds a TraceEvent to an events Queue, if one was given
  key_of        the value an algorithm should compare for an item

What each StepCounter number means:
  comparisons - two values were compared (searching, sorting, trees)
  swaps       - two stored items traded places (sorting, heaps)
  steps       - one unit of movement: writing a slot, shifting or copying
                an item, linking or unlinking a node, hopping from one node
                to the next, or a tree rotation.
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


class TraceEvent:
    """
    One move made by an algorithm, saved so a screen can replay it.
      kind    a word such as "compare", "swap", "write", "check" or "range"
      first   a position (or -1 when not used)
      second  a second position (or -1 when not used)
      value   the item written, for "write" moves
    """

    def __init__(self, kind, first=-1, second=-1, value=None):
        self.kind = kind
        self.first = first
        self.second = second
        self.value = value

    def __str__(self):
        text = self.kind + " " + str(self.first)
        if self.second != -1:
            text += " & " + str(self.second)
        return text


def record_event(events, kind, first=-1, second=-1, value=None):
    """Save a move into the events Queue. Does nothing if events is None."""
    if events is not None:
        events.enqueue(TraceEvent(kind, first, second, value))


def key_of(item, key):
    """The value to compare for an item: the item itself, or key(item) when
    a key function is given. Example: with key=event_time, events are
    compared by their time instead of as whole objects."""
    if key is None:
        return item
    return key(item)
