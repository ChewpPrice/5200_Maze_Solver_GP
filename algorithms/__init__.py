"""Maze search algorithms."""
from .bfs import bfs, bfs_search
from .dfs import dfs, dfs_search
from .astar import astar, astar_search

__all__ = ["bfs", "bfs_search", "dfs", "dfs_search", "astar", "astar_search"]
