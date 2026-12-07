from collections import deque
from .common import SearchResult

DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]


def _is_open(grid, position):
    r, c = position
    return 0 <= r < len(grid) and 0 <= c < len(grid[r]) and grid[r][c] == 0


def _build_path(parent, goal):
    path, current = [], goal
    while current is not None:
        path.append(current)
        current = parent[current]
    return list(reversed(path))


def bfs_search(maze, start=None, goal=None, on_event=None):
    grid = maze.grid if hasattr(maze, "grid") else maze
    start = maze.start if start is None and hasattr(maze, "start") else start
    goal = maze.goal if goal is None and hasattr(maze, "goal") else goal
    if start is None or goal is None:
        raise ValueError("Provide start and goal coordinates, or pass a Maze object.")
    if not _is_open(grid, start) or not _is_open(grid, goal):
        return SearchResult(None, 0, 0)
    queue, parent = deque([start]), {start: None}
    if on_event is not None:
        on_event("discovered", start)
    explored = 0
    while queue:
        current = queue.popleft()
        explored += 1
        if on_event is not None:
            on_event("explored", current)
        if current == goal:
            return SearchResult(_build_path(parent, goal), explored, len(parent))
        r, c = current
        for dr, dc in DIRECTIONS:
            nxt = (r + dr, c + dc)
            if nxt not in parent and _is_open(grid, nxt):
                parent[nxt] = current
                queue.append(nxt)
                if on_event is not None:
                    on_event("discovered", nxt)
    return SearchResult(None, explored, len(parent))


def bfs(maze, start=None, goal=None):
    """Compatibility API: return path or None. Also accepts a Maze object."""
    return bfs_search(maze, start, goal).path
