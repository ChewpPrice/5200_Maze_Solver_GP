"""Run reproducible random, structured, or combined maze experiments.

Examples:
    python -m benchmarks.run_bench --suite original
    python -m benchmarks.run_bench --suite structured
    python -m benchmarks.run_bench --suite all --include-1000
"""
import argparse
import csv
import os
import tracemalloc
from time import perf_counter

from maze import generate_random_maze, generate_structured_maze
from algorithms import bfs_search, dfs_search, astar_search

# These are the dimensions and configurations specified in the project README.
SIZES = [25, 50, 100, 250, 500]
OPTIONAL_SIZE = 1000
DENSITIES = [0.10, 0.25, 0.40, 0.50]
SEEDS = [42, 100, 200, 300, 400]
ALGORITHMS = [
    ("BFS", bfs_search, {}),
    ("DFS_A", dfs_search, {"direction_order": "A"}),
    ("DFS_B", dfs_search, {"direction_order": "B"}),
    ("A*_MANHATTAN", astar_search, {"heuristic": "manhattan"}),
    ("A*_EUCLIDEAN", astar_search, {"heuristic": "euclidean"}),
    ("A*_ZERO", astar_search, {"heuristic": "zero"}),
]


def measure(name, function, maze, **kwargs):
    tracemalloc.start()
    try:
        t0 = perf_counter()
        result = function(maze, **kwargs)
        elapsed = perf_counter() - t0
        _current, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return {
        "algorithm": name,
        "runtime_seconds": elapsed,
        "explored_nodes": result.explored_nodes,
        "discovered_nodes": result.discovered_nodes,
        "peak_memory_bytes": peak,
        "success": result.path is not None,
        "path_length_moves": result.path_length if result.path is not None else "",
    }


def _record_algorithms(rows, maze, metadata):
    """Run every algorithm against the same generated maze instance."""
    for name, function, kwargs in ALGORITHMS:
        record = measure(name, function, maze, **kwargs)
        record.update(metadata)
        rows.append(record)


def run(output, sizes=None, suite="all"):
    """Run one experiment suite and write its measurements to CSV.

    ``original`` means random-obstacle mazes using every README density.
    ``structured`` means Recursive Backtracking mazes at matching dimensions.
    ``all`` runs both experiment families.
    """
    if suite not in {"original", "structured", "all"}:
        raise ValueError("suite must be 'original', 'structured', or 'all'")
    sizes = list(SIZES if sizes is None else sizes)
    if not sizes or any(size < 5 for size in sizes):
        raise ValueError("Every maze dimension must be at least 5.")
    if len(set(sizes)) != len(sizes):
        raise ValueError("Maze dimensions must not contain duplicates.")

    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    rows = []

    for size in sizes:
        if suite in {"original", "all"}:
            for density in DENSITIES:
                for seed in SEEDS:
                    maze = generate_random_maze(size, size, density, seed=seed)
                    metadata = {
                        "maze_type": "random",
                        "rows": size,
                        "cols": size,
                        "requested_density": density,
                        "actual_density": maze.wall_density(),
                        "seed": seed,
                    }
                    _record_algorithms(rows, maze, metadata)

        if suite in {"structured", "all"}:
            for seed in SEEDS:
                maze = generate_structured_maze(size, size, seed=seed)
                metadata = {
                    "maze_type": "structured",
                    "rows": size,
                    "cols": size,
                    "requested_density": "N/A",
                    "actual_density": maze.wall_density(),
                    "seed": seed,
                }
                _record_algorithms(rows, maze, metadata)

    fields = [
        "maze_type", "rows", "cols", "requested_density", "actual_density", "seed",
        "algorithm", "runtime_seconds", "explored_nodes", "discovered_nodes",
        "peak_memory_bytes", "path_length_moves", "success",
    ]
    with open(output, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Suite '{suite}' completed: wrote {len(rows)} measurements to {output}")
    return rows


def main():
    parser = argparse.ArgumentParser(
        description="Run the original random-maze, structured-maze, or combined experiments."
    )
    parser.add_argument("--suite", choices=("original", "structured", "all"), default="all",
                        help="Experiment family to run (default: all). 'original' is the random-maze experiment.")
    parser.add_argument("--output", default="results/maze_experiments.csv",
                        help="Destination CSV file (default: results/maze_experiments.csv).")
    parser.add_argument("--sizes", nargs="+", type=int, default=None,
                        help="Override the standard dimensions (default: 25 50 100 250 500).")
    parser.add_argument("--include-1000", action="store_true",
                        help="Include the optional 1000x1000 dimension in addition to the standard sizes.")
    # Backward compatibility with the earlier benchmark runner.
    parser.add_argument("--no-structured", action="store_true",
                        help=argparse.SUPPRESS)
    args = parser.parse_args()

    sizes = list(SIZES if args.sizes is None else args.sizes)
    if args.include_1000 and OPTIONAL_SIZE not in sizes:
        sizes.append(OPTIONAL_SIZE)
    suite = "original" if args.no_structured else args.suite
    run(args.output, sizes=sizes, suite=suite)


if __name__ == "__main__":
    main()
