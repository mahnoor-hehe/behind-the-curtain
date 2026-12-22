"""
heap.py - A binary heap and a priority queue built on it (no heapq).

A binary heap is a complete binary tree kept inside one of our Arrays:
    position 0 is the root
    the children of position i are 2*i + 1 and 2*i + 2
    the parent of position i is (i - 1) // 2
MIN-heap rule: every parent is <= its children, so the smallest item is
always at position 0. A MAX-heap keeps the biggest item at position 0.

Game use: leads ranked by urgency (PriorityQueue).

Costs: peek O(1), push O(log n), pop O(log n)
       (an item moves at most one level per swap, and there are log n levels)
"""

from dsa.array import Array
from dsa.counter import key_of


class Heap:
    """Min-heap by default. Heap(max_heap=True) makes a max-heap.
    `key` works like in sorting: key=lead_urgency compares leads by urgency."""

    def __init__(self, max_heap=False, key=None):
        self.items = Array(8)
        self.max_heap = max_heap
        self.key = key
        self.counter = self.items.counter    # the Array counts swaps and writes

    def __len__(self):
        return self.items.size

    def is_empty(self):
        return self.items.is_empty()

    def push(self, item):
        """Add item at the end, then let it rise to its place. O(log n)."""
        self.items.append(item)
        self._sift_up(self.items.size - 1)

    def pop(self):
        """Remove and return the top item. O(log n).
        The last item moves to the top, then sinks down to its place."""
        if self.is_empty():
            raise IndexError("pop from an empty heap")
        top = self.items.get(0)
        last = self.items.pop()
        if not self.items.is_empty():
            self.items.set(0, last)
            self._sift_down(0)
        return top

    def peek(self):
        """The top item, without removing it. O(1)."""
        if self.is_empty():
            raise IndexError("peek at an empty heap")
        return self.items.get(0)

    def clear(self):
        self.items.clear()

    def __iter__(self):
        """Loop over the items in Array order (top first, then level by level)."""
        for item in self.items:
            yield item

    def __str__(self):
        return str(self.items)

    # ----- private helpers -----

    def _comes_first(self, i, j):
        """True if the item at position i belongs ABOVE the item at position j."""
        self.counter.comparisons += 1
        first = key_of(self.items.get(i), self.key)
        second = key_of(self.items.get(j), self.key)
        if self.max_heap:
            return first > second
        return first < second

    def _sift_up(self, child):
        """Swap the item with its parent while it belongs above the parent."""
        while child > 0:
            parent = (child - 1) // 2
            if not self._comes_first(child, parent):
                return
            self.items.swap(child, parent)
            child = parent

    def _sift_down(self, parent):
        """Swap the item with its better child while that child belongs above it."""
        size = self.items.size
        while True:
            best = parent
            left = 2 * parent + 1
            right = left + 1
            if left < size and self._comes_first(left, best):
                best = left
            if right < size and self._comes_first(right, best):
                best = right
            if best == parent:
                return
            self.items.swap(parent, best)
            parent = best


class PriorityItem:
    """A value together with its priority number."""

    def __init__(self, value, priority):
        self.value = value
        self.priority = priority

    def __str__(self):
        return str(self.value) + " (" + str(self.priority) + ")"


def priority_of(item):
    """Key function: compare PriorityItems by their priority number."""
    return item.priority


class PriorityQueue:
    """
    Items come out in order of priority, not arrival.
    By default the LOWEST number comes out first (priority 1 = first in line).
    PriorityQueue(highest_first=True) gives the HIGHEST number first, e.g.
    urgency 5 before urgency 1.
    """

    def __init__(self, highest_first=False):
        self.heap = Heap(max_heap=highest_first, key=priority_of)
        self.counter = self.heap.counter

    def __len__(self):
        return self.heap.items.size

    def is_empty(self):
        return self.heap.is_empty()

    def push(self, value, priority):
        self.heap.push(PriorityItem(value, priority))

    def pop(self):
        """Remove and return the value with the best priority."""
        if self.is_empty():
            raise IndexError("pop from an empty priority queue")
        return self.heap.pop().value

    def peek(self):
        if self.is_empty():
            raise IndexError("peek at an empty priority queue")
        return self.heap.peek().value

    def peek_priority(self):
        if self.is_empty():
            raise IndexError("peek at an empty priority queue")
        return self.heap.peek().priority

    def clear(self):
        self.heap.clear()

    def __iter__(self):
        """Loop over the PriorityItems in heap (Array) order."""
        for item in self.heap:
            yield item

    def __str__(self):
        return str(self.heap)
