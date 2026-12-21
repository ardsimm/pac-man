import asyncio
import time
from typing import Callable, List

from src.backend import Backend
from src.config.config import Config
from src.engine.clock import Clock
from src.event import Event, EventId
from src.render.renderer import Renderer
from src.scenes.scene_manager import SceneManager
from src.store.store import StoreFactory


class Engine:

    last_ts: int
    running: bool = True
    clock: Clock
    scene_manager: SceneManager
    renderer: Renderer
    backend: Backend
    config: Config
    unsubscribers: List[Callable[[], None]]

    def __init__(
        self,
    ) -> None:
        self.clock = Clock(max_ticks=5, tick_rate=60, ts=time.time_ns())
        self.scene_manager = SceneManager()
        self.backend = Backend.init("pygame")
        self.renderer = Renderer(self.backend)

        config_store = StoreFactory.get_instance(Config)

        def config_update_callback(config: Config) -> None:
            self.config = config

        self.unsubscribers = [
            config_store.subscribe_root(config_update_callback)
        ]

        self.config = config_store.get()

    def tick(self, events: List[Event]) -> None:
        self.scene_manager.update(events)

    def draw(self) -> None:
        self.renderer.render(self.scene_manager.draw())

    async def run(self) -> None:
        pending: list[Event] = []
        while self.running:
            events = self.backend.poll_events()
            for event in events:
                if event.event_id == EventId.QUIT:
                    self.running = False
                    return
                else:
                    pending.append(event)
            ticks_count = self.clock.get_ticks()
            if ticks_count > 0:
                for _ in range(ticks_count):
                    self.tick(pending)
                    pending = []
                self.draw()
            else:
                await asyncio.sleep(
                    self.clock.time_to_next_tick / 1_000_000_000
                )
