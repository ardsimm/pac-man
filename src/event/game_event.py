from typing import Any, Dict, Optional

from src.event.event import Event
from src.event.event_id import EventId
from src.scores.score import PlayerScore


class GameEvent(Event):

    payload: Dict[str, Any]

    def __init__(
        self,
        event_id: EventId,
        payload: Optional[Dict[str, Any]] = None
    ):
        if payload is None:
            payload = {}
        self.payload = payload
        super().__init__(event_id)


class SuperPacgumEatenEvent(GameEvent):
    def __init__(self, payload: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(EventId.SUPER_PACGUM_EATEN)


class GhostScatterStartEvent(GameEvent):

    def __init__(
        self,
        payload: Optional[Dict[str, Any]] = None
    ) -> None:
        super().__init__(EventId.GHOST_SCATTER_START, payload)


class GhostScatterEndEvent(GameEvent):

    def __init__(
        self,
        payload: Optional[Dict[str, Any]] = None
    ) -> None:
        super().__init__(EventId.GHOST_SCATTER_END, payload)


class GhostFrightenStartEvent(GameEvent):

    def __init__(
        self,
        payload: Optional[Dict[str, Any]] = None
    ) -> None:
        super().__init__(EventId.GHOST_FRIGHTEN_START, payload)


class GhostFrightenEndEvent(GameEvent):

    def __init__(
        self,
        payload: Optional[Dict[str, Any]] = None
    ) -> None:
        super().__init__(EventId.GHOST_FRIGHTEN_END, payload)


class PacmanDeathEvent(GameEvent):
    def __init__(self, score: PlayerScore):
        super().__init__(EventId.PACMAN_DEATH, {"score": score})
