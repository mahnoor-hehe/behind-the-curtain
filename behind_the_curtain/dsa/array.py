"""
array.py - Our own Array class.

Game use: the evidence inventory and the suspect list.

How it works
  * Items live in ONE fixed-size block of slots made with [None] * capacity.
    This is the only Python list in the whole DSA library.
  * `size` is how many slots are in use; `capacity` is how many exist.
  * When the block is full, append/insert build a block twice as big and
    copy every item across by hand. This is called resizing.

Costs (n = number of items)
  get, set, swap, append, pop ......... O(1)
  insert, remove_at, index_of ......... O(n)
  resize .............................. O(n), but it happens rarely, so
                                        append is O(1) on average
                                        ("amortized O(1)")
"""

from dsa.counter import StepCounter


class Array:
    """A resizable array stored in a fixed-size block of slots."""

    def __init__(self, capacity=4):
        if capacity < 1:
            capacity = 1
        self.capacity = capacity          # how many slots the block has
        self.size = 0                     # how many slots are in use
        self.block = [None] * capacity    # the fixed-size storage block
        self.counter = StepCounter()

    # ----- size checks -----

    def __len__(self):
        """Lets us write len(my_array)."""
        return self.size

    def is_empty(self):
        return self.size == 0

    def is_full(self):
        return self.size == self.capacity

    # ----- read and write by index: O(1) -----

    def get(self, index):
        """Return the item at index. Reading is direct, so it costs 0 steps."""
        self._check_index(index)
        return self.block[index]

    def set(self, index, value):
        """Replace the item at index (1 step: one write)."""
        self._check_index(index)
        self.block[index] = value
        self.counter.steps += 1

    def swap(self, i, j):
        """Exchange the items at positions i and j (used by sorting)."""
        self._check_index(i)
        self._check_index(j)
        temp = self.block[i]
        self.block[i] = self.block[j]
        self.block[j] = temp
        self.counter.swaps += 1

    # ----- adding items -----

    def append(self, value):
        """Add value after the last item. O(1), unless a resize is needed."""
        if self.is_full():
            self._resize(self.capacity * 2)
        self.block[self.size] = value
        self.size += 1
        self.counter.steps += 1

    def insert(self, index, value):
        """Put value at index. Later items shift one slot right. O(n)."""
        if index < 0 or index > self.size:
            raise IndexError(f"insert index {index} must be between 0 and {self.size}")
        if self.is_full():
            self._resize(self.capacity * 2)
        position = self.size
        while position > index:          # shift right, starting from the end
            self.block[position] = self.block[position - 1]
            self.counter.steps += 1
            position -= 1
        self.block[index] = value
        self.size += 1
        self.counter.steps += 1

    # ----- removing items -----

    def remove_at(self, index):
        """Remove and return the item at index. Later items shift left. O(n)."""
        self._check_index(index)
        removed = self.block[index]
        position = index
        while position < self.size - 1:   # shift left to close the gap
            self.block[position] = self.block[position + 1]
            self.counter.steps += 1
            position += 1
        self.block[self.size - 1] = None  # empty the old last slot
        self.size -= 1
        self.counter.steps += 1
        return removed

    def pop(self):
        """Remove and return the last item. O(1): nothing has to shift."""
        if self.is_empty():
            raise IndexError("pop from an empty Array")
        return self.remove_at(self.size - 1)

    def remove(self, value):
        """Remove the first item equal to value. Returns True if one was found."""
        index = self.index_of(value)
        if index == -1:
            return False
        self.remove_at(index)
        return True

    def clear(self):
        """Empty every slot but keep the same capacity."""
        for i in range(self.size):
            self.block[i] = None
        self.size = 0

    # ----- searching -----

    def index_of(self, value):
        """Linear search: index of the first match, or -1. O(n)."""
        for i in range(self.size):
            self.counter.comparisons += 1
            if self.block[i] == value:
                return i
        return -1

    def contains(self, value):
        return self.index_of(value) != -1

    # ----- copying, looping and printing (these do not count steps) -----

    def copy(self):
        """Return a new, separate Array holding the same items."""
        twin = Array(self.capacity)
        for i in range(self.size):
            twin.block[i] = self.block[i]
        twin.size = self.size
        return twin

    def __iter__(self):
        """Lets us write: for item in my_array
        `yield` hands back one item each time the loop asks for the next."""
        for i in range(self.size):
            yield self.block[i]

    def __str__(self):
        text = "["
        for i in range(self.size):
            if i > 0:
                text += ", "
            text += str(self.block[i])
        return text + "]"

    # ----- private helpers -----

    def _check_index(self, index):
        if index < 0 or index >= self.size:
            raise IndexError(f"index {index} is out of range (size is {self.size})")

    def _resize(self, new_capacity):
        """Copy every item into a new, bigger block (1 step per copy)."""
        new_block = [None] * new_capacity
        for i in range(self.size):
            new_block[i] = self.block[i]
            self.counter.steps += 1
        self.block = new_block
        self.capacity = new_capacity


def filled_array(count, value=None):
    """Make an Array that already holds `count` copies of value.
    Handy for a row of empty slots (used by CircularQueue and HashTable)."""
    result = Array(count)
    for _ in range(count):
        result.append(value)
    result.counter.reset()
    return result
