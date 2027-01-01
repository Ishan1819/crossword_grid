def propose_adaptations(analysis: dict, previous_state: dict) -> dict:
    updated = dict(previous_state)
    updated["round"] = int(previous_state.get("round", 0)) + 1

    persona_results = analysis["persona_results"]
    below = [name for name, values in persona_results.items()
             if values["target_status"] == "below_target"]
    above = [name for name, values in persona_results.items()
             if values["target_status"] == "above_target"]

    if below:
        updated["difficulty"] = "easier"
        updated["avoid_obscure_references"] = True
        updated["clue_style"] = "clear_direct_news_summary"
    elif not above:
        updated["difficulty"] = "medium"
        updated["clue_style"] = "clear_news_grounded"
    else:
        updated["difficulty"] = "harder"
        updated["clue_style"] = "recognisable_context_with_specific_detail"

    weakest_topics = [
        topic for topic, values in analysis["topic_performance"].items()
        if values["attempts"] and values["success_rate"] < 0.5
    ]
    if weakest_topics:
        preferred = list(updated.get("preferred_topics", []))
        for topic in weakest_topics:
            if topic not in preferred:
                preferred.append(topic)
        updated["preferred_topics"] = preferred
    return updated
