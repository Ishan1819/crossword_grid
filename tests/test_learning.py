from learning.adaptation_engine import propose_adaptations


def test_learning_updates_difficulty_when_below_target():
    state = {"round": 0, "difficulty": "medium",
             "clue_style": "clear_news_grounded",
             "preferred_topics": ["sports"]}
    analysis = {
        "persona_results": {
            "sports_fan": {"correct": 3, "target_status": "below_target"},
        },
        "topic_performance": {
            "sports": {"attempts": 8, "correct": 3, "success_rate": 0.375},
        },
    }
    updated = propose_adaptations(analysis, state)
    assert updated["difficulty"] == "easier"
    assert updated["round"] == 1
