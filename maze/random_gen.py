"""Random obstacle maze generation."""
import random
from .maze import Maze


def get_start_and_goal(rows: int, cols: int):
    if rows < 5 or cols < 5:
        raise ValueError("Maze must be at least 5 x 5.")
    start = (1, 1)
    goal_row, goal_col = rows - 2, cols - 2
    if goal_row % 2 == 0:
        goal_row -= 1
    if goal_col % 2 == 0:
        goal_col -= 1
    return start, (goal_row, goal_col)


def generate_random_maze(rows: int, cols: int, obstacle_probability: float = 0.25,
                         seed: int | None = None, ensure_solvable: bool = False) -> Maze:
    if rows < 5 or cols < 5:
        raise ValueError("Maze must be at least 5 x 5.")
    if not 0 <= obstacle_probability <= 1:
        raise ValueError("Obstacle probability must be between 0 and 1.")
    rng = random.Random(seed)
    grid = [[1 if rng.random() < obstacle_probability else 0 for _ in range(cols)]
            for _ in range(rows)]
    start, goal = get_start_and_goal(rows, cols)
    grid[start[0]][start[1]] = grid[goal[0]][goal[1]] = 0
    if ensure_solvable:
        # Carve a deterministic L-shaped corridor from start to goal.
        row, col = start
        while row != goal[0]:
            grid[row][col] = 0
            row += 1
        while col != goal[1]:
            grid[row][col] = 0
            col += 1
        grid[goal[0]][goal[1]] = 0
    return Maze(grid, start, goal)


def calculate_wall_density(maze) -> float:
    grid = maze.grid if isinstance(maze, Maze) else maze
    if not grid or not grid[0] or any(len(row) != len(grid[0]) for row in grid):
        raise ValueError("Maze must be a non-empty rectangular grid.")
    if any(cell not in (0, 1) for row in grid for cell in row):
        raise ValueError("Maze cells must be 0 or 1.")
    return 100.0 * sum(cell == 1 for row in grid for cell in row) / (len(grid) * len(grid[0]))


def print_maze(maze, start=None, goal=None, path=None) -> None:
    if isinstance(maze, Maze):
        start, goal, grid = maze.start, maze.goal, maze.grid
    else:
        grid = maze
    path_cells = set(path or [])
    for r, row in enumerate(grid):
        line = []
        for c, cell in enumerate(row):
            pos = (r, c)
            line.append("S" if pos == start else "G" if pos == goal else
                        "*" if pos in path_cells else "#" if cell == 1 else ".")
        print(" ".join(line))
