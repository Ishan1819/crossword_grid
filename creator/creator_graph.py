from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy

from creator.creator_tools import classify_news
from creator.prompts import CREATOR_SYSTEM_PROMPT
from creator.news_analyzer import analyze_news
from creator.models import CreatorSelection
from creator.word_selector import select_words
from creator.clue_generator import generate_clues
from creator.grid_builder import build_crossword_grid
from creator.grid_validator import assert_valid
from creator.intersection_mapper import generate_intersection_map


def create_creator_agent(creator_llm):
    return create_agent(
        model=creator_llm,
        tools=[classify_news],
        system_prompt=CREATOR_SYSTEM_PROMPT,
        response_format=ToolStrategy(CreatorSelection),
    )


def generate_puzzle(news: dict, state: dict, creator_llm,
                    learning_history: list[dict] | None = None) -> dict:
    creator_agent = create_creator_agent(creator_llm)
    analyzed = analyze_news(news)
    articles_for_selection = [
        {
            "article_index": index,
            "title": article["title"],
            "topic": article["topic"],
            "summary": article.get("text", ""),
        }
        for index, article in enumerate(analyzed["articles"])
    ]
    base_message = (
        f"News date: {analyzed['news_date']}\n"
        f"Creator learning settings: {state}\n"
        f"Recent learning history: {(learning_history or [])[-3:]}\n"
        f"Articles (JSON): {articles_for_selection}"
    )
    rejected_selections = []
    last_error = None
    for attempt in range(5):
        words = []
        message = base_message
        if rejected_selections:
            message += (
                f"\nRejected selections and reasons: {rejected_selections}. "
                "Do not repeat a rejected set. Keep using the supplied news and "
                "learning settings. Select shorter words with more matching "
                "letters so all eight can cross in one connected 9x9 grid. "
                "Prefer answers of 3 to 7 letters; every answer must be no more "
                "than 9 letters and appear in the supplied articles. Ensure no "
                "normalized answer appears anywhere in its clue."
            )
        agent_result = creator_agent.invoke({
            "messages": [{"role": "user", "content": message}]
        })
        selection = agent_result.get("structured_response")
        if not isinstance(selection, CreatorSelection):
            raise RuntimeError("Creator Agent did not return valid structured word selections")
        try:
            words = select_words(analyzed, selection)
            words = generate_clues(analyzed, words)
            puzzle = build_crossword_grid(words)
            break
        except ValueError as exc:
            last_error = exc
            rejected_selections.append({
                "answers": [word.answer for word in selection.words],
                "reason": str(exc),
            })
    else:
        raise RuntimeError(
            "Creator could not produce a valid crossword after 5 attempts: "
            f"{last_error}; rejected selections: {rejected_selections}"
        )
    puzzle["puzzle_id"] = ""
    puzzle["news_date"] = news["news_date"]
    puzzle["plays"] = []
    assert_valid(puzzle)
    puzzle["intersection_map"] = generate_intersection_map(puzzle)
    puzzle.pop("intersection_map")
    return puzzle
