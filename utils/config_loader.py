from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
except ImportError:
    pass


@dataclass(frozen=True)
class Settings:
    latitude: float
    longitude: float
    location_name: str
    gmail_address: str
    gmail_app_password: str
    recipient_email: str
    groq_api_key: str
    groq_model: str
    international_feed: str
    india_feed: str

    @classmethod
    def from_env(cls) -> "Settings":
        try:
            latitude = float(os.getenv("LATITUDE", "11.0168"))
            longitude = float(os.getenv("LONGITUDE", "76.9558"))
        except ValueError as exc:
            raise ValueError("LATITUDE and LONGITUDE must be numeric.") from exc
        if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
            raise ValueError("Latitude or longitude is outside its valid range.")
        return cls(
            latitude, longitude,
            os.getenv("LOCATION_NAME", "Coimbatore, Tamil Nadu, India"),
            os.getenv("GMAIL_ADDRESS", "").strip(),
            os.getenv("GMAIL_APP_PASSWORD", "").strip(),
            os.getenv("RECIPIENT_EMAIL", "").strip(),
            os.getenv("GROQ_API_KEY", "").strip(),
            os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip(),
            os.getenv("NEWS_FEED_INTERNATIONAL", "https://feeds.bbci.co.uk/news/world/rss.xml").strip(),
            os.getenv("NEWS_FEED_INDIA", "https://feeds.bbci.co.uk/news/world/asia/india/rss.xml").strip(),
        )

    def validate_email(self) -> None:
        missing = [name for name, value in (
            ("GMAIL_ADDRESS", self.gmail_address),
            ("GMAIL_APP_PASSWORD", self.gmail_app_password),
            ("RECIPIENT_EMAIL", self.recipient_email),
        ) if not value]
        if missing:
            raise ValueError("Required email settings are missing: " + ", ".join(missing))
