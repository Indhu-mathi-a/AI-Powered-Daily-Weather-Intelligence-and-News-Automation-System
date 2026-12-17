from __future__ import annotations

from datetime import date, datetime, time
from zoneinfo import ZoneInfo
import json
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "schedule.json"


def load_schedule(path: Path = CONFIG_PATH) -> tuple[int, int, str]:
    try:
        config = json.loads(path.read_text(encoding="utf-8-sig"))
        hour, minute, tz = config["hour"], config["minute"], config["timezone"]
        if not isinstance(hour, int) or not 0 <= hour <= 23:
            raise ValueError("hour must be an integer from zero to twenty-three")
        if not isinstance(minute, int) or not 0 <= minute <= 59:
            raise ValueError("minute must be an integer from zero to fifty-nine")
        ZoneInfo(tz)
        return hour, minute, tz
    except (OSError, KeyError, TypeError, json.JSONDecodeError, ZoneInfoNotFoundError) as exc:
        raise ValueError(f"Invalid schedule config {path}: {exc}") from exc


try:
    from zoneinfo import ZoneInfoNotFoundError
except ImportError:  # pragma: no cover
    ZoneInfoNotFoundError = KeyError


def github_cron(path: Path = CONFIG_PATH) -> str:
    hour, minute, zone_name = load_schedule(path)
    local = datetime.combine(date(2024, 1, 15), time(hour, minute), ZoneInfo(zone_name))
    utc = local.astimezone(ZoneInfo("UTC"))
    return f"{utc.minute} {utc.hour} * * *"
