import re

from player.persona_prompts import PERSONA_LIMITS


def normalize_guess(value: str) -> str:
    if not isinstance(value, str):
        return ""
    return re.sub(r"[^A-Z]", "", value.upper().strip())


def evaluate_attempt(persona: str, clue_id: str, guess: str, correct_answer: str) -> dict:
    normalized_guess = normalize_guess(guess)
    normalized_answer = normalize_guess(correct_answer)
    correct = bool(normalized_guess) and normalized_guess == normalized_answer
    return {
        "persona": persona,
        "clue_id": clue_id,
        "guess": normalized_guess,
        "correct": correct,
        "miss_limit": PERSONA_LIMITS[persona],
    }
