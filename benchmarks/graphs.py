"""Create simple performance plots from results/maze_experiments.csv.
Requires matplotlib: pip install matplotlib
Run: python -m benchmarks.graphs --input results/maze_experiments.csv
"""
import argparse
import csv
from collections import defaultdict


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="results/maze_experiments.csv")
    parser.add_argument("--output-dir", default="results/graphs")
    args = parser.parse_args()
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise SystemExit("Install matplotlib first: python -m pip install matplotlib") from exc
    with open(args.input, newline="", encoding="utf-8") as f:
        records = list(csv.DictReader(f))
    if not records:
        raise SystemExit("The CSV contains no benchmark records.")
    grouped = defaultdict(list)
    for row in records:
        key = (row["maze_type"], row["algorithm"], row["requested_density"])
        grouped[key].append(row)
    import os
    os.makedirs(args.output_dir, exist_ok=True)
    for metric, ylabel, filename in [
        ("runtime_seconds", "Runtime (seconds)", "runtime.png"),
        ("explored_nodes", "Explored nodes", "explored_nodes.png"),
        ("peak_memory_bytes", "Peak traced memory (bytes)", "memory.png"),
        ("path_length_moves", "Path length (moves)", "path_length.png"),
    ]:
        fig, ax = plt.subplots()
        plotted = False
        for (maze_type, algorithm, density), values in sorted(grouped.items()):
            usable = [(int(v["rows"]), float(v[metric])) for v in values if v[metric] != ""]
            if not usable:
                continue
            by_size = defaultdict(list)
            for size, value in usable:
                by_size[size].append(value)
            xs = sorted(by_size)
            ys = [sum(by_size[x]) / len(by_size[x]) for x in xs]
            label = f"{maze_type}/{algorithm}/density={density}"
            ax.plot(xs, ys, marker="o", label=label)
            plotted = True
        if plotted:
            ax.set_xlabel("Maze dimension (N for N x N)")
            ax.set_ylabel(ylabel)
            ax.set_title(f"{ylabel} by maze size")
            ax.grid(True, alpha=0.3)
            ax.legend(fontsize="small")
            fig.tight_layout()
            fig.savefig(os.path.join(args.output_dir, filename), dpi=160)
        plt.close(fig)
    print(f"Graphs saved under {args.output_dir}")


if __name__ == "__main__":
    main()
