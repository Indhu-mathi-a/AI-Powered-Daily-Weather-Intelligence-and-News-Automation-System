from __future__ import annotations

import argparse
import logging

from intelligence.decision_engine import analyse_weather
from intelligence.ai_processor import summarize_stories
from services.email_service import build_email, send_email
from services.news_service import fetch_top_stories
from services.weather_service import fetch_weather
from utils.config_loader import Settings
from utils.logger import configure_logging

LOGGER = logging.getLogger(__name__)


def generate_report(settings: Settings, *, send: bool = True) -> None:
    try:
        weather_bundle = fetch_weather(settings.latitude, settings.longitude)
        advice = analyse_weather(weather_bundle)
        weather, weather_error = weather_bundle, None
    except RuntimeError as exc:
        LOGGER.error("Weather service: %s", exc)
        weather, advice, weather_error = None, None, "Weather unavailable: " + str(exc)

    international, international_note = fetch_top_stories(settings.international_feed)
    india, india_note = fetch_top_stories(settings.india_feed)
    if settings.groq_api_key:
        international = summarize_stories(international, settings.groq_api_key, settings.groq_model)
        india = summarize_stories(india, settings.groq_api_key, settings.groq_model)
    if weather_error:
        LOGGER.warning(weather_error)
    report = build_email(settings, weather, advice, international, international_note, india, india_note)
    if send:
        send_email(settings, report)
        LOGGER.info("Report accepted by Gmail for %s", settings.recipient_email)
    else:
        print(report.get_body(preferencelist=("plain",)).get_content())
        LOGGER.info("Preview generated; no email sent")


def main() -> int:
    parser = argparse.ArgumentParser(description="Daily weather and news briefing")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview", action="store_true", help="collect data and print report without sending")
    mode.add_argument("--now", action="store_true", help="send one report immediately")
    args = parser.parse_args()
    configure_logging()
    try:
        settings = Settings.from_env()
        if args.preview:
            generate_report(settings, send=False)
        else:
            settings.validate_email()
            generate_report(settings, send=True)
        return 0
    except (ValueError, RuntimeError) as exc:
        LOGGER.error("Report failed: %s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
