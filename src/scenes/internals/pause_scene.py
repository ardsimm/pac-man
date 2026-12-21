from typing_extensions import List

from src.event import Event
from src.event.navigation_event import NavigationEvent
from src.scenes import Scene
from src.scenes.view import UIView
from src.ui import Box, Button
from src.ui.drawable import Drawable


class PauseScene(Scene):

    view: UIView

    def draw(self) -> List[Drawable]:
        return [
            Button(
                "Pause",
                Box(x=17, y=22.5, width=16, height=5),
                3,
                (255, 255, 255, 255),
            )
        ]

    def update(self, events: List[Event]) -> List[NavigationEvent]:
        return []
