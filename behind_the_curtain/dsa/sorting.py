"""
sorting.py - Six sorting algorithms, written by hand (no sorted() or .sort()).

Game use: the Timeline Wall, where the player sorts events to expose
contradictions.

Every sort function
  * sorts one of our Arrays in place, smallest first
  * takes an optional key function, e.g. key=event_minutes sorts events by time
  * returns a StepCounter: comparisons, swaps, and steps (items written)
  * can record every move into an `events` Queue, so a screen can replay
    the sort as an animation ("compare i & j", "swap i & j", "write i")

               best         average      worst        stable?
  bubble       O(n)         O(n^2)       O(n^2)       yes
  selection    O(n^2)       O(n^2)       O(n^2)       no
  insertion    O(n)         O(n^2)       O(n^2)       yes
  merge        O(n log n)   O(n log n)   O(n log n)   yes  (needs extra space)
  quick        O(n log n)   O(n log n)   O(n^2)       no
  heap         O(n log n)   O(n log n)   O(n log n)   no

"Stable" means items with equal keys keep their original order.
"""

from dsa.array import Array
from dsa.counter import StepCounter, record_event, key_of


class SortTracker:
    """
    Does the basic moves of a sort and counts each one:
      greater(i, j)     compare the items at positions i and j  -> comparisons
      swap(i, j)        exchange the items at i and j           -> swaps
      write(i, item)    put an item at position i               -> steps
    Every move is also recorded into the events Queue, if one was given.
    """

    def __init__(self, array, key, events):
        self.array = array
        self.key = key
        self.events = events
        self.counter = StepCounter()

    def greater(self, i, j):
        """True if the item at position i belongs AFTER the item at position j."""
        return self.greater_items(self.array.get(i), self.array.get(j), i, j)

    def greater_items(self, first, second, i, j):
        """True if item `first` belongs after item `second`. Used when an item
        is not in the Array right now (merge sort, the quick sort pivot).
        i and j are the positions to highlight when the move is replayed."""
        self.counter.comparisons += 1
        record_event(self.events, "compare", i, j)
        return key_of(first, self.key) > key_of(second, self.key)

    def swap(self, i, j):
        self.array.swap(i, j)
        self.counter.swaps += 1
        record_event(self.events, "swap", i, j)

    def write(self, i, item):
        self.array.set(i, item)
        self.counter.steps += 1
        record_event(self.events, "write", i, -1, item)


# ======================================================================
#  O(n^2) sorts
# ======================================================================

def bubble_sort(array, key=None, events=None):
    """Walk along swapping neighbours that are in the wrong order. Each pass
    carries the biggest remaining item to the end, like a bubble rising.
    Stops early when a pass makes no swaps (already sorted)."""
    t = SortTracker(array, key, events)
    end = array.size - 1
    while end > 0:
        swapped = False
        for i in range(end):
            if t.greater(i, i + 1):
                t.swap(i, i + 1)
                swapped = True
        if not swapped:
            break
        end -= 1
    return t.counter


def selection_sort(array, key=None, events=None):
    """Find the smallest item in the unsorted part and swap it to the front
    of that part. At most n - 1 swaps, but always about n*n/2 comparisons."""
    t = SortTracker(array, key, events)
    for start in range(array.size - 1):
        smallest = start
        for i in range(start + 1, array.size):
            if t.greater(smallest, i):
                smallest = i
        if smallest != start:
            t.swap(start, smallest)
    return t.counter


def insertion_sort(array, key=None, events=None):
    """Take the items one at a time and slide each one left until it sits
    in order, like sorting playing cards in your hand. Very fast when the
    data is already nearly sorted."""
    t = SortTracker(array, key, events)
    for i in range(1, array.size):
        j = i
        while j > 0 and t.greater(j - 1, j):
            t.swap(j - 1, j)
            j -= 1
    return t.counter


# ======================================================================
#  O(n log n) sorts
# ======================================================================

def merge_sort(array, key=None, events=None):
    """Split the Array in half, sort each half (recursively), then merge the
    two sorted halves into one. Always O(n log n)."""
    t = SortTracker(array, key, events)
    _merge_sort(t, 0, array.size - 1)
    return t.counter


def _merge_sort(t, low, high):
    if low >= high:                     # 0 or 1 item: already sorted
        return
    middle = (low + high) // 2
    _merge_sort(t, low, middle)
    _merge_sort(t, middle + 1, high)
    _merge(t, low, middle, high)


def _merge(t, low, middle, high):
    """Merge the sorted runs low..middle and middle+1..high."""
    left = _copy_part(t.array, low, middle)
    right = _copy_part(t.array, middle + 1, high)
    i = 0
    j = 0
    position = low
    while i < left.size and j < right.size:
        # Take from the right only when it is strictly smaller: that keeps
        # equal items in their old order (stable).
        if t.greater_items(left.get(i), right.get(j), low + i, middle + 1 + j):
            t.write(position, right.get(j))
            j += 1
        else:
            t.write(position, left.get(i))
            i += 1
        position += 1
    while i < left.size:                # copy whatever is left over
        t.write(position, left.get(i))
        i += 1
        position += 1
    while j < right.size:
        t.write(position, right.get(j))
        j += 1
        position += 1


def _copy_part(array, low, high):
    """A new Array holding the items from position low to high."""
    part = Array(high - low + 1)
    for i in range(low, high + 1):
        part.append(array.get(i))
    return part


def quick_sort(array, key=None, events=None):
    """Pick a pivot (the middle item). Partition: move smaller items to its
    left and bigger items to its right. Then quick-sort each side
    (recursively). O(n log n) on average, O(n^2) in a rare worst case."""
    t = SortTracker(array, key, events)
    _quick_sort(t, 0, array.size - 1)
    return t.counter


def _quick_sort(t, low, high):
    if low >= high:
        return
    split = _partition(t, low, high)
    _quick_sort(t, low, split)
    _quick_sort(t, split + 1, high)


def _partition(t, low, high):
    """Hoare partition. A left marker walks right past items smaller than the
    pivot; a right marker walks left past items bigger than the pivot. When
    both stop, those two items are on the wrong sides, so swap them. When the
    markers meet, everything up to `right` is <= the pivot and everything
    after it is >= the pivot."""
    middle = (low + high) // 2
    pivot = t.array.get(middle)
    left = low - 1
    right = high + 1
    while True:
        left += 1
        while t.greater_items(pivot, t.array.get(left), middle, left):
            left += 1
        right -= 1
        while t.greater_items(t.array.get(right), pivot, right, middle):
            right -= 1
        if left >= right:
            return right
        t.swap(left, right)


def heap_sort(array, key=None, events=None):
    """Arrange the Array as a max-heap (biggest item at position 0), then
    repeatedly swap the biggest item to the end and repair the heap in the
    part that is still unsorted. O(n log n) and needs no extra space."""
    t = SortTracker(array, key, events)
    size = array.size
    parent = size // 2 - 1
    while parent >= 0:                  # build the heap from the bottom up
        _sift_down(t, parent, size)
        parent -= 1
    end = size - 1
    while end > 0:
        t.swap(0, end)                  # the biggest item reaches its final place
        _sift_down(t, 0, end)           # repair the heap in positions 0..end-1
        end -= 1
    return t.counter


def _sift_down(t, parent, size):
    """Move the item at `parent` down until both children are smaller."""
    while True:
        child = 2 * parent + 1          # left child
        if child >= size:
            return
        if child + 1 < size and t.greater(child + 1, child):
            child += 1                  # the right child is bigger
        if not t.greater(child, parent):
            return
        t.swap(parent, child)
        parent = child


# ======================================================================
#  Helpers for screens and tests
# ======================================================================

def sort_names():
    """The six algorithm names, as an Array."""
    names = Array(6)
    names.append("bubble")
    names.append("selection")
    names.append("insertion")
    names.append("merge")
    names.append("quick")
    names.append("heap")
    return names


def run_sort(name, array, key=None, events=None):
    """Run the sort called name on array. Returns its StepCounter."""
    if name == "bubble":
        return bubble_sort(array, key, events)
    if name == "selection":
        return selection_sort(array, key, events)
    if name == "insertion":
        return insertion_sort(array, key, events)
    if name == "merge":
        return merge_sort(array, key, events)
    if name == "quick":
        return quick_sort(array, key, events)
    if name == "heap":
        return heap_sort(array, key, events)
    raise ValueError("unknown sort: " + str(name))


def is_sorted(array, key=None):
    """True if every item is <= the next one (by key). Does not count."""
    for i in range(array.size - 1):
        if key_of(array.get(i), key) > key_of(array.get(i + 1), key):
            return False
    return True
