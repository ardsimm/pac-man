import sys
from traceback import print_exception
from typing import List

from src.config.config import Config
from src.engine.engine import Engine
from src.scores.score import PlayerScore
from src.store import StoreException, StoreFactory


class Main:
    @staticmethod
    def main(ac: int, av: List[str]) -> int:
        if ac != 2:
            print(
                "Invalid usage, usage:\nuv run python -m src [config_file]",
                file=sys.stderr,
            )
            return 1
        try:
            StoreFactory.create_instance(
                model=Config,
                save_file_path=av[1]
            )
        except StoreException as exc:
            print(
                f"Error while creating config store:\n{exc}",
                file=sys.stderr
            )
            return 1
        try:
            StoreFactory.create_instance(
                model=PlayerScore,
                initial=PlayerScore(),
                save_file_path="data/scores.json"
            )
        except StoreException as exc:
            print(f"Error while creating score store:\n{exc}", file=sys.stderr)
            return 1
        Engine().run()
        return 0


if __name__ == "__main__":
    try:
        sys.exit(Main.main(len(sys.argv), sys.argv))
    except KeyboardInterrupt:
        print("Interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print("An unhandled error occured:", file=sys.stderr)
        print_exception(e)
        sys.exit(1)
