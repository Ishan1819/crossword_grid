from learning.adaptation_engine import propose_adaptations
from learning.state_manager import atomic_write_json, load_json


def learning_update(round_number: int, news_date: str, analysis: dict,
                    plays: list[dict], previous_state: dict,
                    state_path, log_path) -> dict:
    previous = dict(previous_state)
    updated = propose_adaptations(analysis, previous)

    scores = {play["persona"]: play["words_solved"] for play in plays}
    changed = {
        key: {"from": previous.get(key), "to": updated.get(key)}
        for key in set(previous) | set(updated)
        if previous.get(key) != updated.get(key)
    }

    entry = {
        "round": round_number,
        "news_date": news_date,
        "persona_scores": scores,
        "persona_results": analysis["persona_results"],
        "topic_wise_performance": analysis["topic_performance"],
        "difficult_clues": analysis["difficult_clues"],
        "observations": [
            f"{persona}: {values['correct']} correct, status {values['target_status']}"
            for persona, values in analysis["persona_results"].items()
        ],
        "creator_learned": (
            "Prioritize clearer, less obscure clues and more accessible answers"
            if below_target(scores)
            else "Keep the current balanced difficulty and clue clarity"
        ),
        "what_changed": changed,
        "why": "Changes are based only on deterministic persona and topic results.",
        "previous_settings": previous,
        "updated_settings": updated,
    }

    existing = load_json(log_path, [])
    if not isinstance(existing, list):
        raise RuntimeError(f"Improvement log is not a JSON list: {log_path}")
    existing.append(entry)
    atomic_write_json(state_path, updated)
    atomic_write_json(log_path, existing)
    return updated


def below_target(scores: dict) -> bool:
    return any(score < 5 for score in scores.values())
