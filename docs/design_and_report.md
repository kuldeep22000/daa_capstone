# Mini-Courier Planner — Design and Demonstration Notes

## 1. Problem in everyday terms

A courier starts at a depot with a limited-capacity vehicle. There are parcels with different weights, values and delivery deadlines, plus a road map connecting the drop-off points. For one trip, the planner should choose a worthwhile load, prioritize urgent parcels, and suggest a feasible sequence of delivery stops.

This is a prototype for learning algorithms, not a live navigation or dispatch product. Road lengths are illustrative, and the route estimate does not include traffic or service time at each customer.

## 2. Data and system flow

The sample dataset describes a fictional Tuesday starting from Kashmere Gate. The road network is stored as an undirected weighted adjacency list when loaded. Each parcel stores:

| Field | Meaning |
|---|---|
| `id` | Unique parcel reference |
| `recipient` | Sample customer name |
| `location` | Delivery node in the road graph |
| `weight` | Whole-number load in kg |
| `value` | Dispatch value used by the packing objective |
| `deadline` | Service deadline in `HH:MM` form |

The application checks references and values, sorts all parcels, fills the box using DP, groups chosen parcels by location, and plans a closed tour from the depot.

## 3. Algorithm choices

### Parcel ordering — comparison sorting

The key is `(deadline, -value, id)`. The ID makes ties deterministic. Python's stable Timsort is **O(n log n)** in the general case and uses **O(n)** auxiliary space in the worst case. Here sorting is for a clear dispatch queue; selection itself is decided by knapsack.

### Box filling — 0/1 knapsack

For the first `i` parcels and a weight limit `w`, `DP[i][w]` stores the best value achievable. If parcel `i` is too heavy, carry forward the previous value. Otherwise choose the better of skipping it and taking it plus the best solution for the remaining capacity. Backtracking through the table recovers the chosen parcels.

- Time: **O(nW)**
- Space: **O(nW)**
- `n`: parcel count; `W`: capacity in whole-number kilograms

This is a pseudo-polynomial algorithm: its run time depends on the numeric capacity, not only on the number of parcels. The table is printed with `--table` for demonstration.

### Road paths — Dijkstra

The road map is represented by adjacency lists. Since road distances are non-negative, a min-heap Dijkstra search gives shortest distances and predecessor links from one node.

- With a binary heap: **O((V + E) log V)** time and **O(V + E)** graph/storage space.

The planner runs it as needed from the current route stop; path reconstruction shows the actual intermediate road nodes for each leg.

### Stop order — nearest-neighbor TSP approximation

Starting from the depot, visit whichever unvisited delivery location is closest by shortest-path distance, and repeat. Return to the depot at the end. If there are `k` distinct delivery locations, this simple implementation performs up to `k + 1` Dijkstra runs. It is an understandable heuristic, but TSP tour quality is not guaranteed; a different first stop or local 2-opt improvement could produce a shorter tour.

## 4. Test and performance evidence

The unit tests check the sort order, an optimal knapsack selection, a shortest-path result, and a closed approximate route. Run them with `python -m unittest discover -s tests -v`.

`benchmark.py` uses a fixed random seed, repeats each measurement five times and records the median with `time.perf_counter`. It varies parcel/graph size across 10, 30, 60 and 100. The CSV and SVG in `results/` are generated locally and should be regenerated if the code or machine changes. At these small sizes, timings are sensitive to OS scheduling and interpreter startup; use them to discuss trends, not as universal performance claims.

Likely bottlenecks and sensible next steps:

- Knapsack's capacity-sized table grows quickly; use a one-dimensional DP row when the full table is not needed for teaching.
- Cache shortest-path results from each distinct source to avoid repeating Dijkstra unnecessarily.
- For larger delivery rounds, improve the approximate tour with 2-opt or compare several starting choices.
- Add real travel-time data, service windows and traffic only after defining reliable data sources and constraints.

## 5. Demonstration walkthrough

1. Run `python -m courier_planner.cli --table`.
2. Point out that sorting makes the deadline queue visible, while DP may leave a high-value but heavy parcel behind.
3. Show the chosen parcel list and total loaded kilograms against capacity.
4. Follow a route leg: its displayed road path comes from Dijkstra; the next delivery stop comes from nearest neighbor.
5. Change one parcel value or road length in `data/sample_day.json`, rerun, and explain which result changed and why.

## 6. Limitations and honest interpretation

This is a deterministic offline demonstration. The value score is a simple input chosen for the exercise; real courier operations would need a carefully justified objective that balances deadline penalties, customer commitments and revenue. Road distances are static, roads are treated as two-way, packages are indivisible, and all selected parcels are assumed deliverable on the same trip. No shortest-tour guarantee is claimed.

## 7. Evidence to capture for submission

Before uploading to the course platform, run the CLI and tests on your own machine and capture your own screenshots showing the result and (if required) test output. Add your own name/course details and any reflection your instructor expects. The generated chart is a project artifact, but a screenshot from your own execution is the best demonstration evidence.
