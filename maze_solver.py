"""Command-line entry point for the CS 5200 Maze Solver."""
import argparse
import tracemalloc
from time import perf_counter

from maze import Maze, generate_random_maze, generate_structured_maze, print_maze
from algorithms import bfs_search, dfs_search, astar_search


def run_measured(label, search_function, maze, *args, **kwargs):
    """Measure search only; generation and display happen outside this function."""
    tracemalloc.start()
    start_time = perf_counter()
    result = search_function(maze, *args, **kwargs)
    elapsed = perf_counter() - start_time
    _current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return label, result, elapsed, peak


def build_parser():
    parser = argparse.ArgumentParser(description="Generate and solve a grid maze.")
    parser.add_argument("--visual", action="store_true", help="Launch the optional Pygame visualizer")
    parser.add_argument("--include-1000", action="store_true", help="Include 1000x1000 in visualizer dimension cycling")
    parser.add_argument("--type", choices=("random", "structured"), default="random")
    parser.add_argument("--rows", type=int, default=25)
    parser.add_argument("--cols", type=int, default=25)
    parser.add_argument("--density", type=float, default=0.25, help="Random maze wall probability, 0..1")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--ensure-solvable", action="store_true", help="Carve an L-shaped route in random mazes")
    parser.add_argument("--algorithm", choices=("all", "bfs", "dfs", "astar"), default="all")
    parser.add_argument("--dfs-order", choices=("A", "B"), default="A")
    parser.add_argument("--heuristic", choices=("manhattan", "euclidean", "zero"), default="manhattan")
    parser.add_argument("--show-maze", action="store_true")
    return parser


def run_text_mode(args):
    if args.type == "random":
        maze = generate_random_maze(args.rows, args.cols, args.density, args.seed, args.ensure_solvable)
    else:
        maze = generate_structured_maze(args.rows, args.cols, args.seed)

    print(f"Maze: {maze.rows} x {maze.cols} | type={args.type} | seed={args.seed} | walls={maze.wall_density():.2f}%")
    print(f"Start: {maze.start} | Goal: {maze.goal}")
    runners = {
        "bfs": (bfs_search, (), {}),
        "dfs": (dfs_search, (), {"direction_order": args.dfs_order}),
        "astar": (astar_search, (), {"heuristic": args.heuristic}),
    }
    selected = runners if args.algorithm == "all" else {args.algorithm: runners[args.algorithm]}
    for name, (function, positional, keyword) in selected.items():
        label, result, seconds, peak = run_measured(name, function, maze, *positional, **keyword)
        valid = maze.validate_path(result.path) if result.path else False
        print(f"\n{label.upper()}: {'FOUND' if result.path else 'NO PATH'}")
        print(f"  Valid path: {valid}")
        print(f"  Path length (moves): {result.path_length if result.path else 'N/A'}")
        print(f"  Explored nodes: {result.explored_nodes}")
        print(f"  Discovered nodes: {result.discovered_nodes}")
        print(f"  Runtime: {seconds:.6f} seconds")
        print(f"  Peak traced memory: {peak / 1024:.2f} KiB")
        if args.show_maze and result.path:
            print_maze(maze, path=result.path)
    if args.show_maze and args.algorithm != "all":
        print("\nMaze layout (without path overlay):")
        print_maze(maze)


def run_visual_mode(args):
    # Import only when requested: text mode and benchmarks do not require Pygame.
    try:
        from visualizer.display import run_visualizer
    except ImportError as exc:
        raise SystemExit(
            "The graphical visualizer requires Pygame. Install it with "
            "\"python -m pip install 'pygame>=2.5.0'\" or run "
            "\"bash scripts/install_visualizer.sh\".\n"
            f"Import details: {exc}"
        ) from exc
    try:
        run_visualizer(args)
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from exc


def main():
    args = build_parser().parse_args()
    if args.visual:
        run_visual_mode(args)
    else:
        run_text_mode(args)


if __name__ == "__main__":
    main()
