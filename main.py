import argparse
import json
import sys
from pathlib import Path

from config import ROOT, create_creator_llm, create_player_llm
from creator.creator_graph import generate_puzzle
from creator.intersection_mapper import generate_intersection_map
from creator.news_analyzer import analyze_news
from evaluation.performance_analyzer import analyze_performance
from learning.learning_graph import learning_update
from learning.state_manager import atomic_write_json, load_creator_state, load_json
from player.player_graph import run_persona


PERSONAS = ("sports_fan", "entertainment_fan", "current_affairs_fan")


def load_news(path: Path) -> dict:
    try:
        with path.open("r", encoding="utf-8") as handle:
            news = json.load(handle)
        if "news_date" not in news or not isinstance(news.get("articles"), list):
            raise ValueError("news JSON requires news_date and articles")
        for article in news["articles"]:
            for key in ("title", "url", "published_date"):
                if key not in article:
                    raise ValueError(f"article missing {key}")
            if article["published_date"] != news["news_date"]:
                raise ValueError("article published_date must match news_date")
        return news
    except (json.JSONDecodeError, OSError, ValueError) as exc:
        raise RuntimeError(f"Could not load news input {path}: {exc}") from exc


def public_puzzle(puzzle: dict) -> dict:
    public_words = []
    for word in puzzle["words"]:
        public_words.append({
            "id": word["id"],
            "direction": word["direction"],
            "row": word["row"],
            "col": word["col"],
            "clue": word["clue"],
            "topic": word["topic"],
            "source": word["source"],
        })
    return {
        "grid": puzzle["grid"],
        "words": public_words,
    }


def run_one_round(puzzle_id: str, news: dict, state: dict,
                  creator_llm, player_llm, learning_history: list[dict] | None = None):
    news = analyze_news(news)
    puzzle = generate_puzzle(news, state, creator_llm, learning_history)
    puzzle["puzzle_id"] = puzzle_id
    private_key = {word["id"]: word for word in puzzle["words"]}
    intersection_map = generate_intersection_map(puzzle)
    public = public_puzzle(puzzle)
    public["intersection_map"] = intersection_map

    plays = []
    records = []
    for persona in PERSONAS:
        play = run_persona(
            persona, public, private_key, news, player_llm=player_llm,
            intersection_map=intersection_map,
        )
        records.extend(play.pop("_evaluation_records"))
        plays.append(play)

    puzzle["plays"] = plays
    return puzzle, analyze_performance(news["news_date"], puzzle, records), plays


def validate_final(puzzle: dict) -> list[str]:
    from check_puzzle import check
    return check(puzzle)


def _behavior_changes(entry: dict) -> dict:
    return {
        key: change for key, change in entry.get("what_changed", {}).items()
        if key != "round"
    }


def _print_creator_settings(state: dict) -> None:
    print(
        "  Active creator settings: "
        f"difficulty={state.get('difficulty')}, "
        f"clue_style={state.get('clue_style')}, "
        f"avoid_obscure_references={state.get('avoid_obscure_references')}, "
        f"preferred_topics={state.get('preferred_topics')}"
    )


def _print_previous_learning(round_number: int, state: dict,
                             history: list[dict]) -> None:
    if history:
        latest = history[-1]
        print(
            f"Before round {round_number}, Creator is using learning from "
            f"round {latest.get('round')} ({latest.get('news_date')}): "
            f"{latest.get('creator_learned')}"
        )
        print(f"  Previous persona scores: {latest.get('persona_scores')}")
        changes = _behavior_changes(latest)
        if changes:
            print(f"  Previous update changed strategy settings: {changes}")
        else:
            print("  Previous update made no additional strategy-setting changes.")
    else:
        print(f"Before round {round_number}, no prior learning history is available.")
    _print_creator_settings(state)


def _print_round_learning(round_number: int, plays: list[dict], state: dict,
                          entry: dict) -> None:
    print(
        f"Round {round_number} completed: "
        + ", ".join(f"{play['persona']}={play['words_solved']}" for play in plays)
    )
    changes = _behavior_changes(entry)
    if changes:
        print(f"  Creator strategy changes for the next puzzle: {changes}")
    else:
        print("  No additional Creator strategy settings changed for the next puzzle.")
    print(f"  Learning note: {entry.get('creator_learned')}")
    _print_creator_settings(state)


def run_training() -> None:
    state_path = ROOT / "state" / "creator_state.json"
    log_path = ROOT / "logs" / "improvement_log.json"
    creator_llm = create_creator_llm()
    player_llm = create_player_llm()

    training_dir = ROOT / "training_news"
    training_files = [training_dir / f"day{i}.json" for i in range(1, 6)]
    missing = [str(path) for path in training_files if not path.exists()]
    if missing:
        raise RuntimeError("Missing training news files:\n" + "\n".join(missing))

    learning_history = load_json(log_path, [])
    if not isinstance(learning_history, list):
        raise RuntimeError(f"Improvement log is not a JSON list: {log_path}")
    completed_dates = {entry.get("news_date") for entry in learning_history}
    for round_number, news_path in enumerate(training_files, start=1):
        news = load_news(news_path)
        if news["news_date"] in completed_dates:
            print(f"Round {round_number} already completed for {news['news_date']}; skipping")
            continue
        state = load_creator_state(state_path)
        _print_previous_learning(round_number, state, learning_history)
        puzzle, analysis, plays = run_one_round(
            f"training-{round_number}", news, state, creator_llm, player_llm,
            learning_history,
        )
        state = learning_update(
            round_number, news["news_date"], analysis, plays,
            state, state_path, log_path,
        )
        completed_dates.add(news["news_date"])
        learning_history = load_json(log_path, [])
        _print_round_learning(round_number, plays, state, learning_history[-1])


def run_final() -> None:
    state_path = ROOT / "state" / "creator_state.json"
    state = load_creator_state(state_path)
    learning_history = load_json(ROOT / "logs" / "improvement_log.json", [])
    if not isinstance(learning_history, list):
        raise RuntimeError("Improvement log is not a JSON list")
    creator_llm = create_creator_llm()
    player_llm = create_player_llm()
    final_dir = ROOT / "final_news"
    final_files = [final_dir / f"day{i}.json" for i in range(1, 4)]
    missing = [str(path) for path in final_files if not path.exists()]
    if missing:
        raise RuntimeError("Missing unseen final news files:\n" + "\n".join(missing))

    training_dates = {
        load_news(ROOT / "training_news" / f"day{i}.json")["news_date"]
        for i in range(1, 6)
    }
    final_news = [load_news(path) for path in final_files]
    final_dates = [news["news_date"] for news in final_news]
    if len(set(final_dates)) != 3 or set(final_dates) & training_dates:
        raise RuntimeError("Final news dates must be unique and unseen in training")

    output_dir = ROOT / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    for index, news in enumerate(final_news, start=1):
        puzzle, _analysis, _plays = run_one_round(
            f"final-{index}", news, state, creator_llm, player_llm,
            learning_history,
        )
        output_path = output_dir / f"final-{index}.json"
        atomic_write_json(output_path, puzzle)
        errors = validate_final(puzzle)
        if errors:
            raise RuntimeError(f"{output_path} failed validation:\n" + "\n".join(errors))
        print(f"Final {index} passed validation: {output_path}")


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("train")
    sub.add_parser("final")
    args = parser.parse_args()
    try:
        if args.command == "train":
            run_training()
        elif args.command == "final":
            run_final()
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
