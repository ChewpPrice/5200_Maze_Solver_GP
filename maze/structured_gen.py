import random

from maze.random_gen import get_start_and_goal


def generate_structured_maze(rows, cols, seed=None):
    if rows < 5 or cols < 5:
        raise ValueError("Maze must be at least 5 x 5.")

    rng = random.Random(seed)
    maze = [[1 for _ in range(cols)] for _ in range(rows)]
    start, goal = get_start_and_goal(rows, cols)

    maze[start[0]][start[1]] = 0
    stack = [start]

    directions = [
        (-2, 0),  # Up
        (2, 0),   # Down
        (0, -2),  # Left
        (0, 2),   # Right
    ]

    while stack:
        current_row, current_col = stack[-1]
        neighbors = []

        for row_step, col_step in directions:
            next_row = current_row + row_step
            next_col = current_col + col_step

            if (
                1 <= next_row < rows - 1
                and 1 <= next_col < cols - 1
                and maze[next_row][next_col] == 1
            ):
                neighbors.append((next_row, next_col, row_step, col_step))

        if not neighbors:
            stack.pop()
            continue

        next_row, next_col, row_step, col_step = rng.choice(neighbors)

        wall_row = current_row + row_step // 2
        wall_col = current_col + col_step // 2

        maze[wall_row][wall_col] = 0
        maze[next_row][next_col] = 0
        stack.append((next_row, next_col))

    return maze, start, goal
