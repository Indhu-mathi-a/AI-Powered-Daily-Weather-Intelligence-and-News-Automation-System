from __future__ import annotations

import logging
import smtplib
import ssl
from datetime import datetime
from email.message import EmailMessage
from html import escape
from urllib.parse import urlparse

from utils.config_loader import Settings

LOGGER = logging.getLogger(__name__)


def _short_summary(text: str, limit: int = 180) -> str:
    """Keep each news summary to one short sentence in the email."""
    text = " ".join((text or "No summary available.").split())
    sentence_end = next((i for i, char in enumerate(text) if char in ".!?"), None)
    if sentence_end is not None:
        text = text[:sentence_end + 1]
    if len(text) > limit:
        text = text[:limit - 1].rsplit(" ", 1)[0].rstrip(".,;:") + "…"
    return text


def build_email(settings: Settings, weather: dict | None, advice: dict | None,
                international: list[dict], international_note: str | None,
                india: list[dict], india_note: str | None) -> EmailMessage:
    now = datetime.now().astimezone()
    message = EmailMessage()
    message["Subject"] = f"Daily Weather & News Intelligence Report | {now:%Y-%m-%d}"
    message["From"] = settings.gmail_address
    message["To"] = settings.recipient_email

    def news_plain(title: str, stories: list[dict], note: str | None) -> str:
        rows = [title]
        if note:
            rows.append(note)
        if not stories:
            rows.append("No stories available.")
        for index, item in enumerate(stories, 1):
            rows.extend([f"{index}. {item['title']}", _short_summary(item.get("summary", "")),
                         f"{item['source']} | {item['published']}", item['url'], ""])
        return "\n".join(rows)

    if weather and advice:
        current, daily = weather["current"], weather["daily"]
        weather_rows = [
            ("Condition", advice["condition"]),
            ("Temperature", f"{current['temperature_2m']}°C"),
            ("Feels like", f"{current.get('apparent_temperature', 'N/A')}°C"),
            ("Humidity", f"{current.get('relative_humidity_2m', 'N/A')}%"),
            ("Today low / high", f"{daily['temperature_2m_min'][0]}°C / {daily['temperature_2m_max'][0]}°C"),
        ]
        recommendation_rows = [
            ("Carry umbrella", advice["umbrella"]),
            ("Evening rain", advice["evening_rain"]),
            ("Carry water bottle", advice["water_bottle"]),
        ]
    else:
        weather_rows = [("Weather", "Unavailable")]
        recommendation_rows = [("Recommendations", {"yes": None, "reason": "Forecast unavailable."})]

    def verdict(result: dict) -> str:
        return "YES" if result["yes"] is True else "NO" if result["yes"] is False else "N/A"

    overview = f"{settings.location_name} | {now:%d %b %Y, %H:%M %Z}"
    plain_rows = ["DAILY WEATHER & NEWS BRIEFING", overview, "", "WEATHER SUMMARY"]
    plain_rows.extend(f"{label:<20} {value}" for label, value in weather_rows)
    plain_rows.extend(["", "RECOMMENDATIONS"])
    plain_rows.extend(f"{label:<20} {verdict(result):<5} {result['reason']}" for label, result in recommendation_rows)
    plain_rows.extend(["", news_plain("INTERNATIONAL NEWS", international, international_note),
                       "", news_plain("INDIAN NEWS", india, india_note),
                       "", "Weather: Open-Meteo | News: linked publishers"])
    message.set_content("\n".join(plain_rows))

    def grid_table(headers: tuple[str, ...], rows: list[tuple[str, ...]], widths: tuple[str, ...]) -> str:
        head = "".join(f'<th style="padding:9px 10px;text-align:left;background:#e8eef6;border:1px solid #d7e0eb">{escape(value)}</th>' for value in headers)
        body = "".join("<tr>" + "".join(
            f'<td style="padding:9px 10px;vertical-align:top;border:1px solid #d7e0eb">{value}</td>'
            for value in row) + "</tr>" for row in rows)
        columns = "".join(f'<col style="width:{width}">' for width in widths)
        return ('<table role="presentation" style="width:100%;border-collapse:collapse;table-layout:fixed">'
                f"<colgroup>{columns}</colgroup><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")

    def news_grid(title: str, stories: list[dict], note: str | None) -> str:
        rows = []
        for index, item in enumerate(stories, 1):
            parsed = urlparse(item.get("url", ""))
            safe_url = item["url"] if parsed.scheme == "https" and parsed.netloc else "#"
            headline = f'<a style="color:#174a7e;text-decoration:none;font-weight:bold" href="{escape(safe_url, quote=True)}">{escape(item["title"])}</a>'
            summary = escape(_short_summary(item.get("summary", "")))
            source = f"{escape(item.get('source', ''))}<br><span style=\"color:#64748b;font-size:12px\">{escape(item.get('published', ''))}</span>"
            rows.append((str(index), headline, summary, source))
        if not rows:
            rows.append(("—", escape(note or "No stories available."), "", ""))
        elif note:
            rows.append(("", f'<span style="color:#64748b">{escape(note)}</span>', "", ""))
        return (f'<h2 style="font-size:17px;margin:22px 0 8px">{escape(title)}</h2>'
                + grid_table(("#", "Headline", "Summary", "Source / Date"), rows,
                             ("6%", "30%", "40%", "24%")))

    weather_grid = grid_table(("Weather detail", "Value"), [(escape(k), escape(str(v))) for k, v in weather_rows], ("42%", "58%"))
    rec_grid = grid_table(("Recommendation", "Decision", "Reason"), [
        (escape(label), verdict(result), escape(result["reason"])) for label, result in recommendation_rows
    ], ("31%", "15%", "54%"))
    html = "".join([
        '<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"></head>'
        '<body style="margin:0;background:#f3f6fa;font-family:Arial,sans-serif;color:#1f2937">'
        '<main style="max-width:760px;margin:auto;padding:18px">'
        '<header style="background:#153e75;color:#fff;padding:18px;border-radius:10px">'
        '<h1 style="font-size:20px;margin:0">Daily Weather &amp; News Briefing</h1>'
        f'<p style="margin:7px 0 0">{escape(overview)}</p></header>',
        '<h2 style="font-size:17px;margin:22px 0 8px">Weather Summary</h2>', weather_grid,
        '<h2 style="font-size:17px;margin:22px 0 8px">Recommendations</h2>', rec_grid,
        news_grid("International News", international, international_note),
        news_grid("Indian News", india, india_note),
        '<p style="font-size:11px;color:#64748b;margin-top:18px">Weather: Open-Meteo · News: linked publishers</p>'
        '</main></body></html>',
    ])
    message.add_alternative(html, subtype="html")
    return message


def send_email(settings: Settings, message: EmailMessage) -> None:
    settings.validate_email()
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30, context=ssl.create_default_context()) as smtp:
            smtp.login(settings.gmail_address, settings.gmail_app_password.replace(" ", ""))
            smtp.send_message(message)
    except smtplib.SMTPAuthenticationError as exc:
        raise RuntimeError("Gmail authentication failed. Check GMAIL_ADDRESS and its 16-character app password.") from exc
    except smtplib.SMTPRecipientsRefused as exc:
        raise RuntimeError(f"Gmail refused recipient {settings.recipient_email}.") from exc
    except (smtplib.SMTPException, OSError) as exc:
        raise RuntimeError(f"Email delivery failed: {exc}") from exc
