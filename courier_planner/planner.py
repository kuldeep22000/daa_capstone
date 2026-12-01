"""Input loading, validation, and end-to-end planning orchestration."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .algorithms import knapsack, nearest_neighbor_route, sort_parcels


def load_data(path: str | Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    validate_data(data)
    return data


def validate_data(data: dict[str, Any]) -> None:
    required = {"depot", "capacity", "locations", "roads", "parcels"}
    missing = required - data.keys()
    if missing:
        raise ValueError(f"dataset is missing fields: {', '.join(sorted(missing))}")
    if not isinstance(data["capacity"], int) or data["capacity"] < 0:
        raise ValueError("capacity must be a non-negative integer")
    locations = set(data["locations"])
    if data["depot"] not in locations:
        raise ValueError("depot must appear in locations")
    for road in data["roads"]:
        if road["from"] not in locations or road["to"] not in locations:
            raise ValueError(f"road references an unknown location: {road}")
        if road["distance"] < 0:
            raise ValueError("road distances must be non-negative")
    ids = set()
    for parcel in data["parcels"]:
        for field in ("id", "recipient", "location", "weight", "value", "deadline"):
            if field not in parcel:
                raise ValueError(f"parcel is missing '{field}': {parcel}")
        if parcel["id"] in ids:
            raise ValueError(f"duplicate parcel id: {parcel['id']}")
        ids.add(parcel["id"])
        if parcel["location"] not in locations:
            raise ValueError(f"parcel {parcel['id']} has an unknown location")
        if parcel["weight"] < 0 or parcel["value"] < 0:
            raise ValueError("parcel weight and value must be non-negative")


def make_graph(data: dict[str, Any]) -> dict[str, list[tuple[str, float]]]:
    graph = {location: [] for location in data["locations"]}
    for road in data["roads"]:
        a, b, distance = road["from"], road["to"], float(road["distance"])
        graph[a].append((b, distance))
        graph[b].append((a, distance))
    return graph


def plan_deliveries(data: dict[str, Any]) -> dict[str, Any]:
    """Run sorting, optimal box filling, and approximate route planning."""
    priority_order = sort_parcels(data["parcels"])
    selected, total_value, dp_table = knapsack(priority_order, data["capacity"])
    graph = make_graph(data)
    stops = list(dict.fromkeys(parcel["location"] for parcel in selected))
    route = nearest_neighbor_route(graph, data["depot"], stops)
    return {
        "priority_order": priority_order,
        "selected_parcels": selected,
        "total_value": total_value,
        "total_weight": sum(parcel["weight"] for parcel in selected),
        "dp_table": dp_table,
        "route": route,
    }
