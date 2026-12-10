import random
from typing import Callable, List, Optional, Set, Tuple

import numpy as np

from src.config.config import Config, GameConfig, LevelsConfig
from src.entities.behaviors.ghost_behaviors import (
    blinky_behaviour,
    clyde_behaviour,
    inky_behaviour,
    pinky_behaviour,
)
from src.entities.behaviors.pacman_behavior import pacman_behavior
from src.entities.entity import DIRECTION_ANIM
from src.entities.ghost import Ghost
from src.entities.pacman import Pacman
from src.enums import Direction
from src.enums.ghost_mode import GhostMode
from src.event.event import Event
from src.event.user_event import UserEvent
from src.maze.maze_provider import CORRIDOR, MazeProvider
from src.scenes.scene import Scene
from src.scenes.view.game_view import GameView
from src.scores.score import PlayerScore, Scores
from src.store import Store, StoreFactory, StoreSerializationError
from src.ui import Drawable, Maze
from src.ui.base import Sprite


class GameScene(Scene):

    view: GameView
    tick_count: int
    pacman_desired_direction: Optional[Direction] = None
    levels_config: LevelsConfig
    scores: Scores
    score_store: Store[Scores]
    unsubscribers: List[Callable[[], None]]

    def __init__(self) -> None:
        super().__init__()

        self.tick_count = 0

        config_store = StoreFactory.get_instance(Config)

        levels_view = config_store.get_view(
            "levels", LevelsConfig
        )

        self.levels_config = levels_view.get()

        def levels_update_callback(levels_config: LevelsConfig) -> None:
            self.levels_config = levels_config

        try:
            self.score_store = StoreFactory.create_instance(
                model=Scores,
                save_file_path="data/scores.json"
            )
        except StoreSerializationError:
            self.score_store = StoreFactory.create_instance(
                model=Scores,
                initial=Scores(),
                save_file_path="data/scores.json"
            )

        def scores_update_callback(scores: Scores) -> None:
            self.scores = scores

        self.unsubscribers = [
            levels_view.subscribe(levels_update_callback),
            self.score_store.subscribe_root(scores_update_callback)
        ]

        maze_provider = MazeProvider.get_instance(
            size=(
                self.levels_config.levels[0].width,
                self.levels_config.levels[0].height
            )
        )
        maze_provider.generate(hash(self.levels_config.levels[0].seed))

        pac_gums = np.array(maze_provider.tile_maze == CORRIDOR).astype(
            np.uint8
        )
        super_pac_gums = np.zeros_like(pac_gums)
        used_coordinates: Set[Tuple[int, int]] = set()

        for _ in range(
            min(
                self.levels_config.levels[0].super_pacgums,
                (
                    self.levels_config.levels[0].width
                    * self.levels_config.levels[0].height
                ),
            )
        ):
            new_coord = (
                random.randint(0, maze_provider.size[0] - 1),
                random.randint(0, maze_provider.size[1] - 1),
            )
            while (
                new_coord in used_coordinates
                or not pac_gums[new_coord[0], new_coord[1]]
            ):
                new_coord = (
                    random.randint(0, maze_provider.tile_maze.shape[1] - 1),
                    random.randint(0, maze_provider.tile_maze.shape[0] - 1),
                )

            used_coordinates.add(new_coord)
            pac_gums[new_coord[0], new_coord[1]] = 0
            super_pac_gums[new_coord[0], new_coord[1]] = 1

        maze_dimension = maze_provider.size

        self.view = GameView(
            pacman=Pacman(
                x=maze_dimension[1] - (1 if not maze_dimension[1] % 2 else 0),
                y=maze_dimension[0],
                direction=Direction.UP,
                behavior=pacman_behavior,
                sprite="pacman",
                animation_index=0,
            ),
            ghosts=[Ghost(
                x=maze_dimension[1] * 2 - 1,
                y=1,
                direction=Direction.UP,
                behavior=clyde_behaviour,
                sprite="clyde",
                animation_index=0,
                mode=GhostMode.CHASE
            ), Ghost(
                x=1,
                y=1,
                direction=Direction.UP,
                behavior=blinky_behaviour,
                sprite="blinky",
                animation_index=0,
                mode=GhostMode.CHASE
            ), Ghost(
                x=1,
                y=maze_dimension[0] * 2 - 1,
                direction=Direction.UP,
                behavior=pinky_behaviour,
                sprite="pinky",
                animation_index=0,
                mode=GhostMode.CHASE
            ), Ghost(
                x=maze_dimension[1] * 2 - 1,
                y=maze_dimension[0] * 2 - 1,
                direction=Direction.UP,
                behavior=inky_behaviour,
                sprite="inky",
                animation_index=0,
                mode=GhostMode.CHASE
            )],
            maze=maze_provider.tile_maze,
            pac_gums=pac_gums,
            super_pac_gums=super_pac_gums,
            current_score=PlayerScore(),
            game_config=StoreFactory.get_instance(Config).get_view(
                "game",
                GameConfig
            ).get()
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

    def update(self, events: List[Event]) -> None:
        user_events: List[Event] = []
        for event in events:
            match event:
                case UserEvent():
                    user_events.append(event)
        user_events = self.view.pacman.update(user_events, self.view)
        for ghost in self.view.ghosts:
            user_events = ghost.update(user_events, self.view)
        self.tick_count += 1

    def __del__(self) -> None:
        for unsubscriber in self.unsubscribers:
            unsubscriber()
