"""Shared result structure for instrumented search runs."""
from dataclasses import dataclass
from typing import Optional

Coordinate = tuple[int, int]

@dataclass
class SearchResult:
    path: Optional[list[Coordinate]]
    explored_nodes: int
    discovered_nodes: int

    @property
    def path_length(self):
        return len(self.path) - 1 if self.path else None
