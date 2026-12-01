import unittest

from courier_planner.algorithms import dijkstra, knapsack, nearest_neighbor_route, sort_parcels


class AlgorithmTests(unittest.TestCase):
    def test_sorting_deadline_then_value(self):
        parcels = [
            {"id": "b", "deadline": "10:00", "value": 3},
            {"id": "a", "deadline": "09:00", "value": 2},
            {"id": "c", "deadline": "10:00", "value": 8},
        ]
        self.assertEqual([p["id"] for p in sort_parcels(parcels)], ["a", "c", "b"])

    def test_knapsack_optimal_subset(self):
        parcels = [
            {"id": "A", "weight": 4, "value": 7},
            {"id": "B", "weight": 5, "value": 9},
            {"id": "C", "weight": 3, "value": 5},
        ]
        chosen, value, table = knapsack(parcels, 8)
        self.assertEqual(value, 14)
        self.assertEqual({p["id"] for p in chosen}, {"B", "C"})
        self.assertEqual(table[-1][-1], 14)

    def test_dijkstra_and_path(self):
        graph = {"A": [("B", 2), ("C", 8)], "B": [("A", 2), ("C", 3)], "C": [("A", 8), ("B", 3)]}
        distances, previous = dijkstra(graph, "A")
        self.assertEqual(distances["C"], 5)
        self.assertEqual(previous["C"], "B")

    def test_nearest_neighbor_closes_tour(self):
        graph = {"D": [("A", 2), ("B", 5)], "A": [("D", 2), ("B", 2)], "B": [("D", 5), ("A", 2)]}
        route = nearest_neighbor_route(graph, "D", ["A", "B"])
        self.assertEqual(route["order"], ["D", "A", "B", "D"])
        self.assertEqual(route["distance"], 8)


if __name__ == "__main__":
    unittest.main()
