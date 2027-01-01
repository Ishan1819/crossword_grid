from types import SimpleNamespace

from creator import creator_graph
from creator.models import CreatorSelection, SelectedWord


def _selection(prefix: str) -> CreatorSelection:
    return CreatorSelection(words=[
        SelectedWord(
            article_index=0,
            answer=f"{prefix}{letter}",
            clue=f"A clue describing {prefix}{letter} safely",
        )
        for letter in "ABCDEFGH"
    ])


def test_creator_retry_includes_rejected_answers(monkeypatch):
    selections = [_selection("FIRST"), _selection("SECOND")]
    messages = []

    class FakeAgent:
        def invoke(self, payload):
            messages.append(payload["messages"][0]["content"])
            return {"structured_response": selections[len(messages) - 1]}

    monkeypatch.setattr(creator_graph, "create_creator_agent", lambda _llm: FakeAgent())
    monkeypatch.setattr(
        creator_graph,
        "analyze_news",
        lambda news: {
            "news_date": news["news_date"],
            "articles": [{
                "title": "Test",
                "topic": "sports",
                "text": "Test article",
            }],
        },
    )
    monkeypatch.setattr(
        creator_graph, "select_words",
        lambda _news, selection: [SimpleNamespace(answer=word.answer)
                                  for word in selection.words],
    )
    monkeypatch.setattr(creator_graph, "generate_clues", lambda _news, words: words)

    attempts = 0

    def build_grid(_words):
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise ValueError("grid placement failed")
        return {"grid": ["#########"] * 9, "words": []}

    monkeypatch.setattr(creator_graph, "build_crossword_grid", build_grid)
    monkeypatch.setattr(creator_graph, "assert_valid", lambda _puzzle: None)
    monkeypatch.setattr(creator_graph, "generate_intersection_map", lambda _puzzle: {})

    creator_graph.generate_puzzle(
        {"news_date": "2027-01-01", "articles": []},
        {},
        creator_llm=object(),
    )

    assert len(messages) == 2
    assert "FIRSTA" in messages[1]
    assert "grid placement failed" in messages[1]
