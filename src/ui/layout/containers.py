from dataclasses import field
from typing import Mapping, Sequence

from src.ui import Box, Item
from src.ui.drawable import Drawable
from src.ui.layout.elements import Align, Element, Visible, is_visible


class Container:
    def __init__(self, *childrens: Element, gap: float = 1, align: float = 0.5, visible: Visible = True) -> None:
        self.childrens: tuple[Element, ...] = childrens
        self.gap: float = gap
        self.align: float = align
        self.box: Box = field(default_factory=Box)
        self.visible = visible

    def items(self) -> list[Item]:
        return [i for c in self.childrens if is_visible(c) for i in c.items()]

class Columns(Container):
    def measure(self) -> tuple[float, float]:
        sizes = [c.measure() for c in self.childrens if is_visible(c)]
        if not sizes:
            return (0, 0)
        w = max(w for w, _ in sizes)
        h = sum(h for _, h in sizes) + self.gap + (len(sizes) - 1)
        return w, h

    def place(self, x: float, y: float, w: float, h: float) -> None:
        self.box = Box(x, y, w, h)
        for c in self.childrens:
            if not is_visible(c):
                continue
            cw, ch = c.measure()
            c.place(x + (w - cw) * self.align, y, cw, ch)
            y += ch + self.gap


class Row(Container):
    def measure(self) -> tuple[float, float]:
        sizes = [c.measure() for c in self.childrens if is_visible(c)]
        if not sizes:
            return (0, 0)
        h = max(h for _, h in sizes)
        w = sum(w for w, _ in sizes) + self.gap + (len(sizes) - 1)
        return w, h

    def place(self, x: float, y: float, w: float, h: float) -> None:
        self.box = Box(x, y, w, h)
        for c in self.childrens:
            if not is_visible(c):
                continue
            cw, ch = c.measure()
            c.place(x, y + (h - ch) * self.align, cw, ch)
            x += cw + self.gap


class Screen:
    def __init__(self, elements: Mapping[Align, Element], margin: float = 1) -> None:
        self.elements = elements
        self.children: Sequence[Element] = list(elements.values())
        self.margin = margin
        self.visible: Visible = True
        self.box = Box()

    def layout(self, grid: tuple[int, int]) -> None:
        m = self.margin
        self.place(m, m, grid[0] - 2 * m, grid[1] - 2 * m)

    def place(self, x: float, y: float, w: float, h: float) -> None:
        self.box = Box(x, y, w, h)
        for align, c in self.elements.items():
            if not is_visible(c):
                continue
            ax, ay = align.value
            cw, ch = c.measure()
            c.place(x + (w - cw) * ax, y + (h - ch) * ay, cw, ch)

    def measure(self) -> tuple[float, float]:
        return self.box.width, self.box.height
        
    def items(self) -> list[Drawable]:
        return [i for c in self.children for i in c.items()]