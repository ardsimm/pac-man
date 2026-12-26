from __future__ import annotations

from collections import deque
from math import sqrt
from random import randint
from typing import TYPE_CHECKING, Dict, List, Optional, Tuple, cast

from src.entities.constants import (
    DELTA_DIRECTION_MAP,
    DIRECTION_DELTA_MAP,
    REVERSED_DIRECTIONS,
)
from src.maze.maze_provider import CORRIDOR

if TYPE_CHECKING:
    from src.entities.entity import Entity
    from src.event import Event
    from src.scenes.view.game_view import GameView

from src.entities.ghost import Ghost
from src.entities.ghost_ids import GhostId
from src.enums.direction import Direction
from src.enums.ghost_mode import GhostMode


def _get_maze_tile_neighbours(
    view: GameView, current: Tuple[int, int], self: Optional[Entity] = None
) -> List[Tuple[int, int]]:
    DIRECTIONS: List[Tuple[int, int]] = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    x, y = current
    maze_h, maze_w = view.maze_provider.tile_maze.shape
    neighbours: List[Tuple[int, int]] = []

    for dx, dy in DIRECTIONS:
        nx, ny = x + dx, y + dy
        if not (0 <= nx < maze_w and 0 <= ny < maze_h):
            continue
        if view.maze_provider.tile_maze[ny, nx] == CORRIDOR and not any(
            ghost is not self and nx == ghost.x and ny == ghost.y
            for ghost in view.ghosts
        ):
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
        for neighbour in _get_maze_tile_neighbours(view, current, ghost):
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


def _is_intersection(self: Entity, view: GameView) -> bool:
    if self.direction in [Direction.UP, Direction.DOWN]:
        return cast(
            bool,
            view.maze_provider.tile_maze[self.y - 1, self.x] == CORRIDOR
            or view.maze_provider.tile_maze[self.y + 1, self.x] == CORRIDOR,
        )
    return cast(
        bool,
        view.maze_provider.tile_maze[self.y, self.x - 1] == CORRIDOR
        or view.maze_provider.tile_maze[self.y, self.x + 1] == CORRIDOR,
    )


def _get_next_direction(
    self: Entity, view: GameView, target: Tuple[int, int]
) -> Direction:
    path_to_pacman = bfs(self, target=target, view=view)

    if not len(path_to_pacman):
        optimal_direction = None
    else:
        next_tile = path_to_pacman[0]
        optimal_direction = DELTA_DIRECTION_MAP[
            (
                next_tile[0] - self.x,
                next_tile[1] - self.y,
            )
        ]
    if (
        optimal_direction is None
        or optimal_direction == REVERSED_DIRECTIONS[self.direction]
        and self.can_reach(view=view, direction=self.direction)
    ):
        return self.direction
    return optimal_direction


def scatter_ghost_behaviour(self: Entity, view: GameView) -> Direction:
    self = cast(Ghost, self)
    if not _is_intersection(self, view):
        return self.direction
    x_window = (
        self.corner[0] * ((view.maze_provider.tile_maze.shape[1]) // 2),
        (1 + self.corner[0]) * ((view.maze_provider.tile_maze.shape[1]) // 2),
    )
    y_window = (
        self.corner[1] * ((view.maze_provider.tile_maze.shape[0]) // 2),
        (1 + self.corner[1]) * ((view.maze_provider.tile_maze.shape[0]) // 2),
    )

    print(x_window, y_window)

    while (
        self.random_scatter_target is None
        or self.pos == self.random_scatter_target
        or view.maze_provider.tile_maze[
            self.random_scatter_target[1], self.random_scatter_target[0]
        ]
        != CORRIDOR
    ):
        self.random_scatter_target = (
            randint(x_window[0], x_window[1] - 1),
            randint(y_window[0], y_window[1] - 1),
        )

    return _get_next_direction(self, view, self.random_scatter_target)


def frightened_ghost_behaviour(self: Entity, view: GameView) -> Direction:
    self = cast(Ghost, self)
    if not _is_intersection(self, view) or self.pos == self.last_intersection:
        return self.direction
    self.last_intersection = self.pos
    neighbours = _get_maze_tile_neighbours(
        self=self, current=self.pos, view=view
    )
    directions = {
        DELTA_DIRECTION_MAP[(neighbour[0] - self.x, neighbour[1] - self.y)]
        for neighbour in neighbours
    } - {REVERSED_DIRECTIONS[self.direction]}
    if not len(directions):
        if self.can_reach(view=view, direction=self.direction):
            return self.direction
        else:
            return REVERSED_DIRECTIONS[self.direction]
    direction = (
        list(directions)[randint(a=0, b=len(directions) - 1)] or self.direction
    )
    return direction


def basic_ghost_behaviour(
    self: Entity, view: GameView, target: Tuple[int, int]
) -> Direction:
    self = cast(Ghost, self)
    if self.force_turn_around and self.can_reach(
        view=view, direction=REVERSED_DIRECTIONS[self.direction]
    ):
        self.force_turn_around = False
        return REVERSED_DIRECTIONS[self.direction]

    if not _is_intersection(self, view):
        return self.direction

    if self.mode == GhostMode.FRIGHTENED:
        return frightened_ghost_behaviour(self, view)
    elif self.mode == GhostMode.SCATTER:
        return scatter_ghost_behaviour(self, view)
    elif self.mode == GhostMode.DEAD:
        target = self.start_pos

    return _get_next_direction(self, view, target)


def blinky_behaviour(
    self: Entity, view: GameView, events: List[Event]
) -> Direction:
    return basic_ghost_behaviour(self, view, view.pacman.pos)


def pinky_behaviour(
    self: Entity, view: GameView, events: List[Event]
) -> Direction:
    pacman_delta = DIRECTION_DELTA_MAP[view.pacman.direction]
    target = (
        min(
            max(0, view.pacman.x + 4 * pacman_delta[0]),
            view.maze_provider.tile_maze.shape[1] - 1,
        ),
        min(
            max(0, view.pacman.y + 4 * pacman_delta[1]),
            view.maze_provider.tile_maze.shape[0] - 1,
        ),
    )

    while view.maze_provider.tile_maze[target[1], target[0]] != CORRIDOR:
        target = (target[0] - pacman_delta[0], target[1] - pacman_delta[1])

    if target[0] == self.x and target[1] == self.y:
        target = view.pacman.pos

    return basic_ghost_behaviour(self, view, target)


def inky_behaviour(
    self: Entity, view: GameView, events: List[Event]
) -> Direction:
    pacman_delta = DIRECTION_DELTA_MAP[view.pacman.direction]
    pacman_projected_pos = (
        min(
            max(0, view.pacman.x + 2 * pacman_delta[0]),
            view.maze_provider.tile_maze.shape[1] - 1,
        ),
        min(
            max(0, view.pacman.y + 2 * pacman_delta[1]),
            view.maze_provider.tile_maze.shape[0] - 1,
        ),
    )
    blinky = next(ghost for ghost in view.ghosts if ghost.id == GhostId.BLINKY)
    dist_to_blinky = (
        pacman_projected_pos[0] - blinky.pos[0],
        pacman_projected_pos[1] - blinky.pos[1],
    )
    target = (
        min(
            max(0, pacman_projected_pos[0] + dist_to_blinky[0]),
            view.maze_provider.tile_maze.shape[1] - 1,
        ),
        min(
            max(0, pacman_projected_pos[1] + dist_to_blinky[1]),
            view.maze_provider.tile_maze.shape[0] - 1,
        ),
    )
    if view.maze_provider.tile_maze[target[1], target[0]] != CORRIDOR:
        target = view.pacman.pos
    return basic_ghost_behaviour(self, view, target)


def clyde_behaviour(
    self: Entity, view: GameView, events: List[Event]
) -> Direction:
    distance_to_pacman = sqrt(
        abs(self.x - view.pacman.x) ** 2 + abs(self.y - view.pacman.y) ** 2
    )
    if distance_to_pacman <= 8:
        return basic_ghost_behaviour(self, view, view.pacman.pos)
    else:
        return scatter_ghost_behaviour(self, view)
