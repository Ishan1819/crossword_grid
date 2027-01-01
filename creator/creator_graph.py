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


def generate_puzzle(news: dict, state: dict, creator_llm) -> dict:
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
        f"Articles (JSON): {articles_for_selection}"
    )
    last_error = None
    for attempt in range(3):
        message = base_message
        if last_error is not None:
            message += (
                f"\nThe previous selection was rejected: {last_error}. "
                "Keep using the supplied articles and state. Replace the rejected "
                "answers or rewrite their clues so no normalized answer appears "
                "anywhere in its clue; preserve the required slot lengths and crossings."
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
    else:
        raise RuntimeError(f"Creator could not produce a valid crossword after 3 attempts: {last_error}")
    puzzle["puzzle_id"] = ""
    puzzle["news_date"] = news["news_date"]
    puzzle["plays"] = []
    assert_valid(puzzle)
    puzzle["intersection_map"] = generate_intersection_map(puzzle)
    puzzle.pop("intersection_map")
    return puzzle
