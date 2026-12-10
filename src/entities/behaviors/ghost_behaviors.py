from typing import Tuple

from src.entities.ghost import DIRECTION_DELTA_MAP
from src.maze.maze_provider import CORRIDOR
from src.scenes.view.game_view import GameView


def generic_chase_behaviour(view: GameView) -> Tuple[int, int]:
    return (view.pacman.x, view.pacman.y)


def blinky_behaviour(view: GameView) -> Tuple[int, int]:
    maze_h, maze_w = view.maze.shape
    target_x = max(
        min(
            maze_w - 1,
            view.pacman.x + (4 * DIRECTION_DELTA_MAP[view.pacman.direction][0])
        ),
        0
    )
    target_y = max(
        min(
            maze_h - 1,
            view.pacman.y + (4 * DIRECTION_DELTA_MAP[view.pacman.direction][1])
        ),
        0
    )

    pinky = next(ghost for ghost in view.ghosts if ghost.sprite == "pinky")
    while view.maze[target_y, target_x] != CORRIDOR or (
        pinky.x == target_x and pinky.y == target_y
    ) and (target_x != view.pacman.x or target_y != view.pacman.y):
        # Set target 1 tile closer to pacman until it is at a CORRIDOR
        pacman_dx = view.pacman.x - target_x
        pacman_dy = view.pacman.y - target_y
        if target_x != view.pacman.x:
            target_x += pacman_dx
        else:
            target_y += pacman_dy

    return (target_x, target_y)


def pinky_behaviour(view: GameView) -> Tuple[int, int]:
    return (view.pacman.x, view.pacman.y)


def inky_behaviour(view: GameView) -> Tuple[int, int]:
    return (view.pacman.x, view.pacman.y)


def clyde_behaviour(view: GameView) -> Tuple[int, int]:
    return (view.pacman.x, view.pacman.y)
