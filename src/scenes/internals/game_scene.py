import hashlib
from typing import Callable, List, Optional

import numpy as np

from src.config.config import Config, DisplayConfig, GameConfig, LevelsConfig
from src.entities.behaviours.ghost_behaviours import (
    blinky_behaviour,
    clyde_behaviour,
    inky_behaviour,
    pinky_behaviour,
)
from src.entities.behaviours.pacman_behaviour import (
    pacman_direction_behaviour,
)
from src.entities.constants import DIRECTION_ANIM
from src.entities.ghost import Ghost
from src.entities.ghost_ids import GhostId
from src.entities.pacman import Pacman
from src.enums import Direction
from src.enums.ghost_mode import GhostMode
from src.enums.navigation_id import NavigationId
from src.event import GameEvent
from src.event.event import Event
from src.event.game_event import (
    GhostFrightenEndEvent,
    GhostFrightenStartEvent,
    GhostScatterEndEvent,
    GhostScatterStartEvent,
    PacmanDeathEvent,
    SuperPacgumEatenEvent,
)
from src.event.navigation_event import NavigationEvent
from src.maze.maze_provider import CORRIDOR, MazeProvider
from src.scenes.scene import Scene
from src.scenes.view.game_view import GameView
from src.scores.score import PlayerScore, Scores
from src.store import Store, StoreFactory
from src.ui import Drawable, Maze
from src.ui.base import Sprite


class GameScene(Scene):

    view: GameView
    tick_count: int
    pacman_desired_direction: Optional[Direction] = None
    game_config: GameConfig
    levels_config: LevelsConfig
    display_config: DisplayConfig
    scores: Scores
    score_store: Store[Scores]
    unsubscribers: List[Callable[[], None]]
    ghosts_frightened_tick: Optional[int] = None
    last_cycle_change_tick = 0
    current_cycle: GhostMode = GhostMode.CHASE

    def __init__(self) -> None:
        super().__init__()

        self.tick_count = 0

        config_store = StoreFactory.get_instance(Config)
        self.score_store = StoreFactory.get_instance(Scores)
        self.scores = self.score_store.get()

        game_config_view = config_store.get_view("game", GameConfig)
        levels_view = config_store.get_view("levels", LevelsConfig)

        self.game_config = game_config_view.get()
        self.levels_config = levels_view.get()

        def game_update_callback(game_config: GameConfig) -> None:
            self.game_config = game_config

        def levels_update_callback(levels_config: LevelsConfig) -> None:
            self.levels_config = levels_config

        def scores_update_callback(scores: Scores) -> None:
            self.scores = scores

        display_view = config_store.get_view("display", DisplayConfig)

        def display_update_callback(display: DisplayConfig) -> None:
            self.display_config = display

        self.display_config = display_view.get()

        self.unsubscribers = [
            game_config_view.subscribe(game_update_callback),
            levels_view.subscribe(levels_update_callback),
            self.score_store.subscribe_root(scores_update_callback),
            display_view.subscribe(display_update_callback)
        ]

        maze_provider = MazeProvider.get_instance(
            size=(
                self.levels_config.levels[0].width,
                self.levels_config.levels[0].height,
            )
        )
        maze_provider.generate(hash(self.levels_config.levels[0].seed))

        pac_gums = np.array(maze_provider.tile_maze == CORRIDOR).astype(
            np.uint8
        )
        super_pac_gums = np.zeros_like(pac_gums)

        seed = hashlib.sha256(
            self.levels_config.levels[0].seed.encode("utf-8")
        ).hexdigest()
        rng = np.random.default_rng(seed=int(seed, 16))

        pos = np.argwhere(pac_gums == 1)

        nb_super = min(self.levels_config.levels[0].super_pacgums, len(pos))
        choice = rng.choice(pos, size=nb_super, replace=False)

        if nb_super > 0:
            r, c = choice.T
            super_pac_gums[r, c] = 1
            pac_gums[r, c] = 0

        maze_dimension = maze_provider.size

        pacman = Pacman(
            x=maze_dimension[1] - (1 if not maze_dimension[1] % 2 else 0),
            y=maze_dimension[0],
            direction=Direction.UP,
            direction_behaviour=pacman_direction_behaviour,
            sprite="pacman",
            animation_index=0,
            speed=self.game_config.pacman_speed,
        )
        self.view = GameView(
            pacman=pacman,
            ghosts=[
                Ghost(
                    x=maze_dimension[1] * 2 - 1,
                    y=1,
                    corner=(1, 0),
                    direction=Direction.UP,
                    direction_behaviour=clyde_behaviour,
                    id=GhostId.CLYDE,
                    sprite=GhostId.CLYDE.value,
                    animation_index=0,
                    speed=min(
                        pacman.speed - 1,
                        int(pacman.speed * 0.9)
                    ),
                ),
                Ghost(
                    x=1,
                    y=1,
                    corner=(0, 0),
                    direction=Direction.UP,
                    direction_behaviour=blinky_behaviour,
                    id=GhostId.BLINKY,
                    sprite=GhostId.BLINKY.value,
                    animation_index=0,
                    speed=min(
                        pacman.speed - 1,
                        int(pacman.speed * 0.9)
                    ),
                ), Ghost(
                    x=1,
                    y=maze_dimension[0] * 2 - 1,
                    corner=(0, 1),
                    direction=Direction.UP,
                    direction_behaviour=pinky_behaviour,
                    id=GhostId.PINKY,
                    sprite=GhostId.PINKY.value,
                    animation_index=0,
                    speed=min(
                        pacman.speed - 1,
                        int(pacman.speed * 0.9)
                    ),
                ), Ghost(
                    x=maze_dimension[1] * 2 - 1,
                    y=maze_dimension[0] * 2 - 1,
                    corner=(1, 1),
                    direction=Direction.UP,
                    direction_behaviour=inky_behaviour,
                    id=GhostId.INKY,
                    sprite=GhostId.INKY.value,
                    animation_index=0,
                    speed=min(
                        pacman.speed - 1,
                        int(pacman.speed * 0.9)
                    ),
                )
            ],
            maze=maze_provider.tile_maze,
            pac_gums=pac_gums,
            super_pac_gums=super_pac_gums,
            current_score=PlayerScore(),
            game_config=self.game_config,
        )
        self.view.init()

    def draw(self) -> List[Drawable]:
        return [
            Maze(
                0,
                0,
                self.view.maze,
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

    def update(self, events: List[Event]) -> List[NavigationEvent]:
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
                (self.tick_count - self.ghosts_frightened_tick)
                * self.display_config.frame_time
            )
            if (
                time_since_frightened
                >= self.game_config.ghost_frightened_duration
            ):
                self.ghosts_frightened_tick = None
                filtered_events.append(GhostFrightenEndEvent())
                self.current_cycle = GhostMode.CHASE
                self.last_cycle_change_tick = self.tick_count

        time_since_cycle_change = (
            (self.tick_count - self.last_cycle_change_tick)
            * self.display_config.frame_time
        )

        if (
            self.current_cycle == GhostMode.CHASE
            and (
                time_since_cycle_change
                >= self.game_config.chase_cycle_duration)
        ):
            self.last_cycle_change_tick = self.tick_count
            filtered_events.append(GhostScatterStartEvent())
            self.current_cycle = GhostMode.SCATTER
        elif (
            self.current_cycle == GhostMode.SCATTER
            and (
                time_since_cycle_change
                >= self.game_config.scatter_cycle_duration
            )
        ):
            self.last_cycle_change_tick = self.tick_count
            filtered_events.append(GhostScatterEndEvent())
            self.current_cycle = GhostMode.CHASE

        for ghost in self.view.ghosts:
            events = ghost.update(filtered_events, self.view)
        self.tick_count += 1
        return []

    def __del__(self) -> None:
        for unsubscriber in self.unsubscribers:
            unsubscriber()
