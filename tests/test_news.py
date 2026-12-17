from services.news_service import _clean
from intelligence.ai_processor import summarize_stories


def test_clean_removes_tags_and_normalizes_whitespace():
    assert _clean("<p>One   story</p>\nmore") == "One story more"


def test_summarizer_without_key_uses_publisher_description():
    story = {"title": "Headline", "summary": "Publisher text", "source": "Publisher",
             "published": "today", "url": "https://example.com/story"}
    assert summarize_stories([story], "", "openai/gpt-oss-120b") == [story]
