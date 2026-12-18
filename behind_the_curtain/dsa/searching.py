"""
searching.py - Linear search and binary search.

Game use: the Search Lab on the records computer.

  linear_search  checks items one by one from the start. Works on ANY
                 Array, sorted or not. O(n): 1000 items may need 1000 looks.
  binary_search  looks at the middle item and throws away the half that
                 cannot hold the target. The Array MUST already be sorted
                 (by the same key). O(log n): 1000 items need at most 10 looks.

Both functions
  * return the position of the target, or -1 if it is not there
  * take an optional key function: key=record_name searches records by name
  * add 1 comparison per look to `counter`, if you pass a StepCounter
  * can record each look into an `events` Queue so a screen can highlight it:
      "check" i        looked at position i
      "range" lo, hi   binary search is now looking between lo and hi
      "found" i        the target is at position i
"""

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
