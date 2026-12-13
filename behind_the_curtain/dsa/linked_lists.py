"""
linked_lists.py - Singly, doubly and circular linked lists.

A linked list is a chain of nodes. Each node is a small box holding a value
and a link to its neighbour. No Python list is used: the chain of links IS
the storage, so adding at an end never has to shift anything.

Game use
  SinglyLinkedList   - the investigation trail (places visited, in order)
  DoublyLinkedList   - clue navigation (move forward AND back)
  CircularLinkedList - cycling through evidence photos (last links to first)
"""

from dsa.array import Array
from dsa.counter import StepCounter


# ======================================================================
#  Nodes
# ======================================================================

class Node:
    """A node with one link:  value -> next"""

    def __init__(self, value):
        self.value = value
        self.next = None


class DoubleNode:
    """A node with two links:  prev <- value -> next"""

    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


# ======================================================================
#  Singly linked list
# ======================================================================

class SinglyLinkedList:
    """
    head -> A -> B -> C -> None      (tail points at C)

    Costs: add_first, add_last, remove_first ................. O(1)
           get, insert_at, remove_at, remove_last, remove,
           index_of, reverse ................................. O(n)
    """

    def __init__(self):
        self.head = None          # first node
        self.tail = None          # last node (makes add_last O(1))
        self.size = 0
        self.counter = StepCounter()

    def __len__(self):
        return self.size

    def is_empty(self):
        return self.size == 0

    # ----- adding -----

    def add_first(self, value):
        """Link a new node in front of the head. O(1)."""
        node = Node(value)
        node.next = self.head
        self.head = node
        if self.tail is None:         # the list was empty
            self.tail = node
        self.size += 1
        self.counter.steps += 1

    def add_last(self, value):
        """Link a new node after the tail. O(1)."""
        node = Node(value)
        if self.tail is None:         # the list was empty
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self.size += 1
        self.counter.steps += 1

    def insert_at(self, index, value):
        """Insert so the new value ends up at position index. O(n)."""
        if index < 0 or index > self.size:
            raise IndexError(f"insert index {index} must be between 0 and {self.size}")
        if index == 0:
            self.add_first(value)
        elif index == self.size:
            self.add_last(value)
        else:
            before = self._node_at(index - 1)
            node = Node(value)
            node.next = before.next
            before.next = node
            self.size += 1
            self.counter.steps += 1

    # ----- removing -----

    def remove_first(self):
        """Unlink the head and return its value. O(1)."""
        if self.head is None:
            raise IndexError("remove from an empty list")
        node = self.head
        self.head = node.next
        if self.head is None:         # the list is now empty
            self.tail = None
        self.size -= 1
        self.counter.steps += 1
        return node.value

    def remove_last(self):
        """Unlink the tail. O(n): links only point forward, so we must walk
        from the head to find the node just before the tail."""
        if self.head is None:
            raise IndexError("remove from an empty list")
        if self.head is self.tail:    # only one node
            return self.remove_first()
        before = self.head
        while before.next is not self.tail:
            before = before.next
            self.counter.steps += 1
        value = self.tail.value
        before.next = None
        self.tail = before
        self.size -= 1
        self.counter.steps += 1
        return value

    def remove_at(self, index):
        """Remove and return the value at position index. O(n)."""
        self._check_index(index)
        if index == 0:
            return self.remove_first()
        before = self._node_at(index - 1)
        node = before.next
        before.next = node.next
        if node is self.tail:
            self.tail = before
        self.size -= 1
        self.counter.steps += 1
        return node.value

    def remove(self, value):
        """Remove the first node holding value. Returns True if found. O(n)."""
        before = None
        node = self.head
        while node is not None:
            self.counter.comparisons += 1
            if node.value == value:
                if before is None:
                    self.head = node.next
                else:
                    before.next = node.next
                if node is self.tail:
                    self.tail = before
                self.size -= 1
                self.counter.steps += 1
                return True
            before = node
            node = node.next
            self.counter.steps += 1
        return False

    def clear(self):
        self.head = None
        self.tail = None
        self.size = 0

    # ----- reading and searching -----

    def get(self, index):
        """Return the value at position index. O(n): we walk from the head."""
        return self._node_at(index).value

    def index_of(self, value):
        """Linear search: position of the first match, or -1. O(n)."""
        node = self.head
        index = 0
        while node is not None:
            self.counter.comparisons += 1
            if node.value == value:
                return index
            node = node.next
            index += 1
            self.counter.steps += 1
        return -1

    def contains(self, value):
        return self.index_of(value) != -1

    # ----- reversing -----

    def reverse(self):
        """Flip every link so the list runs backwards. O(n)."""
        before = None
        node = self.head
        self.tail = self.head
        while node is not None:
            after = node.next         # remember the rest of the chain
            node.next = before        # flip this node's link
            before = node
            node = after
            self.counter.steps += 1
        self.head = before

    # ----- converting, looping and printing (these do not count steps) -----

    def to_array(self):
        """Copy the values, in order, into one of our Arrays."""
        result = Array(self.size)
        node = self.head
        while node is not None:
            result.append(node.value)
            node = node.next
        return result

    def __iter__(self):
        """Lets us write: for value in my_list"""
        node = self.head
        while node is not None:
            yield node.value
            node = node.next

    def __str__(self):
        if self.head is None:
            return "(empty)"
        text = ""
        node = self.head
        while node is not None:
            text += str(node.value) + " -> "
            node = node.next
        return text + "None"

    # ----- private helpers -----

    def _check_index(self, index):
        if index < 0 or index >= self.size:
            raise IndexError(f"index {index} is out of range (size is {self.size})")

    def _node_at(self, index):
        """Walk from the head to the node at position index (1 step per hop)."""
        self._check_index(index)
        node = self.head
        for _ in range(index):
            node = node.next
            self.counter.steps += 1
        return node


# ======================================================================
#  Doubly linked list
# ======================================================================

class DoublyLinkedList:
    """
    None <- A <-> B <-> C -> None      (head is A, tail is C)

    Every node knows its previous AND next node, so we can walk both ways,
    remove the tail in O(1), and remove any node we already hold in O(1).

    Costs: add_first, add_last, remove_first, remove_last,
           remove_node ........................................ O(1)
           get, insert_at, remove_at, remove, index_of ......... O(n)
    """

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
        self.counter = StepCounter()

    def __len__(self):
        return self.size

    def is_empty(self):
        return self.size == 0

    # ----- adding -----

    def add_first(self, value):
        """Link a new node in front of the head. O(1)."""
        node = DoubleNode(value)
        if self.head is None:         # the list was empty
            self.tail = node
        else:
            node.next = self.head
            self.head.prev = node
        self.head = node
        self.size += 1
        self.counter.steps += 1

    def add_last(self, value):
        """Link a new node after the tail. O(1)."""
        node = DoubleNode(value)
        if self.tail is None:         # the list was empty
            self.head = node
        else:
            node.prev = self.tail
            self.tail.next = node
        self.tail = node
        self.size += 1
        self.counter.steps += 1

    def insert_at(self, index, value):
        """Insert so the new value ends up at position index. O(n)."""
        if index < 0 or index > self.size:
            raise IndexError(f"insert index {index} must be between 0 and {self.size}")
        if index == 0:
            self.add_first(value)
        elif index == self.size:
            self.add_last(value)
        else:
            after = self._node_at(index)  # the new node goes just before this one
            before = after.prev
            node = DoubleNode(value)
            node.prev = before
            node.next = after
            before.next = node
            after.prev = node
            self.size += 1
            self.counter.steps += 1

    # ----- removing -----

    def remove_node(self, node):
        """Cut a node we already hold out of the chain. O(1).
        Its neighbours are joined to each other, then its value is returned."""
        if node.prev is None:         # node was the head
            self.head = node.next
        else:
            node.prev.next = node.next
        if node.next is None:         # node was the tail
            self.tail = node.prev
        else:
            node.next.prev = node.prev
        node.prev = None
        node.next = None
        self.size -= 1
        self.counter.steps += 1
        return node.value

    def remove_first(self):
        """Remove the head and return its value. O(1)."""
        if self.head is None:
            raise IndexError("remove from an empty list")
        return self.remove_node(self.head)

    def remove_last(self):
        """Remove the tail and return its value. O(1) thanks to tail.prev."""
        if self.tail is None:
            raise IndexError("remove from an empty list")
        return self.remove_node(self.tail)

    def remove_at(self, index):
        """Remove and return the value at position index. O(n)."""
        return self.remove_node(self._node_at(index))

    def remove(self, value):
        """Remove the first node holding value. Returns True if found. O(n)."""
        node = self.head
        while node is not None:
            self.counter.comparisons += 1
            if node.value == value:
                self.remove_node(node)
                return True
            node = node.next
            self.counter.steps += 1
        return False

    def clear(self):
        self.head = None
        self.tail = None
        self.size = 0

    # ----- reading and searching -----

    def get(self, index):
        """Return the value at position index. O(n)."""
        return self._node_at(index).value

    def index_of(self, value):
        """Linear search: position of the first match, or -1. O(n)."""
        node = self.head
        index = 0
        while node is not None:
            self.counter.comparisons += 1
            if node.value == value:
                return index
            node = node.next
            index += 1
            self.counter.steps += 1
        return -1

    def contains(self, value):
        return self.index_of(value) != -1

    # ----- converting, looping and printing (these do not count steps) -----

    def to_array(self):
        """Copy the values, in order, into one of our Arrays."""
        result = Array(self.size)
        node = self.head
        while node is not None:
            result.append(node.value)
            node = node.next
        return result

    def __iter__(self):
        """Loop from head to tail: for value in my_list"""
        node = self.head
        while node is not None:
            yield node.value
            node = node.next

    def backward(self):
        """Loop from tail to head using the prev links:
        for value in my_list.backward()"""
        node = self.tail
        while node is not None:
            yield node.value
            node = node.prev

    def __str__(self):
        if self.head is None:
            return "(empty)"
        text = "None <- "
        node = self.head
        while node is not None:
            text += str(node.value)
            if node.next is not None:
                text += " <-> "
            node = node.next
        return text + " -> None"

    # ----- private helpers -----

    def _check_index(self, index):
        if index < 0 or index >= self.size:
            raise IndexError(f"index {index} is out of range (size is {self.size})")

    def _node_at(self, index):
        """Walk to position index, starting from whichever end is closer."""
        self._check_index(index)
        if index < self.size // 2:
            node = self.head
            for _ in range(index):
                node = node.next
                self.counter.steps += 1
        else:
            node = self.tail
            for _ in range(self.size - 1 - index):
                node = node.prev
                self.counter.steps += 1
        return node


# ======================================================================
#  Circular linked list
# ======================================================================

class CircularLinkedList:
    """
    A -> B -> C -> (back to A)

    The last node links back to the first, so moving forward never ends.
    `head` is the current item (the photo on screen). `tail` is the node
    just before it, and tail.next is ALWAYS head.

    Costs: add_first, add_last, remove_first, rotate .......... O(1)
           rotate_back, remove, index_of ...................... O(n)
    """

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
        self.counter = StepCounter()

    def __len__(self):
        return self.size

    def is_empty(self):
        return self.size == 0

    # ----- adding -----

    def add_last(self, value):
        """Add value at the end of the circle (just before the head). O(1)."""
        node = self._link_new_node(value)
        self.tail = node

    def add_first(self, value):
        """Add value and make it the current item (the new head). O(1)."""
        node = self._link_new_node(value)
        self.head = node

    # ----- removing -----

    def remove_first(self):
        """Remove the current item (the head) and return its value. O(1)."""
        if self.head is None:
            raise IndexError("remove from an empty circular list")
        node = self.head
        if self.size == 1:            # removing the only node
            self.head = None
            self.tail = None
        else:
            self.head = node.next
            self.tail.next = self.head    # keep the circle closed
        self.size -= 1
        self.counter.steps += 1
        return node.value

    def remove(self, value):
        """Remove the first node holding value (searching one lap from the
        head). Returns True if found. O(n)."""
        before = self.tail
        node = self.head
        for _ in range(self.size):
            self.counter.comparisons += 1
            if node.value == value:
                if node is self.head:
                    self.remove_first()
                else:
                    before.next = node.next
                    if node is self.tail:
                        self.tail = before
                    self.size -= 1
                    self.counter.steps += 1
                return True
            before = node
            node = node.next
            self.counter.steps += 1
        return False

    def clear(self):
        self.head = None
        self.tail = None
        self.size = 0

    # ----- moving around the circle -----

    def rotate(self):
        """Move forward one place: the next node becomes the head. O(1)."""
        if self.head is None:
            raise IndexError("rotate on an empty circular list")
        self.tail = self.head
        self.head = self.head.next
        self.counter.steps += 1

    def rotate_back(self):
        """Move back one place. O(n): links only point forward, so we go
        forward (size - 1) times and end up one place behind."""
        if self.head is None:
            raise IndexError("rotate on an empty circular list")
        for _ in range(self.size - 1):
            self.rotate()

    def current(self):
        """Value of the current item (the head)."""
        if self.head is None:
            raise IndexError("the circular list is empty")
        return self.head.value

    # ----- searching -----

    def index_of(self, value):
        """How many places after the head the first match is, or -1. O(n)."""
        node = self.head
        for index in range(self.size):
            self.counter.comparisons += 1
            if node.value == value:
                return index
            node = node.next
            self.counter.steps += 1
        return -1

    def contains(self, value):
        return self.index_of(value) != -1

    # ----- converting, looping and printing (these do not count steps) -----

    def to_array(self):
        """Copy one lap of values, starting at the head, into an Array."""
        result = Array(self.size)
        for value in self:
            result.append(value)
        return result

    def __iter__(self):
        """One full lap, starting at the head (so the loop does end)."""
        node = self.head
        for _ in range(self.size):
            yield node.value
            node = node.next

    def __str__(self):
        if self.head is None:
            return "(empty)"
        text = ""
        for value in self:
            text += str(value) + " -> "
        return text + "(back to " + str(self.head.value) + ")"

    # ----- private helper -----

    def _link_new_node(self, value):
        """Put a new node between tail and head, and return it.
        add_first / add_last then decide whether it becomes head or tail."""
        node = Node(value)
        if self.head is None:         # first node points to itself
            node.next = node
            self.head = node
            self.tail = node
        else:
            node.next = self.head
            self.tail.next = node
        self.size += 1
        self.counter.steps += 1
        return node
