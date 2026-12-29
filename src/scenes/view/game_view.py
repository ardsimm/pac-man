import hashlib
from typing import Callable, List

import numpy as np
import numpy.typing as npt

from src.config.config import Config, GameConfig, LevelsConfig
from src.entities.behaviours.ghost_behaviours import (
    blinky_behaviour,
    clyde_behaviour,
    inky_behaviour,
    pinky_behaviour,
)
from src.entities.behaviours.pacman_behaviour import pacman_direction_behaviour
from src.entities.ghost import Ghost
from src.entities.ghost_ids import GhostId
from src.entities.pacman import Pacman
from src.enums import Direction
from src.maze.maze_provider import CORRIDOR, MazeProvider
from src.scenes.view.view import View
from src.scores.score import PlayerScore
from src.store import StoreFactory


class GameView(View):
    pacman: Pacman
    ghosts: List[Ghost]
    pac_gums: npt.NDArray[np.uint8]
    super_pac_gums: npt.NDArray[np.uint8]
    maze_provider: MazeProvider
    game_config: GameConfig
    levels_config: LevelsConfig
    current_score: PlayerScore
    unsubscribers: List[Callable[[], None]]

    def __init__(self) -> None:
        self._get_config()
        self.current_score = PlayerScore()
        self._generate_maze()
        self._init_entities()

    def _get_config(self) -> None:
        config_store = StoreFactory.get_instance(model=Config)
        game_view = config_store.get_view("game", GameConfig)
        levels_view = config_store.get_view("levels", LevelsConfig)

        self.game_config = game_view.get()

        def game_update_callback(game: GameConfig) -> None:
            old = self.game_config.model_copy(deep=True)
            self.game_config = game
            if old.current_level != self.game_config.current_level:
                self._generate_maze()
                self._init_entities()

        self.levels_config = levels_view.get()

        def levels_update_callback(levels: LevelsConfig) -> None:
            self.levels_config = levels

        self.unsubscribers = [
            game_view.subscribe(game_update_callback),
            levels_view.subscribe(levels_update_callback),
        ]

    def _generate_maze(self) -> None:
        self.maze_provider = MazeProvider.get_instance(
            size=(
                self.levels_config.levels[
                    self.game_config.current_level
                ].width,
                self.levels_config.levels[
                    self.game_config.current_level
                ].height,
            )
        )

        self.maze_provider.generate(
            hash(
                self.levels_config.levels[self.game_config.current_level].seed
            )
        )

        self.pac_gums = np.array(
            self.maze_provider.tile_maze == CORRIDOR
        ).astype(np.uint8)
        self.super_pac_gums = np.zeros_like(self.pac_gums)

        seed = hashlib.sha256(
            self.levels_config.levels[
                self.game_config.current_level
            ].seed.encode("utf-8")
        ).hexdigest()
        rng = np.random.default_rng(seed=int(seed, 16))

        pos = np.argwhere(self.pac_gums == 1)

        nb_super = min(
            self.levels_config.levels[
                self.game_config.current_level
            ].super_pacgums,
            len(pos),
        )
        choice = rng.choice(pos, size=nb_super, replace=False)

        if nb_super > 0:
            r, c = choice.T
            self.super_pac_gums[r, c] = 1
            self.pac_gums[r, c] = 0

        print(
            (
                self.levels_config.levels[
                    self.game_config.current_level
                ].width,
                self.levels_config.levels[
                    self.game_config.current_level
                ].width,
            ),
            self.maze_provider.size,
            self.maze_provider.tile_maze.shape,
        )

    def _init_entities(self) -> None:
        maze_dimension = self.maze_provider.size
        self.pacman = Pacman(
            x=maze_dimension[1] - (1 if not maze_dimension[1] % 2 else 0),
            y=maze_dimension[0],
            direction=Direction.UP,
            direction_behaviour=pacman_direction_behaviour,
            sprite="pacman",
            animation_index=0,
            speed=self.game_config.pacman_speed,
        )
        self.ghosts = [
            Ghost(
                x=maze_dimension[1] * 2 - 1,
                y=1,
                corner=(1, 0),
                direction=Direction.UP,
                direction_behaviour=clyde_behaviour,
                id=GhostId.CLYDE,
                sprite=GhostId.CLYDE.value,
                animation_index=0,
                speed=min(self.pacman.speed - 1, int(self.pacman.speed * 0.9)),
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
                speed=min(self.pacman.speed - 1, int(self.pacman.speed * 0.9)),
            ),
            Ghost(
                x=1,
                y=maze_dimension[0] * 2 - 1,
                corner=(0, 1),
                direction=Direction.UP,
                direction_behaviour=pinky_behaviour,
                id=GhostId.PINKY,
                sprite=GhostId.PINKY.value,
                animation_index=0,
                speed=min(self.pacman.speed - 1, int(self.pacman.speed * 0.9)),
            ),
            Ghost(
                x=maze_dimension[1] * 2 - 1,
                y=maze_dimension[0] * 2 - 1,
                corner=(1, 1),
                direction=Direction.UP,
                direction_behaviour=inky_behaviour,
                id=GhostId.INKY,
                sprite=GhostId.INKY.value,
                animation_index=0,
                speed=min(self.pacman.speed - 1, int(self.pacman.speed * 0.9)),
            ),
        ]

    def __del__(self) -> None:
        for unsubscriber in self.unsubscribers:
            unsubscriber()
