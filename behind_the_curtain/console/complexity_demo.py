"""
complexity_demo.py - "Complexity race": the same job done by different
structures, measured with the step counters. As n grows 10x, an O(n)
column grows about 10x while an O(1) column stays flat.
"""

import random

from dsa.array import Array
from dsa.counter import StepCounter
from dsa.linked_lists import SinglyLinkedList, DoublyLinkedList
from dsa.hash_table import HashTable
from dsa.searching import linear_search, binary_search
from dsa.sorting import run_sort, sort_names
from dsa.trees import BinarySearchTree, AVLTree
from console.helpers import print_title, pause

SIZES = (10, 100, 1000)


def print_row(first, second, third):
    print(f"  {str(first):>6} | {str(second):>20} | {str(third):>22}")


def race_insert_front():
    print()
    print("  RACE 1: insert one item at the FRONT")
    print_row("n", "Array steps", "Singly list steps")
    for n in SIZES:
        numbers = Array(n + 1)            # room for one more, so no resize
        chain = SinglyLinkedList()
        for i in range(n):
            numbers.append(i)
            chain.add_last(i)
        numbers.counter.reset()
        chain.counter.reset()
        numbers.insert(0, -1)
        chain.add_first(-1)
        print_row(n, numbers.counter.steps, chain.counter.steps)
    print("  The Array shifts every item right: O(n). The list relinks its head: O(1).")


def race_remove_last():
    print()
    print("  RACE 2: remove the LAST item")
    print_row("n", "Singly list steps", "Doubly list steps")
    for n in SIZES:
        single = SinglyLinkedList()
        double = DoublyLinkedList()
        for i in range(n):
            single.add_last(i)
            double.add_last(i)
        single.counter.reset()
        double.counter.reset()
        single.remove_last()
        double.remove_last()
        print_row(n, single.counter.steps, double.counter.steps)
    print("  Singly must walk to the node before the tail: O(n).")
    print("  Doubly jumps there with tail.prev: O(1).")


def race_find():
    print()
    print("  RACE 3: find the LAST item added")
    print_row("n", "Array comparisons", "Hash table comparisons")
    for n in SIZES:
        numbers = Array(n)
        table = HashTable()
        for i in range(n):
            numbers.append(i)
            table.put(i, i)
        numbers.counter.reset()
        table.counter.reset()
        numbers.index_of(n - 1)
        table.get(n - 1)
        print_row(n, numbers.counter.comparisons, table.counter.comparisons)
    print("  Linear search checks every item: O(n). Hashing jumps to one bucket: O(1).")


def race_append():
    print()
    print("  RACE 4: append n items to an Array that starts with capacity 1")
    print_row("n", "total steps", "steps per append")
    for n in SIZES:
        numbers = Array(1)
        for i in range(n):
            numbers.append(i)
        per_append = numbers.counter.steps / n
        print_row(n, numbers.counter.steps, f"{per_append:.2f}")
    print("  Resizing copies items, but the block doubles each time, so copies are")
    print("  rare. The cost per append stays near 2: amortized O(1).")


def race_sorts():
    print()
    print("  RACE 5: sort n random numbers (comparisons made by each sort)")
    print(f"  {'n':>10} | {'10':>8} | {'100':>8} | {'1000':>8}")
    originals = []
    for n in SIZES:
        numbers = Array(n)
        generator = random.Random(n)            # same numbers every run
        for _ in range(n):
            numbers.append(generator.randint(1, 9999))
        originals.append(numbers)
    for name in sort_names():
        row = f"  {name:>10}"
        for numbers in originals:
            counter = run_sort(name, numbers.copy())
            row += f" | {counter.comparisons:>8}"
        print(row)
    print("  Growing n by 10x costs bubble, selection and insertion about 100x")
    print("  (O(n^2)), but merge, quick and heap only about 15x (O(n log n)).")


def race_search():
    print()
    print("  RACE 6: search a SORTED Array for its last item")
    print_row("n", "Linear comparisons", "Binary comparisons")
    for n in SIZES:
        numbers = Array(n)
        for i in range(n):
            numbers.append(i)
        linear = StepCounter()
        binary = StepCounter()
        linear_search(numbers, n - 1, counter=linear)
        binary_search(numbers, n - 1, counter=binary)
        print_row(n, linear.comparisons, binary.comparisons)
    print("  Linear search checks every item: O(n).")
    print("  Binary search halves the range each look: O(log n).")


def race_trees():
    print()
    print("  RACE 7: insert keys 1..n IN SORTED ORDER, then find key n")
    print_row("n", "BST height / comps", "AVL height / comps")
    for n in (10, 100, 500):
        plain = BinarySearchTree()
        balanced = AVLTree()
        for key in range(1, n + 1):
            plain.insert(key)
            balanced.insert(key)
        plain.counter.reset()
        balanced.counter.reset()
        plain.find(n)
        balanced.find(n)
        print_row(n, f"{plain.height()} / {plain.counter.comparisons}",
                  f"{balanced.height()} / {balanced.counter.comparisons}")
    print("  Sorted keys turn a plain BST into a stick: O(n).")
    print("  The AVL tree rotates to stay balanced: O(log n).")


def run_demo():
    print_title("COMPLEXITY RACE  |  data structures")
    race_insert_front()
    race_remove_last()
    race_find()
    race_append()
    pause()
    print_title("COMPLEXITY RACE  |  algorithms")
    race_sorts()
    race_search()
    race_trees()
    pause()
