def select_clue_order(public_words: list[dict], persona: str, intersection_map: dict) -> list[dict]:
    preferred_topic = {
        "sports_fan": "sports",
        "entertainment_fan": "entertainment",
        "current_affairs_fan": "current_affairs",
    }[persona]
    return sorted(public_words, key=lambda word: (
        word["topic"] != preferred_topic,
        len(intersection_map.get(word["id"], [])),
    ))
