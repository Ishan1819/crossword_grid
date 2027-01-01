FULL_TOPICS = {
    "sports_fan": {"sports"},
    "entertainment_fan": {"entertainment"},
    "current_affairs_fan": {"current_affairs"},
}


def permitted_news(news: dict, persona: str) -> list[dict]:
    allowed = FULL_TOPICS[persona]
    visible = []
    for article in news.get("articles", []):
        copy = {"title": article["title"], "url": article["url"], "published_date": article["published_date"]}
        if article.get("topic") in allowed:
            copy["text"] = article.get("text", "")
            copy["topic"] = article["topic"]
        else:
            copy["topic"] = "headline_only"
        visible.append(copy)
    return visible
