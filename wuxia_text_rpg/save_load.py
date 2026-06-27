"""JSON 저장/불러오기."""
import json
from pathlib import Path
from game_state import GameState

SAVE_PATH = Path(__file__).resolve().parent / "savegame.json"


def save_game(state: GameState, path: Path = SAVE_PATH) -> None:
    path.write_text(json.dumps(state.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")


def load_game(path: Path = SAVE_PATH) -> GameState | None:
    if not path.exists():
        return None
    try:
        return GameState.from_dict(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        return None
