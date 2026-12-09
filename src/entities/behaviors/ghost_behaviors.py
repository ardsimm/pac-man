from typing import Tuple

from src.scenes.view.game_view import GameView


def generic_chase_behaviour(view: GameView) -> Tuple[int, int]:
    return (view.pacman.x, view.pacman.y)
