from __future__ import annotations

from typing import TYPE_CHECKING, Callable, List, Tuple, override

from src.entities.entity import Entity
from src.enums import Direction
from src.enums.ghost_mode import GhostMode
from src.event import Event

if TYPE_CHECKING:
    from src.scenes.view.game_view import GameView


class Ghost(Entity):
    mode: GhostMode

    def __init__(
        self,
        x: int,
        y: int,
        direction: Direction,
        sprite: str,
        animation_index: int,
        behavior: Callable[[GameView], Tuple[int, int]],
        mode: GhostMode,
        x_step: float = 0.0,
        y_step: float = 0.0,
    ) -> None:
        super().__init__(
            x,
            y,
            direction,
            sprite,
            animation_index,
            behavior,
            x_step,
            y_step,
        )
        self.mode = mode

    @override
    def update(self, events: List[Event], view: GameView) -> List[Event]:
        raise NotImplementedError("Method not implemented")
