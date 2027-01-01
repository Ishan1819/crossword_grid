def analyze_performance(news_date: str, puzzle: dict, evaluation_records: list[dict]) -> dict:
    words = {word["id"]: word for word in puzzle["words"]}
    persona_results = {}
    topic_totals = {}
    difficult = {}

    for record in evaluation_records:
        persona = record["persona"]
        persona_results.setdefault(persona, {"attempts": 0, "correct": 0, "incorrect": 0})
        persona_results[persona]["attempts"] += 1
        persona_results[persona]["correct" if record["correct"] else "incorrect"] += 1
        word = words[record["clue_id"]]
        topic = word["topic"]
        topic_totals.setdefault(topic, {"correct": 0, "attempts": 0})
        topic_totals[topic]["attempts"] += 1
        topic_totals[topic]["correct"] += int(record["correct"])
        if not record["correct"]:
            difficult[record["clue_id"]] = difficult.get(record["clue_id"], 0) + 1

    for persona, values in persona_results.items():
        values["target_status"] = (
            "within_target" if 5 <= values["correct"] <= 6
            else "below_target" if values["correct"] < 5
            else "above_target"
        )
    for topic, values in topic_totals.items():
        values["success_rate"] = round(values["correct"] / values["attempts"], 3)

    return {
        "news_date": news_date,
        "persona_results": persona_results,
        "topic_performance": topic_totals,
        "difficult_clues": [
            {"clue_id": clue_id, "misses": misses}
            for clue_id, misses in sorted(difficult.items(), key=lambda item: item[1], reverse=True)
        ],
    }
