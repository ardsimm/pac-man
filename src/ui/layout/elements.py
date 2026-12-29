from enum import Enum
from typing import Callable, Protocol, Sequence, TypeAlias

from ..base import Item
from ..box import Box

TextSrc: TypeAlias = str | Callable[[], str]
Visible: TypeAlias = bool | Callable[[], bool]


class Align(Enum):
    TOP_LEFT = (0, 0)
    TOP = (0.5, 0)
    TOP_RIGHT = (1, 0)
    LEFT = (0, 0.5)
    CENTER = (0.5, 0.5)
    RIGHT = (1, 0.5)
    BOTTOM_LEFT = (0, 1)
    BOTTOM = (0.5, 1)
    BOTTOM_RIGHT = (1, 1)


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


def is_visible(e: Element) -> bool:
    v = e.visible
    return v() if callable(v) else v
