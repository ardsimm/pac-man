from typing import Callable, Protocol, Sequence, TypeAlias

from src.ui import Box


TextSrc = str | Callable[[], str]
Visible = bool | Callable[[], bool]
Anchor: TypeAlias = tuple[float, float]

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