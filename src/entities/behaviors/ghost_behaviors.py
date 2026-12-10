from typing import Tuple

from src.entities.ghost import DIRECTION_DELTA_MAP
from src.enums import Direction
from src.maze.maze_provider import CORRIDOR
from src.scenes.view.game_view import GameView


def generic_chase_behaviour(view: GameView) -> Tuple[int, int]:
    return (view.pacman.x, view.pacman.y)

def blinky_behaviour(view: GameView) -> Tuple[int, int]:
    maze_h, maze_w = view.maze.shape
    target_x = max(
        min(
            maze_w,
            view.pacman.x + (4 * DIRECTION_DELTA_MAP[view.pacman.direction][0])
        ),
        0
    )
    target_y = max(
        min(
            maze_h,
            view.pacman.y + (4 * DIRECTION_DELTA_MAP[view.pacman.direction][1])
        ),
        0
    )

    while view.maze[target_y, target_x] != CORRIDOR:
        # Set target 1 tile closer to pacman until it is at a CORRIDOR
        if target_x != view.pacman.x:
            target_x -= 1 * DIRECTION_DELTA_MAP[view.pacman.direction][0]
        else:
            target_y -= 1 * DIRECTION_DELTA_MAP[view.pacman.direction][1]

    return (target_x, target_y)

def pinky_behaviour(view: GameView) -> Tuple[int, int]:
    return (view.pacman.x, view.pacman.y)

def inky_behaviour(view: GameView) -> Tuple[int, int]:
    return (view.pacman.x, view.pacman.y)

def clyde_behaviour(view: GameView) -> Tuple[int, int]:
    return (view.pacman.x, view.pacman.y)
