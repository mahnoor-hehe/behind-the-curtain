"""
searching.py - Linear search and binary search.

Game use: the Search Lab on the records computer.

  linear_search  checks items one by one from the start. Works on ANY
                 Array, sorted or not. O(n): 1000 items may need 1000 looks.
  binary_search  looks at the middle item and throws away the half that
                 cannot hold the target. The Array MUST already be sorted
                 (by the same key). O(log n): 1000 items need at most 10 looks.

  linear_search_all / binary_search_all  find EVERY match, not just one
                 (e.g. all records about one person) and return an Array
                 of positions. Binary lands on one match, then widens left
                 and right, because equal items sit together in sorted data.

linear_search and binary_search
  * return the position of the target, or -1 if it is not there
  * take an optional key function: key=record_name searches records by name
  * add 1 comparison per look to `counter`, if you pass a StepCounter
  * can record each look into an `events` Queue so a screen can highlight it:
      "check" i        looked at position i
      "range" lo, hi   binary search is now looking between lo and hi
      "found" i        the target is at position i
"""

from dsa.array import Array
from dsa.counter import StepCounter, record_event, key_of


def linear_search(array, target, key=None, counter=None, events=None):
    if counter is None:
        counter = StepCounter()     # nobody will read it, but the code stays simple
    for i in range(array.size):
        counter.comparisons += 1
        record_event(events, "check", i)
        if key_of(array.get(i), key) == target:
            record_event(events, "found", i)
            return i
    return -1


def binary_search(array, target, key=None, counter=None, events=None):
    if counter is None:
        counter = StepCounter()
    low = 0
    high = array.size - 1
    while low <= high:
        middle = (low + high) // 2
        record_event(events, "range", low, high)
        record_event(events, "check", middle)
        counter.comparisons += 1    # one look: is the middle item equal, smaller or bigger?
        middle_key = key_of(array.get(middle), key)
        if middle_key == target:
            record_event(events, "found", middle)
            return middle
        if middle_key < target:
            low = middle + 1        # the target can only be in the right half
        else:
            high = middle - 1       # the target can only be in the left half
    return -1


def linear_search_all(array, target, key=None, counter=None, events=None):
    """Every position whose item matches target, as an Array. It has to look
    at every item, so it always costs n comparisons. O(n)."""
    if counter is None:
        counter = StepCounter()
    positions = Array()
    for i in range(array.size):
        counter.comparisons += 1
        record_event(events, "check", i)
        if key_of(array.get(i), key) == target:
            record_event(events, "found", i)
            positions.append(i)
    return positions


def binary_search_all(array, target, key=None, counter=None, events=None):
    """Every position matching target in a SORTED Array, as an Array.
    Binary search lands on one match. Equal items sit next to each other in
    sorted data, so we widen left and right until the key changes.
    O(log n + k) for k matches."""
    if counter is None:
        counter = StepCounter()
    positions = Array()
    middle = binary_search(array, target, key, counter, events)
    if middle == -1:
        return positions
    first = middle
    while first > 0:                    # widen to the left
        counter.comparisons += 1
        record_event(events, "check", first - 1)
        if key_of(array.get(first - 1), key) != target:
            break
        first -= 1
    last = middle
    while last < array.size - 1:        # widen to the right
        counter.comparisons += 1
        record_event(events, "check", last + 1)
        if key_of(array.get(last + 1), key) != target:
            break
        last += 1
    for position in range(first, last + 1):
        positions.append(position)
    return positions
