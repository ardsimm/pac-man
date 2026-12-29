from typing import Mapping, Sequence

from ..base import Item
from ..box import Box
from .elements import Align, Element, Visible, is_visible


class Container:
    def __init__(
        self,
        *children: Element,
        gap: float = 1,
        align: float = 0.5,
        visible: Visible = True,
    ) -> None:
        self.children: Sequence[Element] = children
        self.gap = gap
        self.align = align
        self.visible: Visible = visible
        self.box = Box()

    def _visible_children(self) -> list[Element]:
        return [c for c in self.children if is_visible(c)]

    def items(self) -> list[Item]:
        return [i for c in self._visible_children() for i in c.items()]


class Column(Container):
    def measure(self) -> tuple[float, float]:
        sizes = [c.measure() for c in self._visible_children()]
        if not sizes:
            return 0, 0
        w = max(w for w, _ in sizes)
        h = sum(h for _, h in sizes) + self.gap * (len(sizes) - 1)
        return w, h

    def place(self, x: float, y: float, w: float, h: float) -> None:
        self.box = Box(x, y, w, h)
        for c in self._visible_children():
            cw, ch = c.measure()
            c.place(x + (w - cw) * self.align, y, cw, ch)
            y += ch + self.gap


class Row(Container):
    def measure(self) -> tuple[float, float]:
        sizes = [c.measure() for c in self._visible_children()]
        if not sizes:
            return 0, 0
        w = sum(w for w, _ in sizes) + self.gap * (len(sizes) - 1)
        h = max(h for _, h in sizes)
        return w, h

    def place(self, x: float, y: float, w: float, h: float) -> None:
        self.box = Box(x, y, w, h)
        for c in self._visible_children():
            cw, ch = c.measure()
            c.place(x, y + (h - ch) * self.align, cw, ch)
            x += cw + self.gap


class Screen:
    def __init__(
        self, elements: Mapping[Align, Element], margin: float = 1
    ) -> None:
        self.elements = elements
        self.children: Sequence[Element] = list(elements.values())
        self.margin = margin
        self.visible: Visible = True
        self.box = Box()

    def layout(self, grid: tuple[int, int]) -> None:
        m = self.margin
        self.place(m, m, grid[0] - 2 * m, grid[1] - 2 * m)

    def measure(self) -> tuple[float, float]:
        return self.box.width, self.box.height

    def place(self, x: float, y: float, w: float, h: float) -> None:
        self.box = Box(x, y, w, h)
        for align, c in self.elements.items():
            if not is_visible(c):
                continue
            ax, ay = align.value
            cw, ch = c.measure()
            c.place(x + (w - cw) * ax, y + (h - ch) * ay, cw, ch)

    def items(self) -> list[Item]:
        return [i for c in self.children if is_visible(c) for i in c.items()]
