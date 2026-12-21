from __future__ import annotations

from typing import TYPE_CHECKING, List, Optional, override

from src.entities.entity import Entity
from src.enums.direction import Direction
from src.event import Event
from src.event.game_event import SuperPacgumEatenEvent

if TYPE_CHECKING:
    from src.scenes.view.game_view import GameView


class Pacman(Entity):

    desired_direction: Optional[Direction] = None
    corner_cutoff_range: float

    @override
    def update(self, events: List[Event], view: GameView) -> List[Event]:
        events = super().update(events, view)

        if view.pac_gums[self.y, self.x]:
            view.current_score.pacgums_eaten += 1
            view.pac_gums[self.y, self.x] = 0
        if view.super_pac_gums[self.y, self.x]:
            view.current_score.super_pacgmums_eaten += 1
            view.super_pac_gums[self.y, self.x] = 0
            events.append(SuperPacgumEatenEvent())
        return events
