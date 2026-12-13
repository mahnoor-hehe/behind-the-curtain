"""
hash_table.py - Our own hash table (we never use Python's dict or hash()).

Game use: fast lookup of suspects and evidence by ID, e.g. "S01" -> Clara.

How it works
  * The table is an Array of buckets.
  * hash_key() turns a key into a bucket number, so we can jump straight
    to the right bucket instead of searching every item.
  * Two different keys can land in the same bucket. That is a COLLISION.
    We handle it with "separate chaining": each bucket holds a small
    linked chain of HashNodes, and we walk that short chain.
  * The load factor is size / capacity. When it goes above MAX_LOAD the
    table doubles its buckets and re-hashes every key, so chains stay short.

Costs
  put, get, remove, contains ..... O(1) on average
                                   (O(n) worst case if every key collided)
  resize ......................... O(n), but rare
"""

from dsa.array import Array, filled_array
from dsa.counter import StepCounter

MAX_LOAD = 0.75     # grow when size / capacity goes above this


class HashNode:
    """One key -> value pair inside a bucket's chain."""

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.next = None


def hash_key(key, capacity):
    """
    Our own hash function. The key is turned into text, then every
    character is mixed into one number (a "polynomial rolling hash").
    % capacity squeezes that number into a bucket from 0 to capacity - 1.
    The same key always gives the same bucket.
    """
    text = str(key)
    number = 0
    for character in text:
        number = (number * 31 + ord(character)) % 1000000007
    return number % capacity


class HashTable:
    """Key -> value storage with separate chaining and automatic resizing."""

    def __init__(self, capacity=8):
        if capacity < 1:
            capacity = 1
        self.capacity = capacity
        self.size = 0
        self.buckets = filled_array(capacity)   # each slot: None or a chain
        self.counter = StepCounter()

    def __len__(self):
        return self.size

    def is_empty(self):
        return self.size == 0

    def load_factor(self):
        return self.size / self.capacity

    # ----- main operations -----

    def put(self, key, value):
        """Add a key -> value pair, or update the value if the key exists."""
        index = hash_key(key, self.capacity)
        node = self._find_in_bucket(index, key)
        if node is not None:
            node.value = value              # key already there: update it
            self.counter.steps += 1
            return
        new_node = HashNode(key, value)
        new_node.next = self.buckets.get(index)  # join the front of the chain
        self.buckets.set(index, new_node)
        self.size += 1
        self.counter.steps += 1
        if self.load_factor() > MAX_LOAD:
            self._resize(self.capacity * 2)

    def get(self, key, default=None):
        """Return the value stored for key, or default if it is missing."""
        node = self._find_in_bucket(hash_key(key, self.capacity), key)
        if node is None:
            return default
        return node.value

    def contains(self, key):
        return self._find_in_bucket(hash_key(key, self.capacity), key) is not None

    def remove(self, key):
        """Remove key and its value. Returns True if the key was found."""
        index = hash_key(key, self.capacity)
        before = None
        node = self.buckets.get(index)
        while node is not None:
            self.counter.comparisons += 1
            if node.key == key:
                if before is None:          # it was first in the chain
                    self.buckets.set(index, node.next)
                else:
                    before.next = node.next
                self.size -= 1
                self.counter.steps += 1
                return True
            before = node
            node = node.next
            self.counter.steps += 1
        return False

    def clear(self):
        for index in range(self.capacity):
            self.buckets.set(index, None)
        self.size = 0

    # ----- getting everything out (no step counting) -----

    def keys(self):
        """All keys, bucket by bucket, in one of our Arrays."""
        result = Array(self.size)
        for index in range(self.capacity):
            node = self.buckets.get(index)
            while node is not None:
                result.append(node.key)
                node = node.next
        return result

    def values(self):
        """All values, bucket by bucket, in one of our Arrays."""
        result = Array(self.size)
        for index in range(self.capacity):
            node = self.buckets.get(index)
            while node is not None:
                result.append(node.value)
                node = node.next
        return result

    # ----- bucket details (for the console and the hash bucket view) -----

    def bucket_length(self, index):
        """How many nodes are chained in bucket number index."""
        length = 0
        node = self.buckets.get(index)
        while node is not None:
            length += 1
            node = node.next
        return length

    def count_collisions(self):
        """How many keys share a bucket with another key right now
        (a bucket holding k keys adds k - 1)."""
        total = 0
        for index in range(self.capacity):
            length = self.bucket_length(index)
            if length > 1:
                total += length - 1
        return total

    def bucket_text(self, index):
        """One bucket as text, e.g. 'S09: Leo -> S01: Clara'."""
        node = self.buckets.get(index)
        if node is None:
            return "(empty)"
        text = ""
        while node is not None:
            text += str(node.key) + ": " + str(node.value)
            if node.next is not None:
                text += " -> "
            node = node.next
        return text

    def __str__(self):
        text = "{"
        first = True
        for index in range(self.capacity):
            node = self.buckets.get(index)
            while node is not None:
                if not first:
                    text += ", "
                text += str(node.key) + ": " + str(node.value)
                first = False
                node = node.next
        return text + "}"

    # ----- private helpers -----

    def _find_in_bucket(self, index, key):
        """Walk one bucket's chain looking for key. Returns the node or None."""
        node = self.buckets.get(index)
        while node is not None:
            self.counter.comparisons += 1
            if node.key == key:
                return node
            node = node.next
            self.counter.steps += 1
        return None

    def _resize(self, new_capacity):
        """Make a bigger bucket Array and move every node into it.
        Each key is re-hashed because its bucket depends on the capacity."""
        old_buckets = self.buckets
        old_capacity = self.capacity
        self.buckets = filled_array(new_capacity)
        self.capacity = new_capacity
        for index in range(old_capacity):
            node = old_buckets.get(index)
            while node is not None:
                after = node.next               # remember the rest of the chain
                new_index = hash_key(node.key, new_capacity)
                node.next = self.buckets.get(new_index)
                self.buckets.set(new_index, node)
                self.counter.steps += 1
                node = after
