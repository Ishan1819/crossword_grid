import json
from pathlib import Path


DEFAULT_STATE = {
    "preferred_topics": ["sports", "entertainment", "current_affairs"],
    "clue_style": "clear_news_grounded",
    "difficulty": "medium",
    "avoid_obscure_references": True,
    "round": 0,
}


def load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (json.JSONDecodeError, OSError) as exc:
        raise RuntimeError(f"Could not load {path}: {exc}") from exc


def load_creator_state(path: Path) -> dict:
    state = load_json(path, DEFAULT_STATE.copy())
    for key, value in DEFAULT_STATE.items():
        state.setdefault(key, value)
    return state


def atomic_write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")
    temporary.replace(path)
