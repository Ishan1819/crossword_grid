from creator import creator_graph
from player import player_graph


def test_creator_agent_receives_creator_model(monkeypatch):
    captured = {}
    monkeypatch.setattr(
        creator_graph,
        "create_agent",
        lambda **kwargs: captured.update(kwargs),
    )
    creator_llm = object()

    creator_graph.create_creator_agent(creator_llm)

    assert captured["model"] is creator_llm


def test_player_agent_receives_player_model(monkeypatch):
    captured = {}
    monkeypatch.setattr(
        player_graph,
        "create_agent",
        lambda **kwargs: captured.update(kwargs),
    )
    player_llm = object()

    player_graph.create_player_agent(player_llm, "sports_fan", "prompt", [])

    assert captured["model"] is player_llm
