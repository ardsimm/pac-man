from __future__ import annotations

from typing import TYPE_CHECKING, List, override

from src.entities.entity import Entity
from src.enums.ghost_mode import GhostMode
from src.event import Event

if TYPE_CHECKING:
    from src.scenes.view.game_view import GameView


class Ghost(Entity):
    mode: GhostMode

    @override
    def update(self, events: List[Event], view: GameView) -> List[Event]:
        raise NotImplementedError("Method not implemented")
