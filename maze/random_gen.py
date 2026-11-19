import random


def get_start_and_goal(rows, cols):
    if rows < 5 or cols < 5:
        raise ValueError("Maze must be at least 5 x 5.")

    start = (1, 1)
    goal_row = rows - 2
    goal_col = cols - 2

    if goal_row % 2 == 0:
        goal_row -= 1
    if goal_col % 2 == 0:
        goal_col -= 1

    return start, (goal_row, goal_col)


def generate_random_maze(
    rows,
    cols,
    obstacle_probability=0.25,
    seed=None,
    ensure_solvable=False,
):
    if rows < 5 or cols < 5:
        raise ValueError("Maze must be at least 5 x 5.")
    if not 0 <= obstacle_probability <= 1:
        raise ValueError("Probability must be between 0 and 1.")

    rng = random.Random(seed)
    maze = [
        [1 if rng.random() < obstacle_probability else 0 for _ in range(cols)]
        for _ in range(rows)
    ]

    start, goal = get_start_and_goal(rows, cols)
    maze[start[0]][start[1]] = 0
    maze[goal[0]][goal[1]] = 0

    if ensure_solvable:
        row, col = start

        while row != goal[0]:
            maze[row][col] = 0
            row += 1

        while col != goal[1]:
            maze[row][col] = 0
            col += 1

        maze[goal[0]][goal[1]] = 0

    return maze, start, goal


def calculate_wall_density(maze):
    if not maze or not maze[0]:
        raise ValueError("Maze cannot be empty.")

    total_cells = sum(len(row) for row in maze)
    wall_count = sum(cell == 1 for row in maze for cell in row)
    return wall_count / total_cells * 100


def print_maze(maze, start, goal, path=None):
    path_cells = set(path or [])

    for row in range(len(maze)):
        line = []

        for col in range(len(maze[row])):
            position = (row, col)

            if position == start:
                line.append("S")
            elif position == goal:
                line.append("G")
            elif position in path_cells:
                line.append("*")
            elif maze[row][col] == 1:
                line.append("#")
            else:
                line.append(".")

        print(" ".join(line))
