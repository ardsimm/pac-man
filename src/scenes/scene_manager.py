from typing import Optional

import numpy as np

from src.config.config import Config, KeymapConfig
from src.enums.navigation_id import NavigationId
from src.event.event import Event
from src.event.event_id import EventId
from src.event.system_event import KeyDownEvent
from src.event.user_event import UserEvent
from src.scenes import Scene
from src.scenes.internals.game_scene import GameScene
from src.scenes.internals.pause_scene import PauseScene
from src.scenes.internals.ui_scene import UIScene
from src.scenes.scene_type import SceneType
from src.store import StoreFactory
from src.ui.base import Dim, Item


class SceneManager:

    __instance: Optional["SceneManager"] = None
    frame: np.ndarray
    __scene_stack: list[Scene]
    __scenes: dict[SceneType, Scene]
    keymap: KeymapConfig

    def __init__(self) -> None:
        config_store = StoreFactory.get_instance(Config)
        keymap_view = config_store.get_view("keymap", KeymapConfig)
        self.keymap = config_store.select(keymap_view)

        def keymap_update_callback(keymap: KeymapConfig) -> None:
            self.keymap = keymap

        keymap_view.subscribe(keymap_update_callback)

        self.__scenes = {
            SceneType.GAME_SCENE: GameScene(),
            SceneType.MAIN_MENU_SCENE: UIScene(),
            SceneType.PAUSE_SCENE: PauseScene(),
            SceneType.GAME_OVER_SCENE: UIScene(),
            SceneType.GAME_WON_SCENE: UIScene(),
        }

        # remove z_index in the future to just use is_fullscreen
        self.__scenes[SceneType.GAME_SCENE].z_index = 0
        self.__scene_stack = [
            self.__scenes[SceneType.GAME_SCENE],
        ]

    def __pop_scene_stack(self) -> Scene:
        poped = self.__scene_stack[0]
        self.__scene_stack.remove(poped)
        for i, stacked_scene in enumerate(self.__scene_stack):
            stacked_scene.z_index = i
        self.__scene_stack.sort(key=lambda scene: scene.z_index)
        return poped

    def __append_scene_stack(self, scene: Scene) -> None:
        scene.z_index = 0
        for i, stacked_scene in enumerate(self.__scene_stack):
            stacked_scene.z_index = i + 1
        self.__scene_stack.append(scene)
        self.__scene_stack.sort(key=lambda scene: scene.z_index)

    def map_events(self, events: list[KeyDownEvent]) -> list[Event]:
        mapped_events: list[Event] = []
        for event in events:
            match event:
                case KeyDownEvent():
                    if event.keyname.value in self.keymap.move_up:
                        mapped_events.append(UserEvent(EventId.MOVE_UP))
                    if event.keyname.value in self.keymap.move_left:
                        mapped_events.append(UserEvent(EventId.MOVE_LEFT))
                    if event.keyname.value in self.keymap.move_right:
                        mapped_events.append(UserEvent(EventId.MOVE_RIGHT))
                    if event.keyname.value in self.keymap.move_down:
                        mapped_events.append(UserEvent(EventId.MOVE_DOWN))
                    if event.keyname.value in self.keymap.pause:
                        mapped_events.append(UserEvent(EventId.PAUSE))
                    if event.keyname.value in self.keymap.menu:
                        mapped_events.append(UserEvent(EventId.MENU))
                    if event.keyname.value in self.keymap.debug_next_level:
                        mapped_events.append(
                            UserEvent(EventId.DEBUG_NEXT_LEVEL)
                        )
        return mapped_events

    def update(self, events: list[Event]) -> None:
        if not len(self.__scene_stack):
            return
        navigation_events = self.__scene_stack[
            len(self.__scene_stack) - 1
        ].update(
            self.map_events(
                [event for event in events if isinstance(event, KeyDownEvent)]
            )
        )
        next_scene: Optional[SceneType] = None
        for navigation_event in navigation_events:
            if navigation_event.navigate_to == NavigationId.MAIN_MENU:
                next_scene = SceneType.MAIN_MENU_SCENE
            if navigation_event.navigate_to == NavigationId.GAME:
                next_scene = SceneType.GAME_SCENE
            if navigation_event.navigate_to == NavigationId.WIN_SCREEN:
                next_scene = SceneType.GAME_WON_SCENE
            if navigation_event.navigate_to == NavigationId.GAME_OVER:
                next_scene = SceneType.GAME_OVER_SCENE
        if next_scene:
            self.stack_scene(next_scene)

    def draw(self) -> list[Item]:
        items: list[Item] = []
        for scene in self.__scene_stack:
            if not scene.is_fullscreen:
                items.append(Dim())
            for drawable in scene.draw():
                items.extend(drawable.items())
        return items

    @classmethod
    def get_instance(cls) -> "SceneManager":
        if cls.__instance is None:
            cls.__instance = SceneManager()
        return cls.__instance

    def stack_scene(self, scene_type: SceneType) -> None:
        scene = self.__scenes[scene_type]
        if scene in self.__scene_stack:
            self.__scene_stack.remove(scene)
        if scene.is_fullscreen:
            while len(self.__scene_stack):
                self.__pop_scene_stack()
        self.__append_scene_stack(self.__scenes[scene_type])
