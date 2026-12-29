from typing import Dict, List, Optional

from pydantic.fields import Field
from pydantic.main import BaseModel

from src.config.config import Config, GameConfig
from src.store.store import StoreFactory


class PlayerScore(BaseModel):
    name: str = Field(default="New player")
    ghosts_eaten: int = Field(default=0)
    pacgums_eaten: int = Field(default=0)
    super_pacgmums_eaten: int = Field(default=0)

    @property
    def score(self) -> int:
        game_config = (
            StoreFactory.get_instance(model=Config)
            .get_view("game", GameConfig)
            .get()
        )

        return (
            self.ghosts_eaten * game_config.points_per_ghost
            + self.pacgums_eaten * game_config.points_per_pacgum
            + self.super_pacgmums_eaten * game_config.points_per_super_pacgum
        )


class Scores(BaseModel):
    scores: Dict[str, List[PlayerScore]] = Field(default={})

    def get_highest_score(self, player: str) -> Optional[PlayerScore]:
        player_scores = self.scores.get(player)
        if player_scores is None:
            return None
        return max(player_scores, key=lambda player_score: player_score.score)
