
import heapq
import itertools
import math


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


def manhattan_distance(position, goal):
    """Estimate distance using four-direction movement."""
    return abs(position[0] - goal[0]) + abs(position[1] - goal[1])


def euclidean_distance(position, goal):
    """Estimate straight-line distance between two cells."""
    return math.hypot(position[0] - goal[0], position[1] - goal[1])


def zero_heuristic(position, goal):
    """Return zero, making A* behave like uniform-cost search."""
    return 0


HEURISTICS = {
    "manhattan": manhattan_distance,
    "euclidean": euclidean_distance,
    "zero": zero_heuristic,
}


def astar(maze, start, goal, heuristic="manhattan"):
    """Return a shortest path using A*, or None if no path exists.

    The maze uses 0 for open cells and 1 for walls. The heuristic can be
    "manhattan", "euclidean", or "zero".
    """
    if not isinstance(heuristic, str) or heuristic.lower() not in HEURISTICS:
        choices = ", ".join(HEURISTICS)
        raise ValueError(f"heuristic must be one of: {choices}.")

    if not _is_open(maze, start) or not _is_open(maze, goal):
        return None

    estimate = HEURISTICS[heuristic.lower()]
    sequence = itertools.count()
    frontier = [
        (estimate(start, goal), next(sequence), 0, start)
    ]
    cost_so_far = {start: 0}
    parent = {start: None}

    while frontier:
        _, _, current_cost, current = heapq.heappop(frontier)

        # Ignore an outdated queue entry if a shorter route was found later.
        if current_cost != cost_so_far.get(current):
            continue

        if current == goal:
            return _build_path(parent, goal)

        row, col = current

        for row_step, col_step in DIRECTIONS:
            neighbor = (row + row_step, col + col_step)

            if not _is_open(maze, neighbor):
                continue

            new_cost = current_cost + 1
            if new_cost >= cost_so_far.get(neighbor, float("inf")):
                continue

            cost_so_far[neighbor] = new_cost
            parent[neighbor] = current
            priority = new_cost + estimate(neighbor, goal)
            heapq.heappush(
                frontier,
                (priority, next(sequence), new_cost, neighbor),
            )

    return None
