from __future__ import annotations

from abc import ABC
from dataclasses import dataclass
from typing import TYPE_CHECKING, Callable, List, Tuple

from src.entities.constants import DIRECTION_DELTA_MAP
from src.enums.direction import Direction
from src.event import Event
from src.maze.maze_provider import CORRIDOR

if TYPE_CHECKING:
    from src.scenes.view.game_view import GameView


@dataclass
class Entity(ABC):
    x: int
    y: int
    direction: Direction
    sprite: str
    animation_index: int
    direction_behaviour: Callable[[Entity, GameView, List[Event]], Direction]
    speed: int
    x_step: float = 0.0
    y_step: float = 0.0

    def update(self, events: List[Event], view: GameView) -> List[Event]:
        direction = self.direction_behaviour(self, view, events)

        deltas = DIRECTION_DELTA_MAP[direction]

        self.direction = direction

        if not self.can_reach(view, self.direction):
            return events

        self.animation_index += 10

        self.x_step += deltas[0] * (self.speed / 100)
        self.y_step += deltas[1] * (self.speed / 100)

        if self.direction in [Direction.LEFT, Direction.RIGHT]:
            self.y_step = 0.0
        else:
            self.x_step = 0.0

        if abs(self.x_step) >= 1.0:
            self.x += int(self.x_step)
            self.x_step = 0.0
        if abs(self.y_step) >= 1.0:
            self.y += int(self.y_step)
            self.y_step = 0.0

        return events

    def can_reach(self, view: GameView, direction: Direction) -> bool:
        maze_h, maze_w = view.maze_provider.tile_maze.shape

        dx, dy = DIRECTION_DELTA_MAP[direction]

        target_x = self.x + dx
        target_y = self.y + dy

        collision_check = self.sprite == "pacman" or not any(
            ghost.x == target_x and ghost.y == target_y
            for ghost in view.ghosts
            if ghost is not self
        )

        return (
            collision_check
            and target_x >= 0
            and target_y >= 0
            and target_x < maze_w
            and target_y < maze_h
            and view.maze_provider.tile_maze[target_y, target_x] == CORRIDOR
        )

    @property
    def pos(self) -> Tuple[int, int]:
        return (self.x, self.y)
