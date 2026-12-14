from __future__ import annotations

from typing import TYPE_CHECKING, List, Optional, override

from src.entities.entity import Entity
from src.enums.direction import Direction
from src.event import Event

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
