from collections import deque


DIRECTIONS = [
    (-1, 0),  # Up
    (0, 1),   # Right
    (1, 0),   # Down
    (0, -1),  # Left
]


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


def bfs(maze, start, goal):
    """Return a shortest path from start to goal, or None if unreachable."""
    if not _is_open(maze, start) or not _is_open(maze, goal):
        return None

    queue = deque([start])
    parent = {start: None}

    while queue:
        current = queue.popleft()

        if current == goal:
            return _build_path(parent, goal)

        row, col = current

        for row_step, col_step in DIRECTIONS:
            neighbor = (row + row_step, col + col_step)

            if neighbor not in parent and _is_open(maze, neighbor):
                parent[neighbor] = current
                queue.append(neighbor)

    return None
