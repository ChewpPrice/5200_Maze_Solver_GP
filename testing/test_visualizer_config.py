"""Tests for visualizer maze-type and dimension configuration."""
import unittest

from maze import generate_random_maze, generate_structured_maze
from visualizer.display import VisualizerState


class VisualizerConfigurationTests(unittest.TestCase):
    def make_state(self, include_1000=False, maze_type="random"):
        maze = (generate_structured_maze(25, 25, 42) if maze_type == "structured"
                else generate_random_maze(25, 25, 0.25, 42))
        return VisualizerState(maze=maze, seed=42, maze_type=maze_type,
                               density=0.25, include_1000=include_1000)

    def test_standard_dimension_options_exclude_1000_by_default(self):
        state = self.make_state()
        self.assertEqual(state.dimension_options,
                         [(25, 25), (50, 50), (100, 100), (250, 250), (500, 500)])

    def test_optional_1000_dimension_is_available_when_enabled(self):
        state = self.make_state(include_1000=True)
        self.assertIn((1000, 1000), state.dimension_options)

    def test_dimension_cycle_preserves_selected_maze_type(self):
        state = self.make_state(maze_type="structured")
        state.cycle_dimensions(1)
        self.assertEqual((state.maze.rows, state.maze.cols), (50, 50))
        self.assertEqual(state.maze_type, "structured")
        self.assertIsNotNone(state.maze.validate_path(
            __import__("algorithms").bfs(state.maze)))

    def test_new_maze_preserves_structured_type_and_dimensions(self):
        state = self.make_state(maze_type="structured")
        state.new_maze()
        self.assertEqual(state.maze_type, "structured")
        self.assertEqual((state.maze.rows, state.maze.cols), (25, 25))
        self.assertEqual(state.seed, 43)

    def test_density_cycle_regenerates_random_maze_only(self):
        state = self.make_state()
        state.cycle_density(1)
        self.assertEqual(state.density, 0.40)
        structured = self.make_state(maze_type="structured")
        old_grid = [row[:] for row in structured.maze.grid]
        structured.cycle_density(1)
        self.assertEqual(structured.maze.grid, old_grid)
        self.assertEqual(structured.density, 0.40)


if __name__ == "__main__":
    unittest.main()
