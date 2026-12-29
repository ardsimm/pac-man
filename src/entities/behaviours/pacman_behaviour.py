from __future__ import annotations

from typing import TYPE_CHECKING, List, cast

from src.entities.entity import Entity
from src.entities.pacman import Pacman
from src.enums import Direction
from src.event import Event, EventId

if TYPE_CHECKING:
    from src.scenes.view.game_view import GameView


def pacman_direction_behaviour(
    self: Entity, view: GameView, events: List[Event]
) -> Direction:
    self = cast(Pacman, self)
    direction = self.direction

    for event in events:
        if event.event_id == EventId.MOVE_UP:
            self.desired_direction = Direction.UP
        elif event.event_id == EventId.MOVE_RIGHT:
            self.desired_direction = Direction.RIGHT
        elif event.event_id == EventId.MOVE_DOWN:
            self.desired_direction = Direction.DOWN
        elif event.event_id == EventId.MOVE_LEFT:
            self.desired_direction = Direction.LEFT

    if self.desired_direction == self.direction:
        self.desired_direction = None

    if (
        self.desired_direction
        and self.can_reach(view, self.desired_direction)
        and abs(self.x_step) < 0.1
        and abs(self.y_step) < 0.1
    ):
        direction = self.desired_direction
        self.desired_direction = None

    return direction
