from typing import Dict, Optional, Tuple

from src.enums import Direction

DIRECTION_ANIM: dict[Direction, str] = {
    Direction.UP: "up",
    Direction.RIGHT: "right",
    Direction.DOWN: "down",
    Direction.LEFT: "left",
}


DIRECTION_DELTA_MAP: Dict[Optional[Direction], Tuple[int, int]] = {
    Direction.UP: (0, -1),
    Direction.RIGHT: (1, 0),
    Direction.DOWN: (0, 1),
    Direction.LEFT: (-1, 0),
    None: (0, 0),
}

DELTA_DIRECTION_MAP: Dict[Tuple[int, int], Optional[Direction]] = {
    (0, -1): Direction.UP,
    (1, 0): Direction.RIGHT,
    (0, 1): Direction.DOWN,
    (-1, 0): Direction.LEFT,
    (0, 0): None,
}

REVERSED_DIRECTIONS: Dict[Direction, Direction] = {
    Direction.UP: Direction.DOWN,
    Direction.RIGHT: Direction.LEFT,
    Direction.DOWN: Direction.UP,
    Direction.LEFT: Direction.RIGHT,
}
