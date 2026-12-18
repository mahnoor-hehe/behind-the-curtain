"""
tree_menu.py - Console menus and self-checks for dsa/trees.py.
Game roles: witness dialogue (binary tree), case records index (BST) and
the self-balancing index (AVL tree).
"""

from dsa.trees import BinaryTree, BinarySearchTree, AVLTree, balance_factor
from console.helpers import print_title, ask, ask_int, show_cost, tree_picture


def value_label(node):
    return str(node.value)


# ======================================================================
#  Binary tree - witness dialogue
# ======================================================================

class Line:
    """One step of the sample conversation: your question and the answer."""

    def __init__(self, code, question, answer):
        self.code = code
        self.question = question
        self.answer = answer

    def __str__(self):
        return self.code


def make_dialogue():
    talk = BinaryTree()
    start = talk.set_root(Line("D1", "Where were you at 9 pm?",
                               "At my desk by the front door, all night."))
    passed = talk.add_left(start, Line("D2", "Did anyone walk past you?",
                                       "Only Ms. Voss, around nine."))
    ticket = talk.add_right(start, Line("D3", "[Show the torn ticket]",
                                        "That ticket... it's from the east door."))
    talk.add_left(passed, Line("D4", "Was she carrying anything?",
                               "A long black case. [CLUE: black case]"))
    talk.add_right(passed, Line("D5", "Are you sure it was nine?",
                                "The clock said nine... but it had stopped."))
    talk.add_left(ticket, Line("D6", "So you left your desk?",
                               "Fine. Ten minutes, no more. [CLUE: desk empty]"))
    talk.add_right(ticket, Line("D7", "Who else uses that door?",
                                "I have nothing more to say."))
    return talk


def run_dialogue_menu():
    talk = make_dialogue()
    here = talk.root                    # the node the conversation is at
    while True:
        print_title("BINARY TREE  |  witness dialogue (left = choice a, right = choice b)")
        print(tree_picture(talk.root, value_label))
        print(f"  size={talk.size()}  height={talk.height()}  endings (leaves)={talk.count_leaves()}")
        print()
        print(f"  [{here.value.code}] Guard: \"{here.value.answer}\"")
        if talk.is_leaf(here):
            print("  (end of this conversation)")
        if here.left is not None:
            print("  a  " + here.left.value.question)
        if here.right is not None:
            print("  b  " + here.right.value.question)
        print("  p  path so far   t  traversals   r  restart   0  back")
        choice = ask("Choose").lower()
        if choice == "0":
            return
        talk.counter.reset()
        if choice == "a" and here.left is not None:
            here = here.left
        elif choice == "b" and here.right is not None:
            here = here.right
        elif choice == "r":
            here = talk.root
        elif choice == "p":
            print("  path from the root: " + str(talk.path_to(here.value)))
            show_cost(talk.counter)
        elif choice == "t":
            print("  preorder    : " + str(talk.preorder()))
            print("  inorder     : " + str(talk.inorder()))
            print("  postorder   : " + str(talk.postorder()))
            print("  level order : " + str(talk.level_order()))
        else:
            print("  Unknown choice.")


# ======================================================================
#  BST and AVL tree - case records index
# ======================================================================

def new_index(use_avl):
    if use_avl:
        return AVLTree()
    return BinarySearchTree()


def make_index(use_avl):
    """Sample case records, keyed by record number."""
    index = new_index(use_avl)
    index.insert(50, "Museum floor plan")
    index.insert(30, "Guard rota")
    index.insert(70, "Insurance claim")
    index.insert(20, "Alarm log")
    index.insert(40, "Ticket stubs")
    index.insert(60, "Taxi receipts")
    index.insert(80, "Phone records")
    return index


def print_rotations(index):
    if index.rotation_log.size == 0:
        print("  no rotations needed")
    for line in index.rotation_log:
        print("  rotation: " + line)
    index.rotation_log.clear()


def run_search_tree_menu(use_avl):
    index = make_index(use_avl)
    if use_avl:
        title = "AVL TREE  |  self-balancing case records index"
        index.rotation_log.clear()
    else:
        title = "BINARY SEARCH TREE  |  case records index"
    while True:
        print_title(title)
        print(tree_picture(index.root, value_label))
        print(f"  size={index.size()}  height={index.height()}")
        print("  1 insert   2 search   3 delete   4 traversals   5 min and max")
        print("  6 insert many keys in sorted order (watch the height)   7 empty the tree   0 back")
        choice = ask("Choose")
        if choice == "0":
            return
        index.counter.reset()
        if choice == "1":
            key = ask_int("Record number")
            index.insert(key, ask("Record title"))
        elif choice == "2":
            key = ask_int("Record number")
            node = index.find(key)
            print("  path: " + str(index.search_path(key)))
            if node is None:
                print("  not in the index")
            else:
                print("  found: " + str(node.data))
        elif choice == "3":
            if not index.delete(ask_int("Record number")):
                print("  not in the index")
        elif choice == "4":
            print("  inorder (sorted) : " + str(index.inorder()))
            print("  preorder         : " + str(index.preorder()))
            print("  postorder        : " + str(index.postorder()))
            print("  level order      : " + str(index.level_order()))
            print("  records in order : " + str(index.inorder_data()))
            continue
        elif choice == "5":
            if index.is_empty():
                print("  the index is empty")
            else:
                print(f"  smallest key={index.min_key()}  biggest key={index.max_key()}")
            continue
        elif choice == "6":
            first = ask_int("First key")
            count = ask_int("How many keys (up to 500)")
            if count > 500:
                count = 500
            for key in range(first, first + count):
                index.insert(key, "record " + str(key))
            print(f"  inserted {count} keys; the height is now {index.height()}")
        elif choice == "7":
            index = new_index(use_avl)
            continue
        else:
            print("  Unknown choice.")
            continue
        if use_avl and choice != "2":   # searching never rotates
            print_rotations(index)
        show_cost(index.counter)


def run_bst_menu():
    run_search_tree_menu(False)


def run_avl_menu():
    run_search_tree_menu(True)


# ======================================================================
#  Self-checks
# ======================================================================

def run_checks(report):
    check_binary_tree(report)
    check_bst(report)
    check_avl(report)


def check_binary_tree(report):
    report.section("Binary tree")
    talk = make_dialogue()
    report.check("size, height and leaves",
                 talk.size() == 7 and talk.height() == 3 and talk.count_leaves() == 4)
    report.check("preorder: node, left, right",
                 str(talk.preorder()) == "[D1, D2, D4, D5, D3, D6, D7]")
    report.check("inorder: left, node, right",
                 str(talk.inorder()) == "[D4, D2, D5, D1, D6, D3, D7]")
    report.check("postorder: left, right, node",
                 str(talk.postorder()) == "[D4, D5, D2, D6, D7, D3, D1]")
    report.check("level order: one level at a time",
                 str(talk.level_order()) == "[D1, D2, D3, D4, D5, D6, D7]")
    clue = talk.root.right.left.value
    report.check("path_to finds the choices leading to a node (backtracking)",
                 str(talk.path_to(clue)) == "[D1, D3, D6]")
    report.check("find returns None for a missing value", talk.find("nothing") is None)
    empty = BinaryTree()
    report.check("an empty tree has size 0 and height 0",
                 empty.size() == 0 and empty.height() == 0 and empty.preorder().size == 0)


def check_bst(report):
    report.section("Binary search tree")
    index = make_index(False)
    report.check("inorder gives the keys in sorted order",
                 str(index.inorder()) == "[20, 30, 40, 50, 60, 70, 80]")
    report.check("search returns the stored record", index.search(60) == "Taxi receipts")
    report.check("search gives None for a missing key", index.search(65) is None)
    report.check("search follows one path", str(index.search_path(60)) == "[50, 70, 60]")
    index.counter.reset()
    index.find(80)
    report.check("finding a key 3 levels down costs 3 comparisons",
                 index.counter.comparisons == 3)
    report.check("min_key and max_key", index.min_key() == 20 and index.max_key() == 80)

    index.delete(20)                    # a leaf
    report.check("delete a leaf", str(index.inorder()) == "[30, 40, 50, 60, 70, 80]")
    index.delete(30)                    # one child (40)
    report.check("delete a node with one child (the child moves up)",
                 str(index.inorder()) == "[40, 50, 60, 70, 80]" and index.root.left.value == 40)
    index.delete(50)                    # two children: 60 takes its place
    report.check("delete a node with two children (successor moves up)",
                 index.root.value == 60 and str(index.inorder()) == "[40, 60, 70, 80]")
    report.check("delete gives False for a missing key", not index.delete(99))
    index.insert(70, "Updated claim")
    report.check("insert on an existing key updates its record",
                 index.search(70) == "Updated claim" and index.size() == 4)

    stick = BinarySearchTree()
    for key in range(1, 51):
        stick.insert(key)
    report.check("50 sorted keys make a BST 50 levels tall (a stick)", stick.height() == 50)
    stick.counter.reset()
    stick.find(50)
    report.check("finding the last key in the stick costs 50 comparisons (O(n))",
                 stick.counter.comparisons == 50)


def all_balanced(node):
    """True if every node's balance factor is -1, 0 or +1."""
    if node is None:
        return True
    if balance_factor(node) < -1 or balance_factor(node) > 1:
        return False
    return all_balanced(node.left) and all_balanced(node.right)


def check_avl(report):
    report.section("AVL tree")
    cases = (("LL", (30, 20, 10), 1), ("RR", (10, 20, 30), 1),
             ("LR", (30, 10, 20), 2), ("RL", (10, 30, 20), 2))
    for name, keys, rotations in cases:
        tree = AVLTree()
        for key in keys:
            tree.insert(key)
        report.check(f"{name} case: {rotations} rotation(s), 20 ends up at the root",
                     tree.root.value == 20 and tree.rotation_log.size == rotations
                     and tree.height() == 2)

    tall = AVLTree()
    for key in range(1, 51):
        tall.insert(key)
    report.check("50 sorted keys stay balanced (height 6, not 50)",
                 tall.height() == 6 and all_balanced(tall.root))
    tall.counter.reset()
    tall.find(50)
    report.check("finding the last key costs at most 6 comparisons (O(log n))",
                 tall.counter.comparisons <= 6)
    for key in range(1, 41):
        tall.delete(key)
    report.check("deleting 40 keys keeps the tree balanced and sorted",
                 all_balanced(tall.root)
                 and str(tall.inorder()) == "[41, 42, 43, 44, 45, 46, 47, 48, 49, 50]")
