from datetime import datetime, timedelta
from intelligence.decision_engine import analyse_weather


def sample_weather(rain_probability=10, evening_probability=10, temperature=25):
    day = datetime.now().astimezone().date().isoformat()
    hours = [f"{day}T{hour:02}:00" for hour in range(24)]
    return {
        "current": {"time": f"{day}T12:00", "temperature_2m": temperature,
                    "apparent_temperature": temperature, "relative_humidity_2m": 50,
                    "precipitation": 0, "weather_code": 0},
        "daily": {"time": [day], "temperature_2m_max": [30], "temperature_2m_min": [20],
                  "precipitation_probability_max": [rain_probability]},
        "hourly": {"time": hours, "precipitation_probability": [evening_probability] * 24,
                   "precipitation": [0] * 24},
    }


def test_rain_recommendations_follow_forecast_thresholds():
    advice = analyse_weather(sample_weather(rain_probability=60, evening_probability=70))
    assert advice["umbrella"]["yes"] is True
    assert advice["evening_rain"]["yes"] is True


def test_water_bottle_recommended_for_hot_weather():
    advice = analyse_weather(sample_weather(temperature=34))
    assert advice["water_bottle"]["yes"] is True


def test_evening_unavailable_is_not_reported_as_no():
    weather = sample_weather()
    weather["hourly"]["time"] = [f"{datetime.now().astimezone().date().isoformat()}T12:00"]
    weather["hourly"]["precipitation_probability"] = [0]
    weather["hourly"]["precipitation"] = [0]
    advice = analyse_weather(weather)
    assert advice["evening_rain"]["yes"] is None
