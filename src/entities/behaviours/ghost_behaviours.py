from collections import deque
from typing import Dict, List, Tuple, cast

from src.entities.constants import (
    DELTA_DIRECTION_MAP,
    REVERSED_DIRECTIONS,
)
from src.entities.entity import Entity
from src.enums.direction import Direction
from src.event import Event
from src.maze.maze_provider import CORRIDOR
from src.scenes.view.game_view import GameView


def _get_maze_tile_neighbours(
    view: GameView, current: Tuple[int, int]
) -> List[Tuple[int, int]]:
    DIRECTIONS: List[Tuple[int, int]] = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    x, y = current
    maze_h, maze_w = view.maze.shape
    neighbours: List[Tuple[int, int]] = []

    for dx, dy in DIRECTIONS:
        nx, ny = x + dx, y + dy
        if not (0 <= nx < maze_w and 0 <= ny < maze_h):
            continue
        if view.maze[ny, nx] == CORRIDOR:
            neighbours.append((nx, ny))
    return neighbours


def bfs(
    ghost: Entity, target: Tuple[int, int], view: GameView
) -> List[Tuple[int, int]]:
    start = (ghost.x, ghost.y)
    queue: deque[Tuple[int, int]] = deque([start])
    visited = {start}
    prev_nodes: Dict[Tuple[int, int], Tuple[int, int]] = {}

    while queue:
        current = queue.popleft()
        if current == target:
            break
        for neighbour in _get_maze_tile_neighbours(view, current):
            if neighbour in visited:
                continue
            visited.add(neighbour)
            prev_nodes[neighbour] = current
            queue.append(neighbour)

    if target not in visited:
        return []

    path: List[Tuple[int, int]] = []
    current = target
    while current != start:
        path.append(current)
        current = prev_nodes[current]
    path.reverse()
    return path


def _is_intersection(
    self: Entity,
    view: GameView
) -> bool:
    if self.direction in [Direction.UP, Direction.DOWN]:
        return cast(
            bool,
            view.maze[self.y - 1, self.x] == CORRIDOR
            or view.maze[self.y + 1, self.x] == CORRIDOR
        )
    return cast(
        bool,
        view.maze[self.y, self.x - 1] == CORRIDOR
        or view.maze[self.y, self.x + 1] == CORRIDOR
    )


def basic_ghost_behaviour(self: Entity, view: GameView) -> Direction:
    if not _is_intersection(self, view):
        return self.direction

    path_to_pacman = bfs(
        self,
        target=view.pacman.pos,
        view=view
    )

    if not len(path_to_pacman):
        optimal_direction = None
    else:
        next_tile = path_to_pacman[0]
        optimal_direction = DELTA_DIRECTION_MAP[(
            next_tile[0] - self.x,
            next_tile[1] - self.y,
        )]
    if (
        optimal_direction is None
        or optimal_direction == REVERSED_DIRECTIONS[self.direction]
        and self.can_reach(
            view=view,
            direction=self.direction
        )
    ):
        return self.direction
    return optimal_direction


def blinky_behaviour(
    self: Entity,
    view: GameView,
    events: List[Event]
) -> Direction:
    return basic_ghost_behaviour(self, view)


def pinky_behaviour(
    self: Entity,
    view: GameView,
    events: List[Event]
) -> Direction:
    return basic_ghost_behaviour(self, view)


def inky_behaviour(
    self: Entity,
    view: GameView,
    events: List[Event]
) -> Direction:
    return basic_ghost_behaviour(self, view)


def clyde_behaviour(
    self: Entity,
    view: GameView,
    events: List[Event]
) -> Direction:
    return basic_ghost_behaviour(self, view)
