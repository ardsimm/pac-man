from typing import Iterator

from .components import Button
from .elements import Element, is_visible


def walk(e: Element) -> Iterator[Element]:
    if not is_visible(e):
        return
    yield e
    for c in e.children:
        yield from walk(c)


def focusables(root: Element) -> list[Button]:
    return [e for e in walk(root) if isinstance(e, Button)]


def hit(root: Element, x: float, y: float) -> Button | None:
    for b in focusables(root):
        if b.box.width > 0 and b.box.contain((x, y)):
            return b
    return None
