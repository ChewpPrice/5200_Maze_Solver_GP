"""Run with: python -m unittest discover -s testing -v"""
import unittest
from maze import Maze, generate_random_maze, generate_structured_maze
from algorithms import bfs, dfs, astar, bfs_search, dfs_search, astar_search


class MazeCorrectnessTests(unittest.TestCase):
    def assert_all_paths_valid(self, maze):
        paths = [bfs(maze), dfs(maze, direction_order="A"), dfs(maze, direction_order="B"),
                 astar(maze, heuristic="manhattan"), astar(maze, heuristic="euclidean"),
                 astar(maze, heuristic="zero")]
        for path in paths:
            if path is not None:
                self.assertTrue(maze.validate_path(path), path)
        if paths[0] is not None:
            for path in (paths[3], paths[4], paths[5]):
                self.assertIsNotNone(path)
                self.assertEqual(len(paths[0]), len(path))

    def test_open_grid_and_shortest_paths(self):
        maze = Maze([[0] * 5 for _ in range(5)], (0, 0), (4, 4))
        self.assert_all_paths_valid(maze)
        self.assertEqual(len(bfs(maze)) - 1, 8)

    def test_blocked_start_or_goal(self):
        maze = Maze([[1, 0], [0, 0]], (0, 0), (1, 1))
        self.assertIsNone(bfs(maze))
        self.assertIsNone(dfs(maze))
        self.assertIsNone(astar(maze))

    def test_start_equals_goal(self):
        maze = Maze([[0]], (0, 0), (0, 0))
        # Direct Maze construction supports small boundary-focused test cases.
        self.assertEqual(bfs(maze), [(0, 0)])
        self.assertEqual(astar(maze), [(0, 0)])

    def test_disconnected(self):
        maze = Maze([[0, 1, 0], [0, 1, 0], [0, 1, 0]], (0, 0), (0, 2))
        self.assertIsNone(bfs(maze))
        self.assertIsNone(astar(maze))

    def test_blocked_goal(self):
        maze = Maze([[0, 0], [0, 1]], (0, 0), (1, 1))
        self.assertIsNone(bfs(maze))

    def test_random_seed_repeatability_and_solvable_option(self):
        a = generate_random_maze(25, 25, 0.25, seed=42, ensure_solvable=True)
        b = generate_random_maze(25, 25, 0.25, seed=42, ensure_solvable=True)
        self.assertEqual(a.grid, b.grid)
        self.assertIsNotNone(bfs(a))

    def test_structured_generator(self):
        maze = generate_structured_maze(25, 25, seed=42)
        path = bfs(maze)
        self.assertIsNotNone(path)
        self.assertTrue(maze.validate_path(path))

    def test_validation_rejects_ragged_and_invalid_cells(self):
        with self.assertRaises(ValueError):
            Maze([[0, 1], [0]], (0, 0), (1, 0))
        with self.assertRaises(ValueError):
            Maze([[0, 2]], (0, 0), (0, 1))

    def test_search_event_callbacks_report_discovery_and_expansion(self):
        maze = Maze([[0, 0], [0, 0]], (0, 0), (1, 1))
        for search in (bfs_search, dfs_search, astar_search):
            events = []
            if search is dfs_search:
                result = search(maze, on_event=lambda kind, point: events.append((kind, point)))
            else:
                result = search(maze, on_event=lambda kind, point: events.append((kind, point)))
            self.assertTrue(maze.validate_path(result.path))
            self.assertIn(("discovered", maze.start), events)
            self.assertIn(("explored", maze.start), events)
            self.assertTrue(all(kind in ("discovered", "explored") for kind, _ in events))

    def test_astar_heuristics_match_bfs_on_seeded_random_mazes(self):
        for seed in range(20):
            maze = generate_random_maze(15, 17, 0.28, seed=seed, ensure_solvable=True)
            shortest = bfs(maze)
            self.assertIsNotNone(shortest)
            for heuristic in ("manhattan", "euclidean", "zero"):
                path = astar(maze, heuristic=heuristic)
                self.assertTrue(maze.validate_path(path))
                self.assertEqual(len(path), len(shortest))

    def test_maze_rejects_boolean_coordinates_and_non_integer_cells(self):
        with self.assertRaises(ValueError):
            Maze([[0, 1]], (False, 0), (0, 1))
        with self.assertRaises(ValueError):
            Maze([[0.0, 1]], (0, 0), (0, 1))
        with self.assertRaises(ValueError):
            Maze([[True, 1]], (0, 0), (0, 1))

    def test_path_validator_rejects_malformed_coordinates(self):
        maze = Maze([[0, 0], [0, 0]], (0, 0), (1, 1))
        self.assertFalse(maze.validate_path([(0, 0), ("1", 1)]))
        self.assertFalse(maze.validate_path([(0, 0), (1, 1)]))
        self.assertFalse(maze.validate_path([(0, 0), (0, 0), (1, 1)]))
        self.assertTrue(maze.validate_path([[0, 0], [0, 1], [1, 1]]))


if __name__ == "__main__":
    unittest.main()
