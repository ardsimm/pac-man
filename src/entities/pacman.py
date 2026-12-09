from __future__ import annotations

from typing import TYPE_CHECKING, List, Optional, override

from src.entities.behaviors.utils import can_reach
from src.entities.entity import Entity
from src.enums.direction import Direction
from src.event import Event, EventId

if TYPE_CHECKING:
    from src.scenes.view.game_view import GameView


class Pacman(Entity):

    desired_direction: Optional[Direction] = None

    @override
    def update(self, events: List[Event], view: GameView) -> List[Event]:
        ignored_events: List[Event] = []
        for event in events:
            if event.event_id == EventId.MOVE_UP:
                self.desired_direction = Direction.UP
            elif event.event_id == EventId.MOVE_RIGHT:
                self.desired_direction = Direction.RIGHT
            elif event.event_id == EventId.MOVE_DOWN:
                self.desired_direction = Direction.DOWN
            elif event.event_id == EventId.MOVE_LEFT:
                self.desired_direction = Direction.LEFT
            else:
                ignored_events.append(event)

        if (
            self.desired_direction
            and can_reach(
                view.maze,
                (self.x, self.y),
                self.desired_direction,
            )
            and abs(self.x_step) <= 0.1
            and abs(self.y_step) <= 0.1
        ):
            self.direction = self.desired_direction
            self.desired_direction = None
            self.x_step = 0.0
            self.y_step = 0.0

        speed = view.game_config.pacman_speed
        nx, ny = self.behavior(view)

        if nx or ny:
            self.animation_index += speed
        self.x_step += nx * (speed / 100)
        self.y_step += ny * (speed / 100)

        if abs(self.x_step) > abs(self.y_step):
            self.y_step = 0.0
        elif abs(self.x_step) < abs(self.y_step):
            self.x_step = 0.0

        if abs(self.x_step) >= 1.0:
            self.x += int(self.x_step)
            self.x_step = 0.0
        if abs(self.y_step) >= 1.0:
            self.y += int(self.y_step)
            self.y_step = 0.0

        if view.pac_gums[self.y, self.x]:
            view.current_score.score += 1
            view.current_score.pacgums_eaten += 1
            view.pac_gums[self.y, self.x] = 0

        return ignored_events
