"""
rules_check.py - Scans every .py file in dsa/ for things our rules forbid.

Rules for the DSA library:
  * no dict, set, deque, heapq, sorted() or .sort()
  * no other built-in containers or helpers either (list(), tuple(),
    min(), max(), sum(), hash(), len() ...) and no imports such as
    collections or heapq
  * the only Python list allowed is [None] * capacity inside array.py,
    and only array.py may use [ ] indexing

How it works: Python's `ast` module turns source code into a tree of
pieces (calls, names, literals ...). We visit every piece of the tree and
report any forbidden one. You never need to change this file.
"""

import ast
import os

FORBIDDEN_CALLS = ("dict", "set", "frozenset", "list", "tuple", "sorted", "reversed",
                   "min", "max", "sum", "hash", "len", "enumerate", "zip", "map",
                   "filter", "iter", "next", "any", "all", "print", "input", "open")
FORBIDDEN_IMPORTS = ("collections", "heapq", "bisect", "itertools", "functools",
                     "copy", "queue", "array", "pygame")
FORBIDDEN_PIECES = (ast.Dict, ast.Set, ast.Tuple, ast.ListComp, ast.SetComp,
                    ast.DictComp, ast.GeneratorExp)


def dsa_folder():
    """The dsa/ folder sits next to this console/ folder."""
    console_folder = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(os.path.dirname(console_folder), "dsa")


def is_none_block(piece):
    """True for the list literal [None], as used in [None] * capacity."""
    return len(piece.elts) == 1 and getattr(piece.elts[0], "value", 0) is None


def problems_in_file(file_name, source):
    """Return a list of messages, one per forbidden piece found."""
    problems = []
    in_array_file = file_name == "array.py"
    for piece in ast.walk(ast.parse(source)):
        where = f"{file_name} line {getattr(piece, 'lineno', '?')}: "
        if isinstance(piece, FORBIDDEN_PIECES):
            problems.append(where + "uses a built-in " + type(piece).__name__)
        elif isinstance(piece, ast.List):
            if not (in_array_file and is_none_block(piece)):
                problems.append(where + "uses a Python list")
        elif isinstance(piece, ast.Subscript) and not in_array_file:
            problems.append(where + "uses [ ] indexing outside array.py")
        elif isinstance(piece, ast.Call):
            if isinstance(piece.func, ast.Name) and piece.func.id in FORBIDDEN_CALLS:
                problems.append(where + "calls " + piece.func.id + "()")
            if isinstance(piece.func, ast.Attribute) and piece.func.attr == "sort":
                problems.append(where + "calls .sort()")
        elif isinstance(piece, ast.Import):
            for alias in piece.names:
                if alias.name.split(".")[0] in FORBIDDEN_IMPORTS:
                    problems.append(where + "imports " + alias.name)
        elif isinstance(piece, ast.ImportFrom) and piece.level == 0:
            if piece.module.split(".")[0] in FORBIDDEN_IMPORTS:
                problems.append(where + "imports from " + piece.module)
    return problems


def run_checks(report):
    report.section("Rules scan of dsa/ (no forbidden built-ins)")
    folder = dsa_folder()
    for file_name in sorted(os.listdir(folder)):
        if not file_name.endswith(".py"):
            continue
        with open(os.path.join(folder, file_name), encoding="utf-8") as file:
            problems = problems_in_file(file_name, file.read())
        report.check(file_name + " follows the DSA rules", len(problems) == 0)
        for problem in problems:
            print("          " + problem)
