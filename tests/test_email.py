from email.message import EmailMessage
from services.email_service import build_email
from utils.config_loader import Settings


def test_email_includes_clear_unavailable_weather_and_news():
    settings = Settings(11.0, 76.0, "Coimbatore", "from@example.com", "password",
                       "to@example.com", "", "model", "https://example.com/world", "https://example.com/india")
    message = build_email(settings, None, None, [], "Unavailable", [], "Unavailable")
    assert isinstance(message, EmailMessage)
    assert "Weather unavailable" in message.get_body(preferencelist=("plain",)).get_content()
    assert "Daily Weather & News Intelligence Report" in message["Subject"]
