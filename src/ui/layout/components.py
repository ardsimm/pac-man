from dataclasses import dataclass, field
from typing import Callable, Sequence

import numpy as np
import numpy.typing as npt

from src.maze.maze_provider import CORRIDOR

from ..base import Anchor, Color, Item, Sprite, TexPalette, Text, TileMap
from ..box import Box
from ..states import ComponentState
from .elements import Element, TextSrc, Visible

WHITE: Color = (255, 255, 255, 255)
PACGUM = CORRIDOR + 1
SUPER_PACGUM = CORRIDOR + 2


def text_of(src: TextSrc) -> str:
    return src() if callable(src) else src


@dataclass(eq=False)
class Button:
    text: TextSrc
    w: float
    h: float
    text_color: Color = WHITE
    on_click: Callable[[], None] | None = None
    on_hover: Callable[[], None] | None = None
    text_size: float = 3
    texture: str = "ui/button"
    visible: Visible = True
    state: ComponentState = ComponentState.NORMAL
    box: Box = field(default_factory=Box)
    children: Sequence[Element] = ()

    def items(self) -> list[Item]:
        return [
            Sprite(
                self.texture,
                self.box.x,
                self.box.y,
                self.box.height,
                self.box.width,
                self.state,
            ),
            Text(
                text_of(self.text),
                self.text_size,
                self.text_color,
                self.box,
            ),
        ]

    def measure(self) -> tuple[float, float]:
        return self.w, self.h

    def place(self, x: float, y: float, w: float, h: float) -> None:
        self.box = Box(x, y, w, h)


@dataclass(eq=False)
class Label:
    text: TextSrc
    w: float
    h: float
    text_size: float = 3
    text_color: Color = WHITE
    text_anchor: Anchor = Anchor.CENTER
    visible: Visible = True
    state: ComponentState = ComponentState.NORMAL
    box: Box = field(default_factory=Box)
    children: Sequence[Element] = ()

    def items(self) -> list[Item]:
        return [
            Text(
                text_of(self.text),
                self.text_size,
                self.text_color,
                self.box,
                self.text_anchor,
            )
        ]

    def measure(self) -> tuple[float, float]:
        return self.w, self.h

    def place(self, x: float, y: float, w: float, h: float) -> None:
        self.box = Box(x, y, w, h)


@dataclass(eq=False)
class Spacer:
    w: float
    h: float
    visible: Visible = True
    box: Box = field(default_factory=Box)
    children: Sequence[Element] = ()

    def items(self) -> list[Item]:
        return []

    def measure(self) -> tuple[float, float]:
        return self.w, self.h

    def place(self, x: float, y: float, w: float, h: float) -> None:
        self.box = Box(x, y, w, h)


@dataclass
class Maze:
    x: float
    y: float
    walls: npt.NDArray[np.uint8]
    pac_gums: npt.NDArray[np.uint8]
    super_pac_gums: npt.NDArray[np.uint8]
    walls_texture: str = "walls"
    pac_gum_texture: str = "pacgum"
    super_pac_gum_texture: str = "super_pacgum"

    def _palette(self) -> TexPalette:
        return (
            *((self.walls_texture, i) for i in range(16)),
            None,  # CORRIDOR -> 16
            (self.pac_gum_texture, 0),
            (self.super_pac_gum_texture, 0),
        )

    def items(self) -> list[Item]:
        grid = self.walls.copy()
        grid[self.pac_gums.astype(bool)] = PACGUM
        grid[self.super_pac_gums.astype(bool)] = SUPER_PACGUM
        return [
            TileMap(self.walls_texture, self.x, self.y, grid, self._palette()),
        ]
