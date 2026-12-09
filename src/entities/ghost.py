from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING, Callable, Dict, List, Tuple, override

from src.entities.entity import Entity
from src.enums import Direction
from src.enums.ghost_mode import GhostMode
from src.event import Event
from src.maze.maze_provider import CORRIDOR

if TYPE_CHECKING:
    from src.scenes.view.game_view import GameView


class Ghost(Entity):
    mode: GhostMode

    def __init__(
        self,
        x: int,
        y: int,
        direction: Direction,
        sprite: str,
        animation_index: int,
        behavior: Callable[[GameView], Tuple[int, int]],
        mode: GhostMode,
        x_step: float = 0.0,
        y_step: float = 0.0,
    ) -> None:
        super().__init__(
            x,
            y,
            direction,
            sprite,
            animation_index,
            behavior,
            x_step,
            y_step,
        )
        self.mode = mode

    def __get_maze_tile_neighbours(
        self,
        view: GameView,
        current: Tuple[int, int]
    ) -> List[Tuple[int, int]]:
        DIRECTIONS: List[Tuple[int, int]] = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        x, y = current
        maze_h, maze_w = view.maze.shape
        neighbours: List[Tuple[int, int]] = []

        for dx, dy in DIRECTIONS:
            nx, ny = x + dx, y + dy
            if not (0 <= nx < maze_w and 0 <= ny < maze_h):
                continue
            if view.maze[ny, nx] == CORRIDOR:
                neighbours.append((nx, ny))
        return neighbours

    def _bfs(
        self,
        target: Tuple[int, int],
        view: GameView
    ) -> List[Tuple[int, int]]:
        start = (self.x, self.y)
        queue: deque[Tuple[int, int]] = deque([start])
        visited = {start}
        prev_nodes: Dict[Tuple[int, int], Tuple[int, int]] = {}

        while queue:
            current = queue.popleft()
            if current == target:
                break
            for neighbour in self.__get_maze_tile_neighbours(view, current):
                if neighbour in visited:
                    continue
                visited.add(neighbour)
                prev_nodes[neighbour] = current
                queue.append(neighbour)

        if target not in visited:
            return []

        path: List[Tuple[int, int]] = []
        current = target
        while current != start:
            path.append(current)
            current = prev_nodes[current]
        path.reverse()
        return path

    @override
    def update(self, events: List[Event], view: GameView) -> List[Event]:

        if self.x_step <= .1 and self.y_step <= .1:
            path = self._bfs(self.behavior(view), view)
            if path:
                self.nx, self.ny = path[0]
            else:
                self.nx, self.ny = self.x, self.y

        speed = min(
            int(view.game_config.pacman_speed * 0.9),
            view.game_config.pacman_speed - 1
        )

        if self.nx or self.ny:
            self.animation_index += speed
        self.x_step += (self.nx - self.x) * (speed / 100)
        self.y_step += (self.ny - self.y) * (speed / 100)

        if abs(self.x_step) > abs(self.y_step):
            self.y_step = 0.0
        elif abs(self.x_step) < abs(self.y_step):
            self.x_step = 0.0

        if abs(self.x_step) >= 1.0:
            self.x += int(self.x_step)
            self.x_step = 0.0
        if abs(self.y_step) >= 1.0:
            self.y += int(self.y_step)
            self.y_step = 0.0

        return events
