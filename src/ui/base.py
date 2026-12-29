from dataclasses import dataclass
from typing import TypeAlias
from enum import Enum

import numpy as np
import numpy.typing as npt

from .box import Box

Color: TypeAlias = tuple[int, int, int, int]
# Follow tuple order, None = no texture
TexPalette: TypeAlias = tuple[tuple[str, int] | None, ...]


class Anchor(Enum):
    CENTER = "center"
    LEFT = "left"
    RIGHT = "right"


@dataclass(frozen=True)
class Dim:
    def items(self) -> list["Item"]:
        return [self]


@dataclass(frozen=True)
class Rect:
    box: Box
    color: Color

    def items(self) -> list["Item"]:
        return [self]


@dataclass(frozen=True)
class Text:
    label: str
    font_size: float
    color: Color
    box: Box
    anchor: Anchor = Anchor.CENTER

    def items(self) -> list["Item"]:
        return [self]


@dataclass(frozen=True)
class Sprite:
    texture: str
    x: float
    y: float
    h: float
    w: float
    state: int = 0

    def items(self) -> list["Item"]:
        return [self]


@dataclass(frozen=True)
class TileMap:
    key: str
    x: float
    y: float
    tile_map: npt.NDArray[np.uint8]
    tex_palette: TexPalette

    def items(self) -> list["Item"]:
        return [self]


Item = Text | Sprite | TileMap | Dim | Rect
