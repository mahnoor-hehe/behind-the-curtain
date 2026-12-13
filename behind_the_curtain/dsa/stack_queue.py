"""
stack_queue.py - Stack, Queue, CircularQueue and Deque.

These are "abstract data types": they describe WHAT you may do
(push/pop, enqueue/dequeue ...). Each one is built on a structure we
already wrote, and only allows the operations that make it what it is:

  Stack          on our Array             LIFO: last in, first out
  Queue          on our SinglyLinkedList  FIFO: first in, first out
  CircularQueue  on a fixed-size Array    FIFO with a fixed number of slots
  Deque          on our DoublyLinkedList  add or remove at BOTH ends

Game use
  Stack          - undo, accusation history, backtracking
  Queue          - pending leads waiting to be investigated
  CircularQueue  - the active lead desk (only a few leads fit at once)
  Deque          - notebook entries added or removed at either end

Every operation here is O(1). Empty or full structures raise IndexError.
"""

from dsa.array import Array, filled_array
from dsa.linked_lists import SinglyLinkedList, DoublyLinkedList


def _items_text(values):
    """Join values into text like 'A, B, C' (used by the __str__ methods)."""
    text = ""
    first = True
    for value in values:
        if not first:
            text += ", "
        text += str(value)
        first = False
    return text


# ======================================================================
#  Stack
# ======================================================================

class Stack:
    """
    Last in, first out. The top of the stack is the END of our Array,
    so push and pop never shift any items.
    """

    def __init__(self):
        self.items = Array(8)
        self.counter = self.items.counter   # share the Array's counter

    def __len__(self):
        return self.items.size

    def is_empty(self):
        return self.items.is_empty()

    def push(self, value):
        """Put value on top. O(1) on average (the Array sometimes resizes)."""
        self.items.append(value)

    def pop(self):
        """Take the top value off and return it. O(1)."""
        if self.is_empty():
            raise IndexError("pop from an empty stack")
        return self.items.pop()

    def peek(self):
        """Look at the top value without removing it. O(1)."""
        if self.is_empty():
            raise IndexError("peek at an empty stack")
        return self.items.get(self.items.size - 1)

    def clear(self):
        self.items.clear()

    def __iter__(self):
        """Loop from the bottom up to the top (handy for drawing)."""
        for value in self.items:
            yield value

    def __str__(self):
        return "bottom [" + _items_text(self) + "] top"


# ======================================================================
#  Queue
# ======================================================================

class Queue:
    """
    First in, first out. New items join at the tail of a singly linked list
    and leave from the head. Both ends are O(1), and nothing ever shifts.
    """

    def __init__(self):
        self.items = SinglyLinkedList()
        self.counter = self.items.counter   # share the list's counter

    def __len__(self):
        return self.items.size

    def is_empty(self):
        return self.items.is_empty()

    def enqueue(self, value):
        """Join the back of the line. O(1)."""
        self.items.add_last(value)

    def dequeue(self):
        """Leave from the front of the line and return the value. O(1)."""
        if self.is_empty():
            raise IndexError("dequeue from an empty queue")
        return self.items.remove_first()

    def peek(self):
        """Look at the front value without removing it. O(1)."""
        if self.is_empty():
            raise IndexError("peek at an empty queue")
        return self.items.head.value

    def clear(self):
        self.items.clear()

    def __iter__(self):
        """Loop from front to back."""
        for value in self.items:
            yield value

    def __str__(self):
        return "front [" + _items_text(self) + "] back"


# ======================================================================
#  Circular queue
# ======================================================================

class CircularQueue:
    """
    A queue with a FIXED number of slots.

    `front` is the slot of the oldest item and `count` is how many items
    there are. A new item goes `count` slots after the front. When that
    runs past the last slot, % (modulo) wraps it round to slot 0, so the
    empty slots at the start get reused and nothing is ever shifted.

        capacity 4, front = 2, count = 3:
        slot:   0     1     2     3
              [ D ] [   ] [ B ] [ C ]       order: B, C, D
    """

    def __init__(self, capacity=4):
        if capacity < 1:
            capacity = 1
        self.capacity = capacity
        self.slots = filled_array(capacity)  # `capacity` empty slots
        self.counter = self.slots.counter    # share the Array's counter
        self.front = 0                       # slot of the oldest item
        self.count = 0                       # how many items are stored

    def __len__(self):
        return self.count

    def is_empty(self):
        return self.count == 0

    def is_full(self):
        return self.count == self.capacity

    def rear_index(self):
        """Slot of the newest item (only meaningful when not empty)."""
        return (self.front + self.count - 1) % self.capacity

    def enqueue(self, value):
        """Add value after the newest item. O(1). Raises IndexError if full."""
        if self.is_full():
            raise IndexError("circular queue is full")
        slot = (self.front + self.count) % self.capacity
        self.slots.set(slot, value)
        self.count += 1

    def dequeue(self):
        """Remove the oldest value and return it. O(1)."""
        if self.is_empty():
            raise IndexError("dequeue from an empty circular queue")
        value = self.slots.get(self.front)
        self.slots.set(self.front, None)         # empty that slot
        self.front = (self.front + 1) % self.capacity
        self.count -= 1
        return value

    def peek(self):
        """Look at the oldest value without removing it. O(1)."""
        if self.is_empty():
            raise IndexError("peek at an empty circular queue")
        return self.slots.get(self.front)

    def clear(self):
        for slot in range(self.capacity):
            self.slots.set(slot, None)
        self.front = 0
        self.count = 0

    def __iter__(self):
        """Loop from the oldest item to the newest, wrapping round."""
        for i in range(self.count):
            yield self.slots.get((self.front + i) % self.capacity)

    def __str__(self):
        return "front [" + _items_text(self) + "] rear"


# ======================================================================
#  Deque (double-ended queue)
# ======================================================================

class Deque:
    """
    Add or remove at the front OR the back, all in O(1).
    Built on our DoublyLinkedList, whose tail.prev link is what makes
    removing from the back cheap.
    """

    def __init__(self):
        self.items = DoublyLinkedList()
        self.counter = self.items.counter   # share the list's counter

    def __len__(self):
        return self.items.size

    def is_empty(self):
        return self.items.is_empty()

    def add_front(self, value):
        self.items.add_first(value)

    def add_back(self, value):
        self.items.add_last(value)

    def remove_front(self):
        if self.is_empty():
            raise IndexError("remove from an empty deque")
        return self.items.remove_first()

    def remove_back(self):
        if self.is_empty():
            raise IndexError("remove from an empty deque")
        return self.items.remove_last()

    def peek_front(self):
        if self.is_empty():
            raise IndexError("peek at an empty deque")
        return self.items.head.value

    def peek_back(self):
        if self.is_empty():
            raise IndexError("peek at an empty deque")
        return self.items.tail.value

    def clear(self):
        self.items.clear()

    def __iter__(self):
        """Loop from front to back."""
        for value in self.items:
            yield value

    def __str__(self):
        return "front [" + _items_text(self) + "] back"
