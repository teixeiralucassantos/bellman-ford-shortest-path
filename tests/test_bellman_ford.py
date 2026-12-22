import random

import pytest

from bellman_ford_shortest_path import NegativeCycleError, reconstruct_path, shortest_paths


def _floyd_warshall(vertices: list, edges: list[tuple]) -> dict:
    distance = {u: {v: float("inf") for v in vertices} for u in vertices}
    for v in vertices:
        distance[v][v] = 0
    for u, v, weight in edges:
        if weight < distance[u][v]:
            distance[u][v] = weight
    for k in vertices:
        for i in vertices:
            for j in vertices:
                if distance[i][k] + distance[k][j] < distance[i][j]:
                    distance[i][j] = distance[i][k] + distance[k][j]
    return distance


class TestKnownExamples:
    def test_a_graph_with_a_negative_edge_but_no_negative_cycle(self):
        vertices = ["A", "B", "C", "D", "E"]
        edges = [
            ("A", "B", -1), ("A", "C", 4), ("B", "C", 3), ("B", "D", 2),
            ("B", "E", 2), ("D", "B", 1), ("E", "D", -3), ("D", "C", 5),
        ]
        distances, _ = shortest_paths(vertices, edges, "A")
        assert distances == {"A": 0, "B": -1, "C": 2, "D": -2, "E": 1}

    def test_path_reconstruction_matches_the_computed_distance(self):
        vertices = ["A", "B", "C", "D", "E"]
        edges = [
            ("A", "B", -1), ("A", "C", 4), ("B", "C", 3), ("B", "D", 2),
            ("B", "E", 2), ("D", "B", 1), ("E", "D", -3), ("D", "C", 5),
        ]
        distances, predecessors = shortest_paths(vertices, edges, "A")
        path = reconstruct_path(predecessors, "A", "D")
        assert path == ["A", "B", "E", "D"]
        total_weight = sum(
            weight for u, v, weight in edges
            for a, b in zip(path, path[1:]) if (u, v) == (a, b)
        )
        assert total_weight == distances["D"]

    def test_an_unreachable_vertex_has_infinite_distance_and_no_path(self):
        vertices = ["A", "B", "C"]
        edges = [("A", "B", 1)]
        distances, predecessors = shortest_paths(vertices, edges, "A")
        assert distances["C"] == float("inf")
        assert reconstruct_path(predecessors, "A", "C") is None

    def test_the_source_vertex_has_zero_distance_to_itself(self):
        vertices = ["A", "B"]
        edges = [("A", "B", 5)]
        distances, predecessors = shortest_paths(vertices, edges, "A")
        assert distances["A"] == 0
        assert reconstruct_path(predecessors, "A", "A") == ["A"]


class TestNegativeCycleDetection:
    def test_a_negative_cycle_reachable_from_the_source_is_detected(self):
        vertices = ["A", "B", "C"]
        edges = [("A", "B", 1), ("B", "C", -1), ("C", "A", -1)]
        with pytest.raises(NegativeCycleError):
            shortest_paths(vertices, edges, "A")

    def test_a_negative_cycle_not_reachable_from_the_source_is_not_detected(self):
        """A negative cycle that the source can't actually reach
        should not raise - correctness here is about paths from
        the source, not about every cycle anywhere in the graph."""
        vertices = ["A", "B", "C", "D"]
        edges = [("A", "B", 1), ("C", "D", -1), ("D", "C", -1)]
        distances, _ = shortest_paths(vertices, edges, "A")
        assert distances["B"] == 1
        assert distances["C"] == float("inf")


class TestRandomStressAgainstFloydWarshall:
    def test_many_random_all_positive_graphs_match_floyd_warshall(self):
        """The core correctness property: on graphs with no
        negative cycles (guaranteed here by using only positive
        weights), Bellman-Ford's computed distances from every
        possible source must exactly match an independently
        implemented Floyd-Warshall all-pairs shortest path - a
        different algorithm entirely, which is what makes agreement
        between them meaningful rather than two implementations of
        the same mistake happening to coincide."""
        rng = random.Random(1)
        for _ in range(200):
            n = rng.randint(2, 6)
            vertices = list(range(n))
            edges = [
                (u, v, rng.randint(1, 10))
                for u in vertices
                for v in vertices
                if u != v and rng.random() < 0.3
            ]
            reference = _floyd_warshall(vertices, edges)
            for source in vertices:
                distances, _ = shortest_paths(vertices, edges, source)
                for v in vertices:
                    assert distances[v] == reference[source][v]
