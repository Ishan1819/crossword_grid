import re

from creator.models import ArticleModel, CreatorSelection, WordModel


def select_words(news: dict, selection: CreatorSelection) -> list[WordModel]:
    articles = news.get("articles", [])
    words = []
    seen = set()
    for selected in selection.words:
        if selected.article_index >= len(articles):
            raise ValueError(f"Selected article index is out of range: {selected.article_index}")
        article = articles[selected.article_index]
        answer = selected.answer.upper()
        if answer in seen:
            raise ValueError(f"Creator selected duplicate answer: {answer}")
        evidence = re.sub(
            r"[^A-Z]",
            "",
            f"{article['title']} {article.get('text', '')}".upper(),
        )
        if answer not in evidence:
            raise ValueError(f"Answer {answer} is not present in its source article")
        clue = selected.clue.strip()
        if answer.lower() in re.sub(r"[^a-z]", "", clue.lower()):
            raise ValueError(f"Clue reveals its answer: {answer}")
        seen.add(answer)
        source = ArticleModel(
            title=article["title"],
            url=article["url"],
            published_date=article["published_date"],
            topic=article["topic"],
            text=article.get("text", ""),
        )
        words.append(WordModel(
            answer=answer,
            clue=clue,
            topic=article["topic"],
            source=source,
        ))
    return words
