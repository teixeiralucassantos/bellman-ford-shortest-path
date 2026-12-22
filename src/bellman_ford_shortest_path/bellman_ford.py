"""Bellman-Ford shortest paths, built from scratch: finds the
shortest path from a source to every other vertex in a weighted
directed graph, correctly handling negative edge weights (which
Dijkstra's algorithm cannot) by relaxing every edge up to V-1 times
and then running one more pass to detect a negative-weight cycle,
which would make "shortest path" undefined in the first place."""

from __future__ import annotations

__all__ = ["NegativeCycleError", "shortest_paths"]


class NegativeCycleError(ValueError):
    pass


def shortest_paths(
    vertices: list,
    edges: list[tuple],
    source,
) -> tuple[dict, dict]:
    """Returns `(distances, predecessors)` for the shortest path
    from `source` to every vertex in `vertices`, given `edges` as
    (from_vertex, to_vertex, weight) tuples.

    `distances[v]` is the shortest known distance from `source` to
    `v` (float('inf') if `v` is unreachable). `predecessors[v]` is
    the vertex just before `v` on that shortest path (`None` for
    `source` itself or an unreachable vertex) - following these
    backward from any vertex reconstructs the actual path.

    Relaxing every edge means checking whether going from its
    source through that edge gives a shorter path to its
    destination than what's currently known, and updating if so.
    Any shortest path in a graph with V vertices uses at most V-1
    edges (a path reusing a vertex would contain a cycle, which
    could only help if it had negative total weight - checked
    separately below), so V-1 full passes over every edge are
    always enough to let the shortest distance propagate from the
    source to every vertex that any shortest path could reach.

    A V-th pass that still finds an edge to relax means some
    vertex's distance could still be decreased - which is only
    possible if a negative-weight cycle is reachable from the
    source, since every legitimate shortest path was already
    guaranteed to stabilize within V-1 passes.
    """
    distances = {v: float("inf") for v in vertices}
    predecessors = {v: None for v in vertices}
    distances[source] = 0

    for _ in range(len(vertices) - 1):
        changed = False
        for u, v, weight in edges:
            if distances[u] != float("inf") and distances[u] + weight < distances[v]:
                distances[v] = distances[u] + weight
                predecessors[v] = u
                changed = True
        if not changed:
            # No edge could be relaxed this pass, so every distance
            # has already stabilized - every later pass would be
            # redundant.
            break

    for u, v, weight in edges:
        if distances[u] != float("inf") and distances[u] + weight < distances[v]:
            raise NegativeCycleError(
                "graph contains a negative-weight cycle reachable from the source"
            )

    return distances, predecessors


def reconstruct_path(predecessors: dict, source, target) -> list | None:
    """Walks `predecessors` backward from `target` to `source`,
    returning the path as a list from source to target, or `None`
    if `target` is unreachable (has no predecessor and isn't the
    source itself)."""
    if target not in predecessors:
        return None
    if target != source and predecessors[target] is None:
        return None

    path = [target]
    while path[-1] != source:
        previous = predecessors[path[-1]]
        if previous is None:
            return None
        path.append(previous)

    path.reverse()
    return path
