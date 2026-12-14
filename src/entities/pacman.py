from __future__ import annotations

from typing import TYPE_CHECKING, List, Optional, override

from src.entities.entity import Entity
from src.enums.direction import Direction
from src.event import Event
from src.maze.maze_provider import CORRIDOR

if TYPE_CHECKING:
    from src.scenes.view.game_view import GameView


class Pacman(Entity):

    desired_direction: Optional[Direction] = None
    corner_cutoff_range: float

    @override
    def update(self, events: List[Event], view: GameView) -> None:
        super().update(events, view)

        if view.pac_gums[self.y, self.x]:
            view.current_score.score += 1
            view.current_score.pacgums_eaten += 1
            view.pac_gums[self.y, self.x] = 0

    @override
    def can_reach(
        self, view: GameView, direction: Direction
    ) -> bool:
        if super().can_reach(view, direction):
            return True
        return view.maze[self.y, self.x] != CORRIDOR and (
            (
                self.desired_direction == Direction.LEFT
                and self.x_step <= -1.0 + self.corner_cutoff_range
            )
            or (
                self.desired_direction == Direction.UP
                and self.y_step <= -1.0 + self.corner_cutoff_range
            )
            or (
                self.desired_direction == Direction.RIGHT
                and self.x_step <= 1 - self.corner_cutoff_range
            )
            or (
                self.direction == Direction.DOWN
                and self.y_step >= 1 - self.corner_cutoff_range
            )
        )
