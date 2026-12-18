"""
trees.py - Binary tree, binary search tree (BST) and AVL tree.

A tree is made of nodes. Each node has at most two children (left, right).
The top node is the root; a node with no children is a leaf. The height is
the number of levels (an empty tree has height 0, a single node height 1).

The three classes build on each other:
  BinaryTree        any binary tree: build it by hand, measure it, walk it
  BinarySearchTree  a BinaryTree that keeps keys in order (smaller left,
                    bigger right), so searching follows ONE path
  AVLTree           a BinarySearchTree that rotates nodes to stay balanced

Game use
  BinaryTree        - witness interrogation dialogue: each node is a line;
                      the left child follows choice A, the right child
                      follows choice B, and a leaf ends the conversation
  BinarySearchTree  - the case records index (insert, search, delete, traversals)
  AVLTree           - a self-balancing case index with visible rotations

Traversals (recursive; each returns an Array of node values):
  preorder    node, left, right    (dialogue reading order, copying a tree)
  inorder     left, node, right    (a BST gives its keys in sorted order)
  postorder   left, right, node    (bottom-up work, e.g. deleting a tree)
  level_order one level at a time  (uses our Queue)

A note on recursion: every level of a tree costs one nested call, and Python
allows about 1000 nested calls. That is plenty for normal trees, but a plain
BST fed sorted keys becomes a "stick" as tall as the number of keys. Keep
plain-BST experiments under about 900 keys. An AVLTree never gets that tall.
"""

from dsa.array import Array
from dsa.counter import StepCounter
from dsa.stack_queue import Queue


# ======================================================================
#  Nodes and small helpers
# ======================================================================

class TreeNode:
    """A node: a value and up to two children.
    BSTs also use `data` (the record stored with the key) and `height`."""

    def __init__(self, value, data=None):
        self.value = value
        self.data = data
        self.left = None
        self.right = None
        self.height = 1


def larger(a, b):
    """The bigger of two numbers (our own version of max)."""
    if a > b:
        return a
    return b


def height_of(node):
    """Stored height of a node; an empty spot (None) has height 0."""
    if node is None:
        return 0
    return node.height


def update_height(node):
    """A node is one level taller than its taller child."""
    node.height = 1 + larger(height_of(node.left), height_of(node.right))


def balance_factor(node):
    """Left height minus right height. AVL keeps this at -1, 0 or +1."""
    return height_of(node.left) - height_of(node.right)


# ======================================================================
#  General binary tree
# ======================================================================

class BinaryTree:
    """Any binary tree. Build it with set_root, add_left and add_right."""

    def __init__(self):
        self.root = None
        self.counter = StepCounter()

    def __len__(self):
        return self.size()

    def is_empty(self):
        return self.root is None

    def is_leaf(self, node):
        return node.left is None and node.right is None

    # ----- building by hand -----

    def set_root(self, value):
        """Start a new tree with one node. Returns that node."""
        self.root = TreeNode(value)
        return self.root

    def add_left(self, parent, value):
        """Give parent a new left child. Returns the new node."""
        parent.left = TreeNode(value)
        return parent.left

    def add_right(self, parent, value):
        """Give parent a new right child. Returns the new node."""
        parent.right = TreeNode(value)
        return parent.right

    # ----- measuring (recursive: answer for the children, then combine) -----

    def size(self):
        """Number of nodes."""
        return self._size(self.root)

    def _size(self, node):
        if node is None:
            return 0
        return 1 + self._size(node.left) + self._size(node.right)

    def height(self):
        """Number of levels."""
        return self._height(self.root)

    def _height(self, node):
        if node is None:
            return 0
        return 1 + larger(self._height(node.left), self._height(node.right))

    def count_leaves(self):
        """Number of nodes with no children (dialogue endings)."""
        return self._count_leaves(self.root)

    def _count_leaves(self, node):
        if node is None:
            return 0
        if self.is_leaf(node):
            return 1
        return self._count_leaves(node.left) + self._count_leaves(node.right)

    # ----- searching -----

    def find(self, value):
        """Depth-first search for the first node holding value, or None. O(n):
        with no ordering rule, every node may need checking."""
        return self._find(self.root, value)

    def _find(self, node, value):
        if node is None:
            return None
        self.counter.comparisons += 1
        if node.value == value:
            return node
        found = self._find(node.left, value)
        if found is not None:
            return found
        return self._find(node.right, value)

    def path_to(self, value):
        """Values from the root down to the first node holding value, as an
        Array (empty if value is missing). Game use: replaying the dialogue
        choices that led to a clue."""
        path = Array()
        self._path_to(self.root, value, path)
        return path

    def _path_to(self, node, value, path):
        """True if value is in this subtree. Adds each node to the path on the
        way down and takes it off again if that way was wrong (backtracking)."""
        if node is None:
            return False
        path.append(node.value)
        self.counter.comparisons += 1
        if node.value == value:
            return True
        if self._path_to(node.left, value, path) or self._path_to(node.right, value, path):
            return True
        path.pop()                      # not down here: backtrack
        return False

    # ----- traversals (reading everything out does not count steps) -----

    def preorder(self):
        result = Array()
        self._preorder(self.root, result)
        return result

    def _preorder(self, node, result):
        if node is None:
            return
        result.append(node.value)       # node first ...
        self._preorder(node.left, result)
        self._preorder(node.right, result)

    def inorder(self):
        result = Array()
        self._inorder(self.root, result)
        return result

    def _inorder(self, node, result):
        if node is None:
            return
        self._inorder(node.left, result)
        result.append(node.value)       # ... node in the middle ...
        self._inorder(node.right, result)

    def postorder(self):
        result = Array()
        self._postorder(self.root, result)
        return result

    def _postorder(self, node, result):
        if node is None:
            return
        self._postorder(node.left, result)
        self._postorder(node.right, result)
        result.append(node.value)       # ... node last

    def level_order(self):
        """Top level first, left to right. A Queue keeps the waiting nodes."""
        result = Array()
        if self.root is None:
            return result
        waiting = Queue()
        waiting.enqueue(self.root)
        while not waiting.is_empty():
            node = waiting.dequeue()
            result.append(node.value)
            if node.left is not None:
                waiting.enqueue(node.left)
            if node.right is not None:
                waiting.enqueue(node.right)
        return result


# ======================================================================
#  Binary search tree
# ======================================================================

class BinarySearchTree(BinaryTree):
    """
    A BinaryTree with one rule: keys in a node's LEFT subtree are smaller
    than the node's key, and keys in its RIGHT subtree are bigger.
    So a search only walks ONE path down from the root.

    A node's value is its key (what we compare); data is the record stored
    with it. Build a BST only with insert(), so the rule always holds.
    The traversals, size() and count_leaves() come from BinaryTree.

    Costs: find, insert, delete are O(h), where h is the height.
           h is about log2(n) when the tree is bushy, but n when the keys
           arrive already sorted (the tree becomes a "stick").
    """

    def __init__(self):
        super().__init__()
        self.removed = False            # set by delete()

    # ----- searching: O(h) -----

    def find(self, key):
        """Walk down from the root: left if key is smaller, right if bigger.
        Returns the node holding key, or None. (Faster than BinaryTree.find,
        because the ordering rule tells us which way to go.)"""
        node = self.root
        while node is not None:
            self.counter.comparisons += 1
            if key == node.value:
                return node
            if key < node.value:
                node = node.left
            else:
                node = node.right
            self.counter.steps += 1
        return None

    def search(self, key):
        """The data stored with key, or None if the key is missing."""
        node = self.find(key)
        if node is None:
            return None
        return node.data

    def contains(self, key):
        return self.find(key) is not None

    def search_path(self, key):
        """Keys visited while looking for key (found or not), as an Array."""
        path = Array()
        node = self.root
        while node is not None:
            path.append(node.value)
            if key == node.value:
                break
            if key < node.value:
                node = node.left
            else:
                node = node.right
        return path

    def min_key(self):
        """Smallest key: keep going left."""
        if self.root is None:
            raise IndexError("the tree is empty")
        node = self.root
        while node.left is not None:
            node = node.left
        return node.value

    def max_key(self):
        """Biggest key: keep going right."""
        if self.root is None:
            raise IndexError("the tree is empty")
        node = self.root
        while node.right is not None:
            node = node.right
        return node.value

    def height(self):
        """O(1): every node keeps its own height up to date."""
        return height_of(self.root)

    def inorder_data(self):
        """The records (data), in key order, as an Array."""
        result = Array()
        self._inorder_data(self.root, result)
        return result

    def _inorder_data(self, node, result):
        if node is None:
            return
        self._inorder_data(node.left, result)
        result.append(node.data)
        self._inorder_data(node.right, result)

    # ----- inserting: O(h) -----

    def insert(self, key, data=None):
        """Add key with its data. If key is already there, replace its data."""
        self.root = self._insert(self.root, key, data)

    def _insert(self, node, key, data):
        """Insert into the subtree starting at node. Returns the subtree's
        top node (which only changes when an AVL tree rotates)."""
        if node is None:                # found the empty spot
            self.counter.steps += 1
            return TreeNode(key, data)
        self.counter.comparisons += 1
        if key < node.value:
            node.left = self._insert(node.left, key, data)
        elif key > node.value:
            node.right = self._insert(node.right, key, data)
        else:
            node.data = data            # same key: just update the record
            return node
        return self._rebalance(node)

    # ----- deleting: O(h) -----

    def delete(self, key):
        """Remove key and its data. Returns True if the key was found."""
        self.removed = False
        self.root = self._delete(self.root, key)
        return self.removed

    def _delete(self, node, key):
        """Delete key from the subtree starting at node; return its new top."""
        if node is None:                # key is not in the tree
            return None
        self.counter.comparisons += 1
        if key < node.value:
            node.left = self._delete(node.left, key)
        elif key > node.value:
            node.right = self._delete(node.right, key)
        elif node.left is None:         # cases 1 and 2: no left child, so
            self.removed = True         # the right child (maybe None) moves up
            self.counter.steps += 1
            return node.right
        elif node.right is None:        # case 2: only a left child moves up
            self.removed = True
            self.counter.steps += 1
            return node.left
        else:                           # case 3: two children
            successor = node.right      # smallest key on the right side
            while successor.left is not None:
                successor = successor.left
                self.counter.steps += 1
            node.value = successor.value    # copy it up into this node ...
            node.data = successor.data
            node.right = self._delete(node.right, successor.value)  # ... remove the original
        return self._rebalance(node)

    def _rebalance(self, node):
        """Runs on every node on the way back up after insert or delete.
        A plain BST only refreshes the node's height. AVLTree replaces this
        one method with a version that also rotates."""
        update_height(node)
        return node


# ======================================================================
#  AVL tree
# ======================================================================

class AVLTree(BinarySearchTree):
    """
    A BinarySearchTree that keeps itself balanced.

    Insert and delete work exactly like in a BST. The only difference is
    _rebalance: on the way back up, every node checks its balance factor
    (left height - right height). If it reaches +2 or -2, rotations fix it:

      +2, left child leans left   (LL case)  rotate right at the node
      +2, left child leans right  (LR case)  rotate left at the child, then right
      -2, right child leans right (RR case)  rotate left at the node
      -2, right child leans left  (RL case)  rotate right at the child, then left

    The height stays about log2(n), so find, insert and delete are always
    O(log n). Every rotation is written to rotation_log for the screen.
    """

    def __init__(self):
        super().__init__()
        self.rotation_log = Array()     # e.g. "right rotation at 30 (LL case)"

    def _rebalance(self, node):
        update_height(node)
        balance = balance_factor(node)
        if balance > 1:                                 # left side too tall
            if balance_factor(node.left) < 0:
                node.left = self._rotate_left(node.left, "LR case, first rotation")
                return self._rotate_right(node, "LR case, second rotation")
            return self._rotate_right(node, "LL case")
        if balance < -1:                                # right side too tall
            if balance_factor(node.right) > 0:
                node.right = self._rotate_right(node.right, "RL case, first rotation")
                return self._rotate_left(node, "RL case, second rotation")
            return self._rotate_left(node, "RR case")
        return node

    def _rotate_right(self, top, reason):
        # Right rotation: the left child rises, top drops to its right.
        #          top                new_top
        #         /                   /     \
        #     new_top       ->     (left)   top
        #     /     \                       /
        #  (left)  middle               middle
        new_top = top.left
        middle = new_top.right
        new_top.right = top
        top.left = middle
        update_height(top)              # top is lower now: update it first
        update_height(new_top)
        self.counter.steps += 1
        self.rotation_log.append("right rotation at " + str(top.value) + " (" + reason + ")")
        return new_top

    def _rotate_left(self, top, reason):
        # Left rotation: the mirror image of a right rotation.
        #     top                       new_top
        #        \                      /     \
        #       new_top     ->        top    (right)
        #       /     \                 \
        #   middle   (right)           middle
        new_top = top.right
        middle = new_top.left
        new_top.left = top
        top.right = middle
        update_height(top)
        update_height(new_top)
        self.counter.steps += 1
        self.rotation_log.append("left rotation at " + str(top.value) + " (" + reason + ")")
        return new_top
