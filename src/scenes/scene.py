from abc import ABC, abstractmethod
from typing import List

from src.event.event import Event
from src.event.navigation_event import NavigationEvent
from src.ui import Drawable


class Scene(ABC):

    z_index: int
    is_fullscreen: bool

    def __init__(self) -> None:
        super().__init__()
        self.z_index = 0
        self.is_fullscreen = True

    @abstractmethod
    def draw(self) -> List[Drawable]:
        pass

    @abstractmethod
    def update(self, events: List[Event]) -> List[NavigationEvent]:
        pass
