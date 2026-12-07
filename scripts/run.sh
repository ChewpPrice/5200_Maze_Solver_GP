#!/usr/bin/env bash

# Maze Solver launcher
# Run from the project root or from this script's directory.

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR" || exit 1

PYTHON_BIN="${PYTHON_BIN:-python3}"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
    PYTHON_BIN="python"
fi

printf "================================\n"
printf "       MAZE SOLVER\n"
printf "================================\n"
echo "1. Text-based solver"
echo "2. Graphical visualizer"
echo "3. Run benchmark"
echo "4. Exit"
echo

read -r -p "Select an option: " choice

case "$choice" in
    1)
        "$PYTHON_BIN" maze_solver.py
        ;;
    2)
        if ! "$PYTHON_BIN" -c "import pygame" >/dev/null 2>&1; then
            echo "Pygame is not installed."
            echo "Run: bash scripts/install_visualizer.sh"
            exit 1
        fi

        "$PYTHON_BIN" maze_solver.py --visual
        ;;
    3)
        "$PYTHON_BIN" -m benchmarks.run_bench
        ;;
    4)
        echo "Exiting."
        exit 0
        ;;
    *)
        echo "Invalid selection."
        exit 1
        ;;
esac
