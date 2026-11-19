DIRECTION_ORDERS = {
    "A": [
        (-1, 0),  # Up
        (0, 1),   # Right
        (1, 0),   # Down
        (0, -1),  # Left
    ],
    "B": [
        (0, 1),   # Right
        (1, 0),   # Down
        (0, -1),  # Left
        (-1, 0),  # Up
    ],
}


def _is_open(maze, position):
    row, col = position
    return (
        0 <= row < len(maze)
        and 0 <= col < len(maze[row])
        and maze[row][col] == 0
    )


def _build_path(parent, goal):
    path = []
    current = goal

    while current is not None:
        path.append(current)
        current = parent[current]

    path.reverse()
    return path


def dfs(maze, start, goal, direction_order="A"):
    """Return a path from start to goal, or None if unreachable."""
    if direction_order not in DIRECTION_ORDERS:
        raise ValueError("direction_order must be 'A' or 'B'.")

    if not _is_open(maze, start) or not _is_open(maze, goal):
        return None

    stack = [start]
    parent = {start: None}
    directions = DIRECTION_ORDERS[direction_order]

    while stack:
        current = stack.pop()

        if current == goal:
            return _build_path(parent, goal)

        row, col = current

        # Reverse the push order so the first direction is explored first.
        for row_step, col_step in reversed(directions):
            neighbor = (row + row_step, col + col_step)

            if neighbor not in parent and _is_open(maze, neighbor):
                parent[neighbor] = current
                stack.append(neighbor)

    return None