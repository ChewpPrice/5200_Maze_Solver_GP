"""A* search with Manhattan, Euclidean, and zero heuristics."""
import heapq
import itertools
import math
from .bfs import _is_open, _build_path
from .common import SearchResult


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def euclidean(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def zero(_a, _b):
    return 0

HEURISTICS = {"manhattan": manhattan, "euclidean": euclidean, "zero": zero}
DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]


def astar_search(maze, start=None, goal=None, heuristic="manhattan", on_event=None):
    if heuristic not in HEURISTICS:
        raise ValueError("heuristic must be 'manhattan', 'euclidean', or 'zero'.")
    grid = maze.grid if hasattr(maze, "grid") else maze
    start = maze.start if start is None and hasattr(maze, "start") else start
    goal = maze.goal if goal is None and hasattr(maze, "goal") else goal
    if start is None or goal is None:
        raise ValueError("Provide start and goal coordinates, or pass a Maze object.")
    if not _is_open(grid, start) or not _is_open(grid, goal):
        return SearchResult(None, 0, 0)
    h = HEURISTICS[heuristic]
    sequence = itertools.count()
    frontier = [(h(start, goal), 0, next(sequence), start)]
    parent, cost = {start: None}, {start: 0}
    if on_event is not None:
        on_event("discovered", start)
    explored = 0
    while frontier:
        _f, g, _order, current = heapq.heappop(frontier)
        if g != cost.get(current):  # Ignore stale heap entries.
            continue
        explored += 1
        if on_event is not None:
            on_event("explored", current)
        if current == goal:
            return SearchResult(_build_path(parent, goal), explored, len(parent))
        r, c = current
        for dr, dc in DIRECTIONS:
            nxt = (r + dr, c + dc)
            if not _is_open(grid, nxt):
                continue
            new_cost = g + 1
            if new_cost < cost.get(nxt, math.inf):
                cost[nxt] = new_cost
                parent[nxt] = current
                heapq.heappush(frontier, (new_cost + h(nxt, goal), new_cost, next(sequence), nxt))
                if on_event is not None:
                    on_event("discovered", nxt)
    return SearchResult(None, explored, len(parent))


def astar(maze, start=None, goal=None, heuristic="manhattan"):
    """Compatibility API: return path or None."""
    return astar_search(maze, start, goal, heuristic).path
