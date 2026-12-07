"""Keyboard controls for the visualizer."""


def handle_key(state, key, pygame):
    if key == pygame.K_ESCAPE:
        state.running = False
    elif key == pygame.K_SPACE:
        state.paused = not state.paused
    elif key == pygame.K_UP:
        state.events_per_frame = min(500, state.events_per_frame + 1)
    elif key == pygame.K_DOWN:
        state.events_per_frame = max(1, state.events_per_frame - 1)
    elif key == pygame.K_1:
        state.algorithm = "bfs"
        state.reset_search()
    elif key == pygame.K_2:
        state.algorithm = "dfs"
        state.reset_search()
    elif key == pygame.K_3:
        state.algorithm = "astar"
        state.reset_search()
    elif key == pygame.K_h:
        choices = ("manhattan", "euclidean", "zero")
        state.heuristic = choices[(choices.index(state.heuristic) + 1) % len(choices)]
        state.reset_search()
    elif key == pygame.K_r:
        state.reset_search()
    elif key == pygame.K_n:
        state.new_maze()
    elif key == pygame.K_t:
        state.maze_type = "structured" if state.maze_type == "random" else "random"
        state.regenerate_maze()
    elif key == pygame.K_LEFTBRACKET:
        state.cycle_dimensions(-1)
    elif key == pygame.K_RIGHTBRACKET:
        state.cycle_dimensions(1)
    elif key == pygame.K_MINUS:
        state.cycle_density(-1)
    elif key == pygame.K_EQUALS:
        state.cycle_density(1)
