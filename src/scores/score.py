from typing import Dict, List, Optional

from pydantic.fields import Field
from pydantic.main import BaseModel


class PlayerScore(BaseModel):
    name: str = Field(default="New player")
    score: int = Field(default=0)
    ghosts_eaten: int = Field(default=0)
    pacgums_eaten: int = Field(default=0)
    super_pacgmums_eaten: int = Field(default=0)


class Scores(BaseModel):
    scores: Dict[str, List[PlayerScore]] = Field(default={})

    def get_highest_score(self, player: str) -> Optional[PlayerScore]:
        player_scores = self.scores.get(player)
        if player_scores is None:
            return None
        return max(player_scores, key=lambda player_score: player_score.score)
