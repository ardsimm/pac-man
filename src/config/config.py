from typing import List

from pydantic import BaseModel
from pydantic.fields import Field

from src.config.keys import KeyName
from src.render.viewport import ScaleMode


class KeymapConfig(BaseModel):
    move_up: List[str] = Field(
        default=[KeyName.UP_ARROW.value, KeyName.W.value]
    )
    move_left: List[str] = Field(
        default=[KeyName.LEFT_ARROW.value, KeyName.A.value]
    )
    move_down: List[str] = Field(
        default=[KeyName.DOWN_ARROW.value, KeyName.S.value]
    )
    move_right: List[str] = Field(
        default=[KeyName.RIGHT_ARROW.value, KeyName.D.value]
    )
    pause: List[str] = Field(default=[KeyName.SPACE.value])
    menu: List[str] = Field(default=[KeyName.ESCAPE.value])


class DisplayConfig(BaseModel):
    width: int = Field(default=1000)
    height: int = Field(default=800)
    fullscreen: bool = Field(default=False)
    scale_mode: ScaleMode = Field(default=ScaleMode.fit)
    frame_rate: int = Field(default=60, gt=29, lt=241)

    @property
    def frame_time(self) -> float:
        return 1_000 / self.frame_rate


class Level(BaseModel):
    name: str = Field(min_length=2, default="default")
    seed: str = Field(min_length=1, default="42")
    width: int = Field(gt=5, default=15)
    height: int = Field(gt=5, default=15)
    is_perfect: bool = Field(default=False)
    super_pacgums: int = Field(default=8)


class LevelsConfig(BaseModel):
    levels: List[Level] = Field(default=[Level()])


class GameConfig(BaseModel):
    lives: int = Field(default=3)
    points_per_pacgum: int = Field(default=10)
    points_per_super_pacgum: int = Field(default=50)
    points_per_ghost: int = Field(default=200)
    pacman_speed: int = Field(default=10)
    pacman_corner_cutoff_range: float = Field(default=0.2, gt=0, lt=1)
    ghost_frightened_duration: int = Field(default=5000, gt=1000, lt=42000)
    chase_cycle_duration: int = Field(default=15000, gt=1000, lt=42000)
    scatter_cycle_duration: int = Field(default=5000, gt=1000, lt=42000)


class Config(BaseModel):
    levels: LevelsConfig = Field(default=LevelsConfig())
    keymap: KeymapConfig = Field(default=KeymapConfig())
    game: GameConfig = Field(default=GameConfig())
    display: DisplayConfig = Field(default=DisplayConfig())
