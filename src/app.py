import sys

from src.config.config import Config
from src.engine.engine import Engine
from src.scores.score import PlayerScore, Scores
from src.store.store import StoreFactory
from src.store.store_exceptions import StoreException, StoreSerializationError


def init_stores(config_path: str, scores_path: str) -> None:
    StoreFactory.create_instance(model=Config, save_file_path=config_path)
    StoreFactory.create_instance(model=PlayerScore, initial=PlayerScore())
    try:
        StoreFactory.create_instance(model=Scores, save_file_path=scores_path)
    except StoreSerializationError:
        StoreFactory.create_instance(
            model=Scores, initial=Scores(), save_file_path=scores_path
        )


async def run(config_path: str, scores_path: str) -> int:
    try:
        init_stores(config_path, scores_path)
    except StoreException as exc:
        print(f"Error while creating stores:\n{exc}", file=sys.stderr)
        return 1
    await Engine().run()
    return 0
