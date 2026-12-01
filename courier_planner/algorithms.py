"""Core algorithms used by the courier planner.

The implementations favour clarity over clever tricks so they are easy to
trace during a viva. Distances and weights are non-negative numbers.
"""
from __future__ import annotations

import heapq
from typing import Any


def sort_parcels(parcels: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return parcels in service order: earliest deadline, then higher value.

    Python's built-in Timsort is stable and runs in O(n log n) worst case.
    """
    return sorted(parcels, key=lambda p: (p["deadline"], -p["value"], p["id"]))


def knapsack(parcels: list[dict[str, Any]], capacity: int) -> tuple[list[dict[str, Any]], int, list[list[int]]]:
    """Solve the 0/1 parcel selection problem using a 2-D DP table.

    Returns (chosen parcels, total value, table). A parcel is either taken in
    full or left behind. Time: O(n * capacity); space: O(n * capacity).
    """
    if capacity < 0:
        raise ValueError("capacity must be zero or greater")
    if any(int(p["weight"]) != p["weight"] or p["weight"] < 0 for p in parcels):
        raise ValueError("parcel weights must be non-negative whole numbers")

    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i, parcel in enumerate(parcels, start=1):
        weight, value = int(parcel["weight"]), int(parcel["value"])
        for room in range(capacity + 1):
            dp[i][room] = dp[i - 1][room]
            if weight <= room:
                dp[i][room] = max(dp[i][room], dp[i - 1][room - weight] + value)

    chosen: list[dict[str, Any]] = []
    room = capacity
    for i in range(n, 0, -1):
        if dp[i][room] != dp[i - 1][room]:
            parcel = parcels[i - 1]
            chosen.append(parcel)
            room -= int(parcel["weight"])
    chosen.reverse()
    return chosen, dp[n][capacity], dp


def dijkstra(graph: dict[str, list[tuple[str, float]]], start: str) -> tuple[dict[str, float], dict[str, str | None]]:
    """Single-source shortest paths for a non-negative weighted graph.

    Returns distance and predecessor maps. Time: O((V + E) log V) with a
    binary heap; space: O(V + E).
    """
    if start not in graph:
        raise ValueError(f"unknown starting location: {start}")
    distances = {node: float("inf") for node in graph}
    previous: dict[str, str | None] = {node: None for node in graph}
    distances[start] = 0
    queue: list[tuple[float, str]] = [(0, start)]
    while queue:
        current_distance, node = heapq.heappop(queue)
        if current_distance != distances[node]:
            continue
        for neighbor, distance in graph[node]:
            candidate = current_distance + distance
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                previous[neighbor] = node
                heapq.heappush(queue, (candidate, neighbor))
    return distances, previous


def reconstruct_path(previous: dict[str, str | None], start: str, end: str) -> list[str]:
    """Rebuild one shortest path from Dijkstra's predecessor map."""
    if end not in previous:
        raise ValueError(f"unknown destination: {end}")
    path: list[str] = []
    current: str | None = end
    while current is not None:
        path.append(current)
        if current == start:
            break
        current = previous[current]
    if not path or path[-1] != start:
        return []
    return list(reversed(path))


def nearest_neighbor_route(graph: dict[str, list[tuple[str, float]]], start: str,
                           destinations: list[str]) -> dict[str, Any]:
    """Build a practical TSP-style route from shortest-path distances.

    At each step, visit the as-yet-unvisited destination with the smallest
    shortest-path distance from the current stop; finally return to the depot.
    This is a heuristic, not a guaranteed optimal TSP solution.
    """
    unique_destinations = list(dict.fromkeys(destinations))
    if start not in graph:
        raise ValueError(f"unknown depot: {start}")
    for place in unique_destinations:
        if place not in graph:
            raise ValueError(f"unknown delivery location: {place}")

    order = [start]
    legs: list[dict[str, Any]] = []
    current = start
    remaining = set(unique_destinations)
    remaining.discard(start)
    total = 0.0

    while remaining:
        distances, previous = dijkstra(graph, current)
        reachable = [(distances[node], node) for node in remaining if distances[node] < float("inf")]
        if not reachable:
            raise ValueError("some delivery locations cannot be reached from the depot")
        distance, next_stop = min(reachable)
        path = reconstruct_path(previous, current, next_stop)
        legs.append({"from": current, "to": next_stop, "distance": distance, "path": path})
        total += distance
        current = next_stop
        order.append(current)
        remaining.remove(current)

    if current != start:
        distances, previous = dijkstra(graph, current)
        if distances[start] == float("inf"):
            raise ValueError("the route cannot return to the depot")
        path = reconstruct_path(previous, current, start)
        legs.append({"from": current, "to": start, "distance": distances[start], "path": path})
        total += distances[start]
        order.append(start)

    return {"order": order, "legs": legs, "distance": total}
