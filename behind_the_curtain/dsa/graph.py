"""
graph.py - A graph with named vertices, stored as adjacency lists.

A graph is a set of vertices (rooms, suspects) joined by edges (doors,
relationships). An edge can have a weight, e.g. the metres between rooms.

How it is stored
  names      Array      vertex number -> name
  numbers    HashTable  name -> vertex number (O(1) lookup)
  adjacency  Array      vertex number -> SinglyLinkedList of the Edges
                        leaving that vertex (its "adjacency list")

Game use: the suspect relationship network and the museum room map.

Algorithms (V = number of vertices, E = number of edges)
  bfs            breadth-first: nearest vertices first, using our Queue    O(V + E)
  dfs            depth-first: follow one route as deep as it goes, then
                 back up and try the next (recursion)                     O(V + E)
  bfs_path       the route with the FEWEST edges                          O(V + E)
  shortest_path  Dijkstra: the route with the smallest TOTAL WEIGHT,
                 using our PriorityQueue (weights must not be negative)   O((V + E) log V)
"""

from dsa.array import Array, filled_array
from dsa.counter import StepCounter
from dsa.hash_table import HashTable
from dsa.heap import PriorityQueue
from dsa.linked_lists import SinglyLinkedList
from dsa.stack_queue import Queue, Stack

INFINITY = float("inf")     # "not reached yet"


class Edge:
    """A link to another vertex, with a weight."""

    def __init__(self, target, weight):
        self.target = target    # vertex number at the other end
        self.weight = weight


class PathResult:
    """What a path search found."""

    def __init__(self):
        self.path = Array()     # vertex names from start to goal (empty if none)
        self.distance = INFINITY

    def found(self):
        return self.path.size > 0

    def __str__(self):
        if not self.found():
            return "no path"
        text = ""
        for name in self.path:
            if text != "":
                text += " -> "
            text += str(name)
        return text + "  (distance " + str(self.distance) + ")"


class Graph:
    """Undirected by default. Graph(directed=True) makes one-way edges."""

    def __init__(self, directed=False):
        self.directed = directed
        self.names = Array()
        self.numbers = HashTable()
        self.adjacency = Array()
        self.edge_count = 0
        self.counter = StepCounter()

    # ----- building -----

    def add_vertex(self, name):
        """Add a vertex if it is new. Returns its number either way."""
        number = self.numbers.get(name)
        if number is not None:
            return number
        number = self.names.size
        self.names.append(name)
        self.adjacency.append(SinglyLinkedList())
        self.numbers.put(name, number)
        return number

    def add_edge(self, first, second, weight=1):
        """Join two vertices (adding them if new). In an undirected graph the
        edge is stored in both adjacency lists, so it works both ways."""
        a = self.add_vertex(first)
        b = self.add_vertex(second)
        self.adjacency.get(a).add_last(Edge(b, weight))
        if not self.directed:
            self.adjacency.get(b).add_last(Edge(a, weight))
        self.edge_count += 1

    # ----- simple questions -----

    def vertex_count(self):
        return self.names.size

    def has_vertex(self, name):
        return self.numbers.contains(name)

    def has_edge(self, first, second):
        if not self.has_vertex(first) or not self.has_vertex(second):
            return False
        target = self.numbers.get(second)
        for edge in self.adjacency.get(self.numbers.get(first)):
            if edge.target == target:
                return True
        return False

    def neighbours(self, name):
        """Names of the vertices that name's edges lead to, as an Array."""
        result = Array()
        number = self.numbers.get(name)
        if number is None:
            return result
        for edge in self.adjacency.get(number):
            result.append(self.names.get(edge.target))
        return result

    # ----- breadth-first and depth-first search -----

    def bfs(self, start):
        """Visit vertices nearest-first. Returns names in visit order.
        A Queue holds the vertices that are found but not yet visited."""
        order = Array()
        if not self.has_vertex(start):
            return order
        seen = filled_array(self.vertex_count(), False)
        waiting = Queue()
        first = self.numbers.get(start)
        seen.set(first, True)
        waiting.enqueue(first)
        while not waiting.is_empty():
            current = waiting.dequeue()
            order.append(self.names.get(current))
            self.counter.steps += 1             # visit a vertex
            for edge in self.adjacency.get(current):
                self.counter.steps += 1         # look along an edge
                if not seen.get(edge.target):
                    seen.set(edge.target, True)
                    waiting.enqueue(edge.target)
        return order

    def dfs(self, start):
        """Go as deep as possible before backing up. Returns names in visit
        order. Recursion does the backing up for us."""
        order = Array()
        if not self.has_vertex(start):
            return order
        seen = filled_array(self.vertex_count(), False)
        self._dfs_visit(self.numbers.get(start), seen, order)
        return order

    def _dfs_visit(self, current, seen, order):
        seen.set(current, True)
        order.append(self.names.get(current))
        self.counter.steps += 1
        for edge in self.adjacency.get(current):
            self.counter.steps += 1
            if not seen.get(edge.target):
                self._dfs_visit(edge.target, seen, order)

    # ----- paths -----

    def bfs_path(self, start, goal):
        """The route with the fewest edges (e.g. fewest rooms to walk through).
        distance = number of edges on the route."""
        result = PathResult()
        if not self.has_vertex(start) or not self.has_vertex(goal):
            return result
        source = self.numbers.get(start)
        target = self.numbers.get(goal)
        previous = filled_array(self.vertex_count(), -1)   # where we came from
        seen = filled_array(self.vertex_count(), False)
        waiting = Queue()
        seen.set(source, True)
        waiting.enqueue(source)
        while not waiting.is_empty():
            current = waiting.dequeue()
            self.counter.steps += 1
            if current == target:
                result.path = self._build_path(previous, source, target)
                result.distance = result.path.size - 1
                return result
            for edge in self.adjacency.get(current):
                self.counter.steps += 1
                if not seen.get(edge.target):
                    seen.set(edge.target, True)
                    previous.set(edge.target, current)
                    waiting.enqueue(edge.target)
        return result

    def shortest_path(self, start, goal):
        """Dijkstra's algorithm: the route with the smallest total weight.
        The PriorityQueue always hands back the closest unfinished vertex;
        once a vertex comes out, its distance is final."""
        result = PathResult()
        if not self.has_vertex(start) or not self.has_vertex(goal):
            return result
        source = self.numbers.get(start)
        target = self.numbers.get(goal)
        distance = filled_array(self.vertex_count(), INFINITY)
        previous = filled_array(self.vertex_count(), -1)
        finished = filled_array(self.vertex_count(), False)
        distance.set(source, 0)
        closest = PriorityQueue()
        closest.push(source, 0)
        while not closest.is_empty():
            current = closest.pop()
            if finished.get(current):           # an old, longer entry: skip it
                continue
            finished.set(current, True)
            self.counter.steps += 1
            if current == target:
                break
            for edge in self.adjacency.get(current):
                new_distance = distance.get(current) + edge.weight
                self.counter.comparisons += 1
                if new_distance < distance.get(edge.target):    # a shorter way
                    distance.set(edge.target, new_distance)
                    previous.set(edge.target, current)
                    closest.push(edge.target, new_distance)
        if distance.get(target) == INFINITY:
            return result
        result.path = self._build_path(previous, source, target)
        result.distance = distance.get(target)
        return result

    def _build_path(self, previous, source, target):
        """Follow the `previous` links back from target to source. That walk
        runs backwards, so a Stack turns it round (last in, first out)."""
        backwards = Stack()
        number = target
        while True:
            backwards.push(self.names.get(number))
            if number == source:
                break
            number = previous.get(number)
        path = Array()
        while not backwards.is_empty():
            path.append(backwards.pop())
        return path

    # ----- printing -----

    def __str__(self):
        """One line per vertex, e.g.  Foyer -> Library (5), Gallery (8)"""
        text = ""
        for number in range(self.names.size):
            if number > 0:
                text += "\n"
            text += str(self.names.get(number)) + " -> "
            first = True
            for edge in self.adjacency.get(number):
                if not first:
                    text += ", "
                text += str(self.names.get(edge.target)) + " (" + str(edge.weight) + ")"
                first = False
        return text
