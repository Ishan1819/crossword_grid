from creator.creator_tools import classify_news


TOPIC_MAP = {
    "sports": "sports",
    "entertainment": "entertainment",
    "politics": "current_affairs",
    "business": "current_affairs",
    "technology": "current_affairs",
    "current_affairs": "current_affairs",
}


def analyze_news(news: dict) -> dict:
    articles = []
    for article in news.get("articles", []):
        copy = dict(article)
        copy["text"] = article.get("text") or article.get("summary", "")
        category = str(article.get("topic") or article.get("category") or "").lower()
        copy["topic"] = TOPIC_MAP.get(category)
        if copy["topic"] is None:
            text = f"{article.get('title', '')} {copy['text']}"
            copy["topic"] = classify_news.invoke({"article_text": text})
        articles.append(copy)
    return {"news_date": news["news_date"], "articles": articles}
