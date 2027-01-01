from creator.models import ArticleModel, WordModel
from creator.grid_builder import build_crossword_grid
from creator.grid_validator import assert_valid
from creator.intersection_mapper import generate_intersection_map
from check_puzzle import check


def test_grid_contains_eight_connected_words():
    source = ArticleModel(title="Test", url="https://example.com/test",
                          published_date="2027-01-01", topic="sports")
    answers = ["TRAILER", "WICKET", "ALBUM", "BUDGET",
               "MEDAL", "MERGER", "ACTOR", "SINGER"]
    words = [
        WordModel(answer=answer, clue=f"Clue {index}",
                  topic="sports", source=source)
        for index, answer in enumerate(answers)
    ]
    puzzle = build_crossword_grid(words)
    puzzle["puzzle_id"] = "test"
    puzzle["news_date"] = "2027-01-01"
    ids = [word["id"] for word in puzzle["words"]]
    puzzle["plays"] = [
        {
            "persona": persona,
            "attempts": [{"word": word_id, "guess": next(
                word["answer"] for word in puzzle["words"] if word["id"] == word_id
            )} for word_id in ids],
            "gave_up": False,
            "words_solved": 8,
        }
        for persona in ("sports_fan", "entertainment_fan", "current_affairs_fan")
    ]
    assert_valid(puzzle)
    assert len(puzzle["grid"]) == 9
    assert all(len(row) == 9 for row in puzzle["grid"])
    assert len(puzzle["words"]) == 8
    assert generate_intersection_map(puzzle)
    assert check(puzzle) == []


def test_grid_places_mixed_length_answers_without_fixed_layout():
    source = ArticleModel(title="Test", url="https://example.com/test",
                         published_date="2027-01-01", topic="current_affairs")
    answers = ["INDIA", "RBI", "BANK", "SINDHU",
               "CHINA", "JERSEY", "WON", "ASKED"]
    words = [
        WordModel(answer=answer, clue=f"Clue {index}",
                  topic="current_affairs", source=source)
        for index, answer in enumerate(answers)
    ]

    puzzle = build_crossword_grid(words)

    assert len(puzzle["grid"]) == 9
    assert all(len(row) == 9 for row in puzzle["grid"])
    assert {word["answer"] for word in puzzle["words"]} == set(answers)
