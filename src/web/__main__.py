from src.app import run

CONFIG_FILE = "data/config/config.json"
SCORES_FILE = "/home/pyodide/save/scores.json"


async def main() -> int:
    return await run(CONFIG_FILE, SCORES_FILE)
