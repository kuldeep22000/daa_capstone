"""Friendly command-line interface for the Mini-Courier Planner."""
from __future__ import annotations

import argparse
from pathlib import Path

from .planner import load_data, plan_deliveries


def format_distance(value: float) -> str:
    return f"{value:g} km"


def show_plan(data: dict, result: dict, show_table: bool = False) -> None:
    print("\n MINI-COURIER PLANNER")
    print("=" * 48)
    print(f"Depot: {data['depot']}  |  Box limit: {data['capacity']} kg")
    print("\nPriority queue (deadline first, then parcel value):")
    for parcel in result["priority_order"]:
        print(f"  {parcel['id']:>4}  {parcel['recipient']:<16} due {parcel['deadline']:<8}"
              f" value {parcel['value']:>3}  weight {parcel['weight']} kg")

    chosen = result["selected_parcels"]
    print("\nToday's packing plan:")
    if chosen:
        for parcel in chosen:
            print(f"  ✓ {parcel['id']} — {parcel['recipient']} ({parcel['weight']} kg, value {parcel['value']})")
    else:
        print("  No parcels fit the selected box capacity.")
    print(f"  Loaded: {result['total_weight']} / {data['capacity']} kg"
          f"   |   Total value: {result['total_value']}")

    route = result["route"]
    print("\nSuggested route (nearest-neighbor approximation):")
    print("  " + " → ".join(route["order"]))
    if route["legs"]:
        for leg in route["legs"]:
            print(f"  {leg['from']} to {leg['to']}: {format_distance(leg['distance'])}"
                  f"  [{ ' → '.join(leg['path']) }]")
    else:
        print("  No delivery stops today; the courier stays at the depot.")
    print(f"  Total driving distance: {format_distance(route['distance'])}")
    if show_table:
        print("\nKnapsack DP table (rows = parcels considered, columns = capacity 0..W):")
        print("      " + " ".join(f"{c:>3}" for c in range(data["capacity"] + 1)))
        for index, row in enumerate(result["dp_table"]):
            label = "none" if index == 0 else result["priority_order"][index - 1]["id"]
            print(f"{label:>5} " + " ".join(f"{cell:>3}" for cell in row))
    print("\nNote: the route is a useful heuristic, not a proof of the shortest possible tour.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Plan parcel loading and a delivery route.")
    default_file = Path(__file__).resolve().parent.parent / "data" / "sample_day.json"
    parser.add_argument("dataset", nargs="?", default=str(default_file), help="path to a JSON dataset")
    parser.add_argument("--table", action="store_true", help="print the full knapsack DP table")
    args = parser.parse_args()
    try:
        data = load_data(args.dataset)
        show_plan(data, plan_deliveries(data), args.table)
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
