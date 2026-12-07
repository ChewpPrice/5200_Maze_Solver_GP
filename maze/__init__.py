"""Maze representation and generation utilities."""
from .maze import Maze
from .random_gen import generate_random_maze, calculate_wall_density, print_maze
from .structured_gen import generate_structured_maze

__all__ = ["Maze", "generate_random_maze", "generate_structured_maze", "calculate_wall_density", "print_maze"]
