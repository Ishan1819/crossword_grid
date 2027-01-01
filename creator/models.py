from pydantic import BaseModel, Field


class ArticleModel(BaseModel):
    title: str
    url: str
    published_date: str
    topic: str = "other"
    text: str = ""


class WordModel(BaseModel):
    answer: str = Field(min_length=3, pattern=r"^[A-Z]+$")
    clue: str
    topic: str
    source: ArticleModel


class SelectedWord(BaseModel):
    article_index: int = Field(ge=0)
    answer: str = Field(min_length=3, max_length=9, pattern=r"^[A-Z]+$")
    clue: str = Field(min_length=8)


class CreatorSelection(BaseModel):
    words: list[SelectedWord] = Field(min_length=8, max_length=8)
