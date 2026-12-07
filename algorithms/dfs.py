from .bfs import _is_open, _build_path
from .common import SearchResult

DIRECTION_ORDERS = {
    "A": [(-1, 0), (0, 1), (1, 0), (0, -1)],
    "B": [(0, 1), (1, 0), (0, -1), (-1, 0)],
}


def dfs_search(maze, start=None, goal=None, direction_order="A", on_event=None):
    if direction_order not in DIRECTION_ORDERS:
        raise ValueError("direction_order must be 'A' or 'B'.")
    grid = maze.grid if hasattr(maze, "grid") else maze
    start = maze.start if start is None and hasattr(maze, "start") else start
    goal = maze.goal if goal is None and hasattr(maze, "goal") else goal
    if start is None or goal is None:
        raise ValueError("Provide start and goal coordinates, or pass a Maze object.")
    if not _is_open(grid, start) or not _is_open(grid, goal):
        return SearchResult(None, 0, 0)
    stack, parent, explored = [start], {start: None}, 0
    if on_event is not None:
        on_event("discovered", start)
    directions = DIRECTION_ORDERS[direction_order]
    while stack:
        current = stack.pop()
        explored += 1
        if on_event is not None:
            on_event("explored", current)
        if current == goal:
            return SearchResult(_build_path(parent, goal), explored, len(parent))
        r, c = current
        for dr, dc in reversed(directions):
            nxt = (r + dr, c + dc)
            if nxt not in parent and _is_open(grid, nxt):
                parent[nxt] = current
                stack.append(nxt)
                if on_event is not None:
                    on_event("discovered", nxt)
    return SearchResult(None, explored, len(parent))


def dfs(maze, start=None, goal=None, direction_order="A"):
    """Compatibility API: return path or None."""
    return dfs_search(maze, start, goal, direction_order).path
