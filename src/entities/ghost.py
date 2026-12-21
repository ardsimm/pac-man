from __future__ import annotations

from typing import (
    TYPE_CHECKING,
    Callable,
    List,
    Optional,
    Tuple,
)

from typing_extensions import override

from src.entities.entity import Entity
from src.entities.ghost_ids import GhostId
from src.enums import Direction
from src.enums.ghost_mode import GhostMode
from src.event import Event
from src.event.game_event import (
    GhostFrightenEndEvent,
    GhostFrightenStartEvent,
    GhostScatterEndEvent,
    GhostScatterStartEvent,
)

if TYPE_CHECKING:
    from src.scenes.view.game_view import GameView


class Ghost(Entity):
    start_pos: Tuple[int, int]
    mode: GhostMode
    id: GhostId
    last_intersection: Optional[Tuple[int, int]] = None
    force_turn_around: bool = False
    corner: Tuple[int, int]
    random_scatter_target: Optional[Tuple[int, int]] = None

    def __init__(
        self,
        x: int,
        y: int,
        direction: Direction,
        sprite: str,
        animation_index: int,
        direction_behaviour: Callable[[
                Entity,
                GameView,
                List[Event]],
            Direction
        ],
        speed: int,
        id: GhostId,
        corner: Tuple[int, int],
        mode: GhostMode = GhostMode.CHASE,
        x_step: float = 0.0,
        y_step: float = 0.0,
    ) -> None:
        super().__init__(
            x,
            y,
            direction,
            sprite,
            animation_index,
            direction_behaviour,
            speed,
            x_step,
            y_step,
        )
        self.id = id
        self.mode = mode
        self.turned = False
        self.start_pos = self.pos
        self.corner = corner

    @override
    def update(self, events: List[Event], view: GameView) -> List[Event]:
        for event in events:
            if isinstance(event, GhostFrightenStartEvent):
                if self.mode != GhostMode.FRIGHTENED:
                    self.force_turn_around = True
                self.mode = GhostMode.FRIGHTENED
                self.sprite = "frightened"
            elif isinstance(event, GhostFrightenEndEvent):
                self.mode = GhostMode.CHASE
                self.sprite = self.id.value
            elif (
                isinstance(event, GhostScatterStartEvent)
                and self.mode != GhostMode.DEAD
            ):
                self.mode = GhostMode.SCATTER
            elif (
                isinstance(event, GhostScatterEndEvent)
                and self.mode != GhostMode.DEAD
            ):
                self.mode = GhostMode.CHASE
        if self.mode == GhostMode.FRIGHTENED and self.pos == view.pacman.pos:
            self.mode = GhostMode.DEAD
            self.sprite = "dead"
        if self.mode == GhostMode.DEAD and self.pos == self.start_pos:
            self.mode = GhostMode.CHASE
            self.sprite = self.id.value
        return super().update(events, view)
