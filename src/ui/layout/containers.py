from dataclasses import field

from src.ui import Box
from src.ui.layout.elements import Element, Visible, is_visible


class Columns:
    def __init__(self, *childrens: Element, gap: float = 1, align: float = 0.5, visible: Visible = True) -> None:
        self.childrens: tuple[Element, ...] = childrens
        self.gap: float = gap
        self.align: float = align
        self.box: Box = field(default_factory=Box)
        self.visible = visible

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


class Row:
    def __init__(self, *childrens: Element, gap: float = 1, align: float = 0.5, visible: Visible = True) -> None:
        self.childrens: tuple[Element, ...] = childrens
        self.gap: float = gap
        self.align: float = align
        self.box: Box = field(default_factory=Box)
        self.visible = visible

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