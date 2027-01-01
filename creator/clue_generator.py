import re

from creator.models import WordModel


def normalize_answer(text: str) -> str:
    answer = re.sub(r"[^A-Za-z]", "", text).upper()
    if len(answer) < 3:
        raise ValueError("Answer must contain at least three letters")
    return answer


def generate_clues(news: dict, words: list[WordModel]) -> list[WordModel]:
    for word in words:
        clue = word.clue.strip()
        if word.answer.upper() in clue.upper():
            title = word.source.title
            clue = title
        if word.answer.lower() in re.sub(r"[^a-z]", "", clue.lower()):
            raise ValueError(f"Clue reveals answer: {word.answer}")
        word.clue = clue
    return words
