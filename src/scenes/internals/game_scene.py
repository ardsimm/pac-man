from typing import Callable, List, Optional

from src.config.config import Config, DisplayConfig, GameConfig, LevelsConfig
from src.entities.constants import DIRECTION_ANIM
from src.enums import Direction
from src.enums.ghost_mode import GhostMode
from src.enums.navigation_id import NavigationId
from src.event.event import Event
from src.event.event_id import EventId
from src.event.game_event import (
    GhostFrightenEndEvent,
    GhostFrightenStartEvent,
    GhostScatterEndEvent,
    GhostScatterStartEvent,
    PacmanDeathEvent,
    SuperPacgumEatenEvent,
)
from src.event.navigation_event import NavigationEvent
from src.scenes.scene import Scene
from src.scenes.view.game_view import GameView
from src.scores.score import Scores
from src.store import StoreFactory
from src.ui import Drawable, Maze
from src.ui.base import Sprite


class GameScene(Scene):

    view: GameView
    tick_count: int
    pacman_desired_direction: Optional[Direction] = None
    game_config: GameConfig
    display_config: DisplayConfig
    levels_config: LevelsConfig
    scores: Scores
    unsubscribers: List[Callable[[], None]]
    ghosts_frightened_tick: Optional[int] = None
    last_cycle_change_tick = 0
    current_cycle: GhostMode = GhostMode.CHASE

    def _subscribe_config(self) -> None:
        config_store = StoreFactory.get_instance(Config)
        self.game_view = config_store.get_view("game", GameConfig)
        self.game_config = self.game_view.get()

        def game_update_callback(game: GameConfig) -> None:
            self.game_config = game

        display_view = config_store.get_view("display", DisplayConfig)

        self.display_config = display_view.get()

        def display_update_callback(display: DisplayConfig) -> None:
            self.display_config = display

        levels_view = config_store.get_view("levels", LevelsConfig)

        self.levels_config = levels_view.get()

        def levels_update_callback(levels: LevelsConfig) -> None:
            self.levels_config = levels

        self.unsubscribers = [
            self.game_view.subscribe(game_update_callback),
            display_view.subscribe(display_update_callback),
            levels_view.subscribe(levels_update_callback),
        ]

    def __init__(self) -> None:
        super().__init__()

        self.tick_count = 0
        self._subscribe_config()
        self.view = GameView()

    def update(self, events: List[Event]) -> List[NavigationEvent]:
        for event in events:
            if event.event_id == EventId.DEBUG_NEXT_LEVEL:
                print("Debug next level !")
                self.game_config.current_level += 1
                self.game_config.current_level %= len(
                    self.levels_config.levels
                )
                self.game_view.set(self.game_config)

        events = self.view.pacman.update(events, self.view)
        filtered_events: List[Event] = []
        for event in events:
            if isinstance(event, SuperPacgumEatenEvent):
                filtered_events.append(GhostFrightenStartEvent())
                self.ghosts_frightened_tick = self.tick_count
                self.current_cycle = GhostMode.FRIGHTENED
                self.last_cycle_change_tick = self.tick_count
            elif isinstance(event, PacmanDeathEvent):
                return [NavigationEvent(navigate_to=NavigationId.GAME_OVER)]
            else:
                filtered_events.append(event)

        if self.ghosts_frightened_tick:
            time_since_frightened = (
                self.tick_count - self.ghosts_frightened_tick
            ) * self.display_config.frame_time
            if (
                time_since_frightened
                >= self.game_config.ghost_frightened_duration
            ):
                self.ghosts_frightened_tick = None
                filtered_events.append(GhostFrightenEndEvent())
                self.current_cycle = GhostMode.CHASE
                self.last_cycle_change_tick = self.tick_count

        time_since_cycle_change = (
            self.tick_count - self.last_cycle_change_tick
        ) * self.display_config.frame_time

        if self.current_cycle == GhostMode.CHASE and (
            time_since_cycle_change >= self.game_config.chase_cycle_duration
        ):
            self.last_cycle_change_tick = self.tick_count
            filtered_events.append(GhostScatterStartEvent())
            self.current_cycle = GhostMode.SCATTER
        elif self.current_cycle == GhostMode.SCATTER and (
            time_since_cycle_change >= self.game_config.scatter_cycle_duration
        ):
            self.last_cycle_change_tick = self.tick_count
            filtered_events.append(GhostScatterEndEvent())
            self.current_cycle = GhostMode.CHASE

        for ghost in self.view.ghosts:
            events = ghost.update(filtered_events, self.view)
        self.tick_count += 1
        return []

    def draw(self) -> List[Drawable]:
        return [
            Maze(
                0,
                0,
                self.view.maze_provider.tile_maze,
                self.view.pac_gums,
                self.view.super_pac_gums,
            ),
            Sprite(
                f"{self.view.pacman.sprite}/"
                f"{DIRECTION_ANIM[self.view.pacman.direction]}",
                self.view.pacman.x + self.view.pacman.x_step,
                self.view.pacman.y + self.view.pacman.y_step,
                1,
                1,
                self.view.pacman.animation_index // 25,
            ),
            Sprite(
                f"{self.view.ghosts[0].sprite}/"
                f"{DIRECTION_ANIM[self.view.ghosts[0].direction]}",
                self.view.ghosts[0].x + self.view.ghosts[0].x_step,
                self.view.ghosts[0].y + self.view.ghosts[0].y_step,
                1,
                1,
                self.view.ghosts[0].animation_index // 25,
            ),
            Sprite(
                f"{self.view.ghosts[1].sprite}/"
                f"{DIRECTION_ANIM[self.view.ghosts[1].direction]}",
                self.view.ghosts[1].x + self.view.ghosts[1].x_step,
                self.view.ghosts[1].y + self.view.ghosts[1].y_step,
                1,
                1,
                self.view.ghosts[1].animation_index // 25,
            ),
            Sprite(
                f"{self.view.ghosts[2].sprite}/"
                f"{DIRECTION_ANIM[self.view.ghosts[2].direction]}",
                self.view.ghosts[2].x + self.view.ghosts[2].x_step,
                self.view.ghosts[2].y + self.view.ghosts[2].y_step,
                1,
                1,
                self.view.ghosts[2].animation_index // 25,
            ),
            Sprite(
                f"{self.view.ghosts[3].sprite}/"
                f"{DIRECTION_ANIM[self.view.ghosts[0].direction]}",
                self.view.ghosts[3].x + self.view.ghosts[3].x_step,
                self.view.ghosts[3].y + self.view.ghosts[3].y_step,
                1,
                1,
                self.view.ghosts[3].animation_index // 25,
            ),
        ]

    def __del__(self) -> None:
        for unsubscriber in self.unsubscribers:
            unsubscriber()
