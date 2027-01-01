import re

from langchain.agents import create_agent

from player.persona_prompts import PERSONA_PROMPTS
from player.player_state import PlayerState
from player.news_access import permitted_news
from player.clue_selector import select_clue_order
from evaluation.answer_validator import evaluate_attempt


def create_player_agent(player_llm, persona_name: str, system_prompt: str, tools: list):
    return create_agent(model=player_llm, tools=tools, system_prompt=system_prompt)


def _fallback_guess(word: dict, visible_news: list[dict]) -> str:
    clue = word["clue"].lower()
    for article in visible_news:
        haystack = f"{article['title']} {article.get('text', '')}".lower()
        if not any(token in haystack for token in re.findall(r"[a-z]{4,}", clue)):
            continue
        source_title = word["clue"].lower()
        title_words = [re.sub(r"[^A-Za-z]", "", value).upper()
                       for value in source_title.split()]
        for candidate in title_words:
            if len(candidate) >= 3:
                return candidate
    return ""


def run_persona(persona: str, puzzle_public: dict, private_answer_key: dict,
                news: dict, player_llm, intersection_map: dict | None = None) -> dict:
    state = PlayerState(persona)
    visible_news = permitted_news(news, persona)
    agent = create_player_agent(player_llm, persona, PERSONA_PROMPTS[persona], [])
    clue_order = select_clue_order(puzzle_public["words"], persona, intersection_map or {})

    evaluation_records = []
    conversation = []
    for word in clue_order:
        if state.gave_up:
            break
        guess = ""
        user_message = {
            "role": "user",
            "content": (
                f"Clue {word['id']}: {word['clue']}. "
                f"Direction: {word['direction']}. Permitted news: {visible_news}. "
                "Return exactly one uppercase guess or leave it empty."
            ),
        }
        answer = agent.invoke({"messages": conversation + [user_message]})
        messages = answer.get("messages", [])
        if messages:
            assistant_message = messages[-1]
            conversation.extend([user_message, assistant_message])
            content = getattr(assistant_message, "content", "")
            if isinstance(content, list):
                content = " ".join(str(part) for part in content)
            match = re.search(r"\b[A-Z]{3,9}\b", str(content))
            guess = match.group(0) if match else ""
        if not guess:
            guess = _fallback_guess(word, visible_news)

        correct_answer = private_answer_key[word["id"]]["answer"]
        result = evaluate_attempt(persona, word["id"], guess, correct_answer)
        evaluation_records.append(result)
        state.attempts.append({"word": word["id"], "guess": guess})
        state.processed_clues.append(word["id"])
        if result["correct"]:
            state.solved_clues.append(word["id"])
            state.consecutive_misses = 0
        else:
            state.consecutive_misses += 1
            if state.consecutive_misses >= result["miss_limit"]:
                state.gave_up = True

    result = {
        "persona": persona,
        "attempts": state.attempts,
        "gave_up": state.gave_up,
        "words_solved": len(state.solved_clues),
    }
    result["_evaluation_records"] = evaluation_records
    return result
