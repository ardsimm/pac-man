from typing import List

import numpy as np
import numpy.typing as npt

from src.backend import Backend
from src.config.config import Config, DisplayConfig
from src.render.viewport import Viewport
from src.store import StoreFactory
from src.ui import Anchor
from src.ui.base import Dim, Item, Sprite, Text, TileMap

from .font import FontRenderer
from .models import Frame
from .texture.texture_manager import TextureManager


class Renderer:

    display_config: DisplayConfig

    def __init__(self, backend: Backend) -> None:
        config_store = StoreFactory.get_instance(Config)
        display_view = config_store.get_view("display", DisplayConfig)
        self.display_config = display_view.get()

        def display_update_callback(display_config: DisplayConfig) -> None:
            self.display_config = display_config
            size = (self.display_config.width, self.display_config.height)
            if (
                size == self.vp.tile
                and self.display_config.scale_mode == self.vp.scale_mode
            ):
                return
            self._compute_viewport()

        display_view.subscribe(display_update_callback)

        self._backend = backend
        w, h = self._backend.size
        self.frame: Frame = np.zeros((h, w, 4), np.uint8)
        self._texture_manager: TextureManager = TextureManager()
        self._font_renderer: FontRenderer = FontRenderer()
        self._compute_viewport()

    def _compute_viewport(self) -> None:
        GRID = (50, 50)

        size = (self.display_config.width, self.display_config.height)
        self.vp = Viewport.compute(
            size, (GRID[0], GRID[1]),
            self.display_config.scale_mode
        )

    def _dim(self) -> None:
        ox, oy = max(self.vp.offsets[0], 0), max(self.vp.offsets[1], 0)
        w = self.vp.grid[0] * self.vp.tile[0]
        h = self.vp.grid[1] * self.vp.tile[1]
        frame_view = self.frame[oy:oy + h, ox:ox + w]

        # Divide rgb(a) channel by two by shifting the bit by one on the right
        np.right_shift(frame_view, 1, out=frame_view)

    def _rect(
        self, x: float, y: float, w: float, h: float
    ) -> tuple[int, int, int, int]:
        x0, y0 = self.vp.to_px(x, y)
        x1, y1 = self.vp.to_px(x + w, y + h)
        return x0, y0, max(x1 - x0, 1), max(y1 - y0, 1)

    def _get_text_position(
        self, text: Text, rendered: npt.NDArray[np.uint8]
    ) -> tuple[float, float]:
        h, w = rendered.shape[:2]
        box = text.box
        bx, by, bw, bh = self._rect(box.x, box.y, box.width, box.height)
        y = by + (bh - h) / 2
        match text.anchor:
            case Anchor.RIGHT:
                x = bx + bw - w
            case Anchor.CENTER:
                x = bx + (bw - w) / 2
            case _:
                x = bx
        return x, y

    @staticmethod
    def _draw(
        buff: npt.NDArray[np.uint8],
        x: float,
        y: float,
        sprite: npt.NDArray[np.uint8],
        masked: bool = True
    ) -> None:
        h, w = sprite.shape[:2]

        x, y = int(x), int(y)
        fx0, fy0 = max(x, 0), max(y, 0)
        fx1, fy1 = min(x + w, buff.shape[1]), min(y + h, buff.shape[0])

        if fx0 > fx1 or fy0 > fy1:
            return
        part = sprite[fy0 - y: fy1 - y, fx0 - x: fx1 - x]
        if masked:
            np.copyto(buff[fy0:fy1, fx0:fx1], part, where=part[..., 3:] > 0)
        else:
            np.copyto(buff[fy0:fy1, fx0:fx1], part)

    def render(self, items: List[Item]) -> None:
        self.frame.fill(0)
        for item in items:
            match item:
                case Dim():
                    self._dim()
                case Text():
                    size = max(round(item.font_size * self.vp.tile[1]), 1)
                    text = self._font_renderer.create_text(
                        item.label, size, item.color
                    )
                    x, y = self._get_text_position(item, text)
                    self._draw(self.frame, x, y, text)
                case Sprite():
                    x, y, w, h = self._rect(item.x, item.y, item.w, item.h)
                    sprite = self._texture_manager.get_asset(
                        item.texture, h, w, item.state
                    )
                    self._draw(self.frame, x, y, sprite)
                case TileMap():
                    bake_map = self._texture_manager.get_tile_map(
                        item.tile_map, self.vp.tile, item.tex_palette
                    )
                    self._draw(
                        self.frame,
                        *self.vp.to_px(item.x, item.y),
                        bake_map,
                        masked=False
                    )
        self._backend.present(self.frame)
