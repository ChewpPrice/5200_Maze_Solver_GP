"""Additional edge cases; run with unittest discovery."""
import unittest
from maze import Maze, generate_random_maze, generate_structured_maze
from algorithms import bfs, dfs, astar


class AdversarialMazeTests(unittest.TestCase):
    def test_long_single_cell_corridor(self):
        grid = [[1] * 20 for _ in range(5)]
        for c in range(1, 19):
            grid[2][c] = 0
        maze = Maze(grid, (2, 1), (2, 18))
        for path in (bfs(maze), dfs(maze), astar(maze)):
            self.assertIsNotNone(path)
            self.assertTrue(maze.validate_path(path))
            self.assertEqual(len(path) - 1, 17)

    def test_boundary_start_and_goal(self):
        maze = Maze([[0, 0, 0], [1, 1, 0], [0, 0, 0]], (0, 0), (2, 2))
        self.assertTrue(maze.validate_path(bfs(maze)))
        self.assertTrue(maze.validate_path(astar(maze)))

    def test_all_walls_except_endpoints_is_unsolvable(self):
        maze = Maze([[0, 1, 1], [1, 1, 1], [1, 1, 0]], (0, 0), (2, 2))
        self.assertIsNone(bfs(maze))
        self.assertIsNone(dfs(maze))
        self.assertIsNone(astar(maze))

    def test_invalid_options_raise(self):
        maze = Maze([[0, 0], [0, 0]], (0, 0), (1, 1))
        with self.assertRaises(ValueError):
            dfs(maze, direction_order="C")
        with self.assertRaises(ValueError):
            astar(maze, heuristic="chebyshev")

    def test_high_density_random_maze_reports_unsolvable_without_error(self):
        maze = generate_random_maze(50, 50, obstacle_probability=0.50, seed=42)
        self.assertIsNone(bfs(maze))
        self.assertIsNone(dfs(maze))
        self.assertIsNone(astar(maze))

    def test_large_structured_maze_is_generated_and_solved(self):
        maze = generate_structured_maze(250, 250, seed=42)
        path = bfs(maze)
        self.assertIsNotNone(path)
        self.assertTrue(maze.validate_path(path))


if __name__ == "__main__":
    unittest.main()
