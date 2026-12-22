# bellman-ford-shortest-path

Bellman-Ford shortest paths, built entirely from scratch: finds the
shortest path from a source to every vertex in a weighted directed
graph, correctly handling negative edge weights - something
Dijkstra's algorithm cannot do - and detecting a negative-weight
cycle, which would make "shortest path" undefined in the first
place.

## Decisions worth knowing

- **Every edge is relaxed in up to V-1 full passes**, because any
  shortest path in a graph with V vertices uses at most V-1 edges -
  reusing a vertex would mean the path contains a cycle, which
  could only help if that cycle had negative total weight (handled
  separately). V-1 passes over every edge are always enough to let
  the shortest distance propagate from the source to anything a
  shortest path could reach.
- **A V-th pass that still finds a relaxable edge means a negative
  cycle is reachable from the source**, since every legitimate
  shortest path is already guaranteed to have stabilized within
  V-1 passes - so a single extra pass after the main loop is all
  that's needed to detect this, rather than a separate algorithm.
- **A negative cycle that exists in the graph but can't actually be
  reached from the chosen source does not trigger detection** -
  confirmed directly in the tests and demo, since correctness here
  is specifically about paths *from the source*, not about the
  mere existence of a cycle anywhere in the graph.
- **An early-exit check skips remaining passes once a full pass
  relaxes no edges at all** - at that point every distance has
  already stabilized, so continuing would just repeat work with no
  possible effect.

## Usage

```python
from bellman_ford_shortest_path import shortest_paths, reconstruct_path

vertices = ["A", "B", "C"]
edges = [("A", "B", -1), ("B", "C", 3)]
distances, predecessors = shortest_paths(vertices, edges, "A")
reconstruct_path(predecessors, "A", "C")  # ["A", "B", "C"]
```

## Tests

`pytest` (7 tests) plus an end-to-end demo: a currency-arbitrage
scenario (negative cycles correspond to arbitrage opportunities, a
classic real-world use of this exact detection), path
reconstruction, unreachable-vertex handling, a negative cycle
unreachable from the source correctly *not* raising, and 200 random
all-positive-weight graphs with every possible source checked
against an independently implemented Floyd-Warshall all-pairs
algorithm.

- `test_many_random_all_positive_graphs_match_floyd_warshall` is
  the strongest available correctness check - agreement between two
  genuinely different algorithms (Bellman-Ford's edge relaxation vs.
  Floyd-Warshall's dynamic programming over intermediate vertices)
  is meaningful in a way that two implementations of the same idea
  agreeing would not be.

## Known limitations

- Detecting a negative cycle raises rather than returning a
  description of the cycle itself; identifying the actual vertices
  involved would need additional bookkeeping (tracking which vertex
  triggered the extra relaxation and walking predecessors from
  there) not implemented here.
- This computes single-source shortest paths; for all-pairs
  shortest paths on a graph that might have negative edges,
  Floyd-Warshall (used here only as an independent test oracle) is
  the more direct choice.
