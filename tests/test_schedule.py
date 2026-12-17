import json
from pathlib import Path
import pytest
from utils.schedule_config import github_cron, load_schedule


def test_default_schedule_converts_to_utc_cron():
    assert github_cron() == "28 10 * * *"


def test_invalid_schedule_is_rejected(monkeypatch):
    monkeypatch.setattr(Path, "read_text", lambda self, encoding=None: json.dumps(
        {"hour": 24, "minute": 0, "timezone": "Asia/Kolkata"}))
    with pytest.raises(ValueError, match="hour must"):
        load_schedule(Path("virtual-schedule.json"))
