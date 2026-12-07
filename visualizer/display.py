"""Pygame application and asynchronous search-event playback."""
from __future__ import annotations

from dataclasses import dataclass, field
from queue import Empty, Full, Queue
from threading import Event, Thread
from time import perf_counter

from algorithms import bfs_search, dfs_search, astar_search
from maze import generate_random_maze, generate_structured_maze
from .controls import handle_key
from .renderer import COLORS, draw_maze, draw_panel


class SearchCancelled(Exception):
    """Raised by an event callback when a visualized search is superseded."""


@dataclass
class VisualizerState:
    maze: object
    algorithm: str = "bfs"
    heuristic: str = "manhattan"
    running: bool = True
    paused: bool = False
    events_per_frame: int = 3
    discovered: set = field(default_factory=set)
    explored: set = field(default_factory=set)
    path: list | None = None
    result: object | None = None
    elapsed_ms: float | None = None
    status: str = "Ready"
    event_queue: Queue = field(default_factory=Queue)
    worker: Thread | None = None
    cancel_event: Event = field(default_factory=Event)
    seed: int = 42
    maze_type: str = "random"
    density: float = 0.25
    include_1000: bool = False

    @property
    def dimension_options(self):
        sizes = [25, 50, 100, 250, 500]
        if self.include_1000:
            sizes.append(1000)
        options = [(size, size) for size in sizes]
        current = (self.maze.rows, self.maze.cols)
        if current not in options:
            options.append(current)
            options.sort(key=lambda pair: (pair[0] * pair[1], pair[0], pair[1]))
        return options

    def regenerate_maze(self):
        if self.maze_type == "structured":
            self.maze = generate_structured_maze(self.maze.rows, self.maze.cols, self.seed)
        else:
            self.maze = generate_random_maze(
                self.maze.rows, self.maze.cols, self.density, self.seed
            )
        self.reset_search()

    def cycle_dimensions(self, step):
        options = self.dimension_options
        current = (self.maze.rows, self.maze.cols)
        index = options.index(current)
        rows, cols = options[(index + step) % len(options)]
        self.maze = (
            generate_structured_maze(rows, cols, self.seed)
            if self.maze_type == "structured"
            else generate_random_maze(rows, cols, self.density, self.seed)
        )
        self.reset_search()

    def cycle_density(self, step):
        densities = (0.10, 0.25, 0.40, 0.50)
        try:
            index = densities.index(round(self.density, 2))
        except ValueError:
            index = min(range(len(densities)), key=lambda i: abs(densities[i] - self.density))
        self.density = densities[(index + step) % len(densities)]
        if self.maze_type == "random":
            self.regenerate_maze()

    def reset_search(self):
        # Ask any previous worker to stop before replacing its queue/state.
        self.cancel_event.set()
        self.cancel_event = Event()
        self.event_queue = Queue(maxsize=10000)
        self.discovered.clear()
        self.explored.clear()
        self.path = None
        self.result = None
        self.elapsed_ms = None
        self.status = "Ready"
        self.worker = None

    def new_maze(self):
        self.seed += 1
        self.regenerate_maze()


def _search_worker(maze, algorithm, heuristic, events, cancel_event):
    functions = {"bfs": (bfs_search, {}), "dfs": (dfs_search, {"direction_order": "A"}),
                 "astar": (astar_search, {"heuristic": heuristic})}
    function, kwargs = functions[algorithm]

    def publish(kind, point):
        while not cancel_event.is_set():
            try:
                events.put((kind, point), timeout=0.1)
                return
            except Full:
                continue
        raise SearchCancelled()

    start = perf_counter()
    try:
        result = function(maze, on_event=publish, **kwargs)
    except SearchCancelled:
        return
    except Exception as exc:  # Surface unexpected worker failures in the UI.
        if not cancel_event.is_set():
            try:
                publish("error", str(exc))
            except SearchCancelled:
                pass
        return
    elapsed = (perf_counter() - start) * 1000.0
    if not cancel_event.is_set():
        try:
            publish("complete", (result, elapsed))
        except SearchCancelled:
            pass


def _start_search(state):
    state.reset_search()
    state.status = "Searching"
    state.worker = Thread(
        target=_search_worker,
        args=(state.maze, state.algorithm, state.heuristic, state.event_queue, state.cancel_event),
        daemon=True,
    )
    state.worker.start()


def run_visualizer(args=None):
    # Import Pygame only inside this optional entry point.
    try:
        import pygame
    except ImportError as exc:
        raise RuntimeError("Pygame is required. Install it with: python -m pip install 'pygame>=2.5.0'") from exc

    rows = getattr(args, "rows", 25)
    cols = getattr(args, "cols", 25)
    seed = getattr(args, "seed", 42)
    density = getattr(args, "density", 0.25)
    maze_type = getattr(args, "type", "random")
    if maze_type != "random":
        from maze import generate_structured_maze
        maze = generate_structured_maze(rows, cols, seed)
    else:
        maze = generate_random_maze(rows, cols, density, seed, getattr(args, "ensure_solvable", False))
    selected_algorithm = getattr(args, "algorithm", "all")
    if selected_algorithm == "all":
        selected_algorithm = "bfs"
    state = VisualizerState(
        maze=maze, seed=seed, algorithm=selected_algorithm,
        heuristic=getattr(args, "heuristic", "manhattan"),
        maze_type=maze_type, density=density,
        include_1000=getattr(args, "include_1000", False),
    )

    pygame.init()
    screen = pygame.display.set_mode((1180, 850), pygame.RESIZABLE)
    pygame.display.set_caption("CS 5200 Maze Solver Visualizer")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 22, bold=True)
    small_font = pygame.font.SysFont("consolas", 16)
    _start_search(state)

    while state.running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                state.running = False
            elif event.type == pygame.KEYDOWN:
                handle_key(state, event.key, pygame)
                if event.key in (
                    pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_h, pygame.K_r,
                    pygame.K_n, pygame.K_t, pygame.K_LEFTBRACKET, pygame.K_RIGHTBRACKET,
                    pygame.K_MINUS, pygame.K_EQUALS,
                ):
                    if state.worker is None:
                        _start_search(state)

        if not state.paused:
            for _ in range(state.events_per_frame):
                try:
                    item = state.event_queue.get_nowait()
                except Empty:
                    break
                if item[0] == "discovered":
                    state.discovered.add(item[1])
                elif item[0] == "explored":
                    state.explored.add(item[1])
                elif item[0] == "complete":
                    state.result, state.elapsed_ms = item[1]
                    state.path = state.result.path
                    state.status = "Solved" if state.path else "No path"
                elif item[0] == "error":
                    state.status = f"Error: {item[1]}"

        screen.fill(COLORS["background"])
        board_width = draw_maze(pygame, screen, state.maze, state.discovered, state.explored, state.path)
        draw_panel(pygame, screen, font, small_font, state, board_width)
        pygame.display.flip()
        clock.tick(60)

    state.cancel_event.set()
    pygame.quit()
