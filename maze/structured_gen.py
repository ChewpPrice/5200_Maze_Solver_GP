"""Perfect-style maze generation using iterative Recursive Backtracking."""
import random
from .maze import Maze
from .random_gen import get_start_and_goal


def generate_structured_maze(rows: int, cols: int, seed: int | None = None) -> Maze:
    if rows < 5 or cols < 5:
        raise ValueError("Maze must be at least 5 x 5.")
    rng = random.Random(seed)
    grid = [[1 for _ in range(cols)] for _ in range(rows)]
    start, goal = get_start_and_goal(rows, cols)
    grid[start[0]][start[1]] = 0
    stack = [start]
    directions = [(-2, 0), (2, 0), (0, -2), (0, 2)]
    while stack:
        r, c = stack[-1]
        candidates = []
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 1 <= nr < rows - 1 and 1 <= nc < cols - 1 and grid[nr][nc] == 1:
                candidates.append((nr, nc, dr, dc))
        if not candidates:
            stack.pop()
            continue
        nr, nc, dr, dc = rng.choice(candidates)
        grid[r + dr // 2][c + dc // 2] = 0
        grid[nr][nc] = 0
        stack.append((nr, nc))
    # The selected odd-index goal is part of the carved region.
    if grid[goal[0]][goal[1]] == 1:
        raise RuntimeError("Structured generator did not carve the selected goal.")
    return Maze(grid, start, goal)
