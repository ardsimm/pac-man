from dataclasses import dataclass
from typing import Callable, List

import numpy as np
import numpy.typing as npt

from src.config.config import Config, GameConfig
from src.entities.ghost import Ghost
from src.entities.pacman import Pacman
from src.scenes.view.view import View
from src.scores.score import PlayerScore
from src.store import StoreFactory


@dataclass()
class GameView(View):
    pacman: Pacman
    ghosts: List[Ghost]
    pac_gums: npt.NDArray[np.uint8]
    super_pac_gums: npt.NDArray[np.uint8]
    maze: npt.NDArray[np.uint8]
    game_config: GameConfig
    current_score: PlayerScore

    def init(self) -> None:
        config_store = StoreFactory.get_instance(Config)
        game_view = config_store.get_view("game", GameConfig)

        def game_config_update_callback(new_game_config: GameConfig) -> None:
            self.game_config = new_game_config

        self.unsubscribers = [
            game_view.subscribe(game_config_update_callback)
        ]

    def __del__(self) -> None:
        for unsubscriber in self.unsubscribers:
            unsubscriber()
