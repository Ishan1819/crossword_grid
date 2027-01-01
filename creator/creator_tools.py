from langchain_core.tools import tool


@tool
def classify_news(article_text: str) -> str:
    """Classify one news article as sports, entertainment, current_affairs, or other."""
    text = article_text.lower()
    if any(word in text for word in ("cricket", "football", "sport", "match", "player")):
        return "sports"
    if any(word in text for word in ("film", "music", "actor", "album", "singer", "movie")):
        return "entertainment"
    if any(word in text for word in ("politics", "government", "business", "technology", "budget", "policy")):
        return "current_affairs"
    return "other"
