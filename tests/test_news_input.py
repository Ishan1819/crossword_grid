from creator.news_analyzer import analyze_news


def test_existing_training_news_fields_are_normalized():
    news = {
        "news_date": "2026-12-27",
        "articles": [{
            "title": "India wins a cricket match",
            "summary": "India defeated Sri Lanka.",
            "category": "sports",
            "url": "https://example.com/news",
            "published_date": "2026-12-27",
        }],
    }
    article = analyze_news(news)["articles"][0]
    assert article["topic"] == "sports"
    assert article["text"] == "India defeated Sri Lanka."
