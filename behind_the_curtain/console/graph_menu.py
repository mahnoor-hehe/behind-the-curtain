"""
graph_menu.py - Console menu and self-checks for dsa/graph.py.
Game roles: the museum room map (weights = metres) and the suspect
relationship network.
"""

from dsa.graph import Graph
from console.helpers import print_title, ask, ask_int, show_cost


def make_museum():
    rooms = Graph()
    rooms.add_edge("Foyer", "Library", 5)
    rooms.add_edge("Foyer", "Gallery", 8)
    rooms.add_edge("Library", "Study", 4)
    rooms.add_edge("Gallery", "Study", 3)
    rooms.add_edge("Gallery", "Garden", 10)
    rooms.add_edge("Study", "Cellar", 6)
    rooms.add_edge("Garden", "Cellar", 2)
    rooms.add_edge("Foyer", "Cellar", 25)     # long service stairs
    return rooms


def make_network():
    people = Graph()
    people.add_edge("Clara", "Victor")
    people.add_edge("Victor", "Ada")
    people.add_edge("Ada", "Leo")
    people.add_edge("Clara", "Iris")
    people.add_edge("Iris", "Leo")
    people.add_edge("Leo", "Mara")
    people.add_edge("Otto", "Mara")
    return people


def ask_vertex(graph, prompt):
    """Ask for a vertex name; returns None (and says so) if it does not exist."""
    name = ask(prompt)
    if not graph.has_vertex(name):
        print("  No vertex called '" + name + "'. Names are case-sensitive.")
        return None
    return name


def run_menu():
    graphs = (make_museum(), make_network())
    titles = ("GRAPH  |  museum room map (weights are metres)",
              "GRAPH  |  suspect relationship network (every edge counts 1)")
    tips = ("Tip: compare 3 and 4 from Foyer to Cellar.",
            "Tip: try 3 from Clara to Mara (degrees of separation).")
    showing = 0
    while True:
        graph = graphs[showing]
        print_title(titles[showing])
        for line in str(graph).split("\n"):
            print("  " + line)
        print(f"  vertices={graph.vertex_count()}  edges={graph.edge_count}")
        print("  " + tips[showing])
        print("  1 BFS order   2 DFS order   3 fewest-edges route (BFS)")
        print("  4 shortest route by weight (Dijkstra)   5 neighbours   6 add an edge")
        print("  s switch graph   0 back")
        choice = ask("Choose").lower()
        if choice == "0":
            return
        if choice == "s":
            showing = 1 - showing
            continue
        graph.counter.reset()
        if choice == "1" or choice == "2":
            start = ask_vertex(graph, "Start at")
            if start is None:
                continue
            if choice == "1":
                print("  BFS visits: " + str(graph.bfs(start)))
            else:
                print("  DFS visits: " + str(graph.dfs(start)))
        elif choice == "3" or choice == "4":
            start = ask_vertex(graph, "From")
            if start is None:
                continue
            goal = ask_vertex(graph, "To")
            if goal is None:
                continue
            if choice == "3":
                print("  fewest edges : " + str(graph.bfs_path(start, goal)))
            else:
                print("  shortest     : " + str(graph.shortest_path(start, goal)))
        elif choice == "5":
            name = ask_vertex(graph, "Vertex")
            if name is None:
                continue
            print("  neighbours: " + str(graph.neighbours(name)))
            continue
        elif choice == "6":
            first = ask("From")
            second = ask("To")
            weight = ask_int("Weight")
            if weight < 0:
                print("  Weights must not be negative (Dijkstra needs that).")
                continue
            graph.add_edge(first, second, weight)
            continue
        else:
            print("  Unknown choice.")
            continue
        show_cost(graph.counter)


# ======================================================================
#  Self-checks
# ======================================================================

def run_checks(report):
    report.section("Graph")
    rooms = make_museum()
    report.check("8 edges joining 6 rooms", rooms.vertex_count() == 6 and rooms.edge_count == 8)
    report.check("undirected edges work both ways",
                 rooms.has_edge("Library", "Foyer") and rooms.has_edge("Foyer", "Library"))
    report.check("neighbours come from the adjacency list",
                 str(rooms.neighbours("Foyer")) == "[Library, Gallery, Cellar]")
    report.check("BFS visits nearest rooms first",
                 str(rooms.bfs("Foyer")) == "[Foyer, Library, Gallery, Cellar, Study, Garden]")
    report.check("DFS goes deep first, then backs up",
                 str(rooms.dfs("Foyer")) == "[Foyer, Library, Study, Gallery, Garden, Cellar]")

    fewest = rooms.bfs_path("Foyer", "Cellar")
    report.check("BFS route uses the fewest edges (the 25 m stairs)",
                 str(fewest.path) == "[Foyer, Cellar]" and fewest.distance == 1)
    shortest = rooms.shortest_path("Foyer", "Cellar")
    report.check("Dijkstra finds the shortest walk: 15 m via Library and Study",
                 str(shortest.path) == "[Foyer, Library, Study, Cellar]"
                 and shortest.distance == 15)
    report.check("a route to yourself has distance 0",
                 rooms.shortest_path("Study", "Study").distance == 0)
    report.check("unknown rooms give no path", not rooms.shortest_path("Foyer", "Attic").found())

    rooms.add_vertex("Attic")           # a room with no doors
    report.check("an unreachable room gives no path",
                 not rooms.shortest_path("Foyer", "Attic").found()
                 and not rooms.bfs_path("Foyer", "Attic").found())

    people = make_network()
    separation = people.bfs_path("Clara", "Mara")
    report.check("degrees of separation: Clara -> Iris -> Leo -> Mara",
                 str(separation.path) == "[Clara, Iris, Leo, Mara]" and separation.distance == 3)

    one_way = Graph(directed=True)
    one_way.add_edge("Hall", "Vault")
    report.check("a directed edge only works one way",
                 one_way.bfs_path("Hall", "Vault").found()
                 and not one_way.bfs_path("Vault", "Hall").found())
