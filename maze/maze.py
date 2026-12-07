"""Core maze representation. 0 = open cell; 1 = wall."""
from __future__ import annotations

from typing import Iterable, Optional

Coordinate = tuple[int, int]
DIRECTIONS: tuple[Coordinate, ...] = (
    (-1, 0),   # Up
    (0, 1),   # Right
    (1, 0),   # Down
    (0, -1),  # Left
)


class Maze:
    """A rectangular, four-direction, equal-cost grid maze."""

    def __init__(self, grid: Iterable[Iterable[int]], start: Coordinate, goal: Coordinate):
        self.grid = [list(row) for row in grid]
        if not self.grid or not self.grid[0]:
            raise ValueError("Maze grid cannot be empty.")
        self.rows = len(self.grid)
        self.cols = len(self.grid[0])
        if any(len(row) != self.cols for row in self.grid):
            raise ValueError("Maze grid must be rectangular.")
        if any(type(cell) is not int or cell not in (0, 1)
               for row in self.grid for cell in row):
            raise ValueError("Maze cells must be 0 (open) or 1 (wall).")
        self.start = self._validate_coordinate(start, "start")
        self.goal = self._validate_coordinate(goal, "goal")

    def _validate_coordinate(self, point: Coordinate, label: str) -> Coordinate:
        if (not isinstance(point, (tuple, list)) or len(point) != 2
                or not all(type(v) is int for v in point)):
            raise ValueError(f"{label} must be a (row, column) integer coordinate.")
        point = (point[0], point[1])
        if not self.in_bounds(point):
            raise ValueError(f"{label} coordinate {point} is outside the maze.")
        return point

    def in_bounds(self, point: Coordinate) -> bool:
        row, col = point
        return 0 <= row < self.rows and 0 <= col < self.cols

    def is_open(self, point: Coordinate) -> bool:
        return self.in_bounds(point) and self.grid[point[0]][point[1]] == 0

    def neighbors(self, point: Coordinate) -> list[Coordinate]:
        """Return open, in-bounds neighbors in Up/Right/Down/Left order."""
        if not self.in_bounds(point):
            return []
        row, col = point
        result = []
        for dr, dc in DIRECTIONS:
            nxt = (row + dr, col + dc)
            if self.is_open(nxt):
                result.append(nxt)
        return result

    def validate_path(self, path: Optional[list[Coordinate]]) -> bool:
        """Check endpoints, coordinate shape, bounds, open cells, and adjacency."""
        if not isinstance(path, (list, tuple)) or not path:
            return False
        normalized = []
        for point in path:
            if (not isinstance(point, (tuple, list)) or len(point) != 2
                    or not all(type(value) is int for value in point)):
                return False
            coordinate = (point[0], point[1])
            if not self.is_open(coordinate):
                return False
            normalized.append(coordinate)
        if normalized[0] != self.start or normalized[-1] != self.goal:
            return False
        return all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
                   for a, b in zip(normalized, normalized[1:]))

    def __iter__(self):
        """Allow legacy code to unpack generator output as (grid, start, goal)."""
        yield self.grid
        yield self.start
        yield self.goal

    def copy_grid(self) -> list[list[int]]:
        return [row[:] for row in self.grid]

    def wall_density(self) -> float:
        walls = sum(cell == 1 for row in self.grid for cell in row)
        return 100.0 * walls / (self.rows * self.cols)

    def __str__(self) -> str:
        return "\n".join(" ".join("#" if cell else "." for cell in row) for row in self.grid)
