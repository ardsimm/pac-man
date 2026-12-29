from enum import Enum
from typing import Callable, Protocol, Sequence, TypeAlias

from src.ui import Box, Item


TextSrc = str | Callable[[], str]
Visible = bool | Callable[[], bool]
# Align: TypeAlias = tuple[float, float]

class Align(Enum):
    TOP_LEFT = (0, 0)
    TOP = (.5, 0)
    TOP_RIGHT = (1, 0)
    LEFT = (0, .5)
    CENTER = (.5, .5)
    RIGHT = (1, .5)
    BOTTOM_LEFT = (0, 1)
    BOTTOM = (.5, 1)
    BOTTOM_RIGHT = (1, 1)


def is_visible(e: "Element") -> bool:
    v = e.visible
    return v() if callable(v) else v

class Element(Protocol):
    @property
    def visible(self) -> Visible: ...

    @property
    def box(self) -> Box: ...

    @property
    def children(self) -> Sequence["Element"]: ...

    def measure(self) -> tuple[float, float]: ...

    def place(self, x: float, y: float, w: float, h: float) -> None: ...

    def items(self) -> list[Item]: ...