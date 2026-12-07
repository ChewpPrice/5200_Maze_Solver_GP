"""Drawing helpers for the Pygame maze visualizer."""

COLORS = {
    "background": (28, 31, 38),
    "wall": (45, 49, 58),
    "open": (238, 240, 244),
    "grid": (205, 209, 216),
    "discovered": (105, 174, 232),
    "explored": (245, 166, 87),
    "path": (78, 190, 125),
    "start": (151, 112, 220),
    "goal": (224, 86, 86),
    "text": (245, 246, 248),
    "muted": (184, 190, 200),
}


def draw_maze(pygame, surface, maze, discovered, explored, path, panel_width=280):
    """Render maze cells; start/goal/path take precedence over search overlays."""
    width, height = surface.get_size()
    board_width = max(1, width - panel_width)
    cell = max(1, min(board_width // maze.cols, height // maze.rows))
    offset_x = (board_width - cell * maze.cols) // 2
    offset_y = (height - cell * maze.rows) // 2
    path_set = set(path or ())
    for r, row in enumerate(maze.grid):
        for c, value in enumerate(row):
            point = (r, c)
            if point == maze.start:
                color = COLORS["start"]
            elif point == maze.goal:
                color = COLORS["goal"]
            elif point in path_set:
                color = COLORS["path"]
            elif point in explored:
                color = COLORS["explored"]
            elif point in discovered:
                color = COLORS["discovered"]
            else:
                color = COLORS["wall"] if value else COLORS["open"]
            rect = pygame.Rect(offset_x + c * cell, offset_y + r * cell, cell, cell)
            pygame.draw.rect(surface, color, rect)
            if cell >= 5:
                pygame.draw.rect(surface, COLORS["grid"], rect, 1)
    return board_width


def draw_panel(pygame, surface, font, small_font, state, board_width):
    x = board_width + 18
    y = 18
    lines = [
        ("MAZE SOLVER", font),
        (f"Algorithm: {state.algorithm.upper()}", small_font),
        (f"Heuristic: {state.heuristic}", small_font),
        (f"Type: {state.maze_type.title()}", small_font),
        (f"Maze: {state.maze.rows} x {state.maze.cols}", small_font),
        (f"Density: {state.density:.0%}" if state.maze_type == "random" else "Density: generated", small_font),
        (f"Status: {state.status}", small_font),
        (f"Explored: {len(state.explored)}", small_font),
        (f"Discovered: {len(state.discovered)}", small_font),
        (f"Path moves: {state.result.path_length if state.result and state.result.path else '—'}", small_font),
        (f"Search time: {state.elapsed_ms:.3f} ms" if state.elapsed_ms is not None else "Search time: —", small_font),
        ("", small_font),
        ("CONTROLS", font),
        ("1: BFS   2: DFS   3: A*", small_font),
        ("H: cycle A* heuristic", small_font),
        ("SPACE: pause / resume", small_font),
        ("UP/DOWN: animation speed", small_font),
        ("T: random / structured", small_font),
        ("[ / ]: change dimensions", small_font),
        ("- / =: change random density", small_font),
        ("N: new maze   R: reset", small_font),
        ("ESC: quit", small_font),
        ("", small_font),
        ("LEGEND", font),
    ]
    legend = [("Open", "open"), ("Wall", "wall"), ("Discovered", "discovered"),
              ("Explored", "explored"), ("Path", "path"), ("Start", "start"), ("Goal", "goal")]
    for text, used_font in lines:
        if text:
            surface.blit(used_font.render(text, True, COLORS["text"]), (x, y))
        y += 27 if used_font is font else 22
    for label, color_name in legend:
        pygame.draw.rect(surface, COLORS[color_name], (x, y + 2, 14, 14))
        surface.blit(small_font.render(label, True, COLORS["muted"]), (x + 23, y))
        y += 21
