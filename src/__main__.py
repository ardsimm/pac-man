import asyncio
import sys
from traceback import print_exception

from src.app import run

SCORES_FILE = "data/scores.json"
USAGE = "Invalid usage, usage:\nuv run python -m src [config_file]"

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(USAGE, file=sys.stderr)
        sys.exit(1)
    try:
        sys.exit(asyncio.run(run(sys.argv[1], SCORES_FILE)))
    except KeyboardInterrupt:
        print("Interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print("An unhandled error occured:", file=sys.stderr)
        print_exception(e)
        sys.exit(1)
