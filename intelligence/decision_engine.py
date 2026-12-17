from datetime import datetime

WEATHER_CODES = {0: "Clear", 1: "Mostly clear", 2: "Partly cloudy", 3: "Overcast", 45: "Fog", 48: "Rime fog",
                 51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle", 56: "Freezing drizzle", 57: "Heavy freezing drizzle",
                 61: "Light rain", 63: "Rain", 65: "Heavy rain", 66: "Freezing rain", 67: "Heavy freezing rain",
                 71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains", 80: "Rain showers",
                 81: "Rain showers", 82: "Heavy rain showers", 85: "Snow showers", 86: "Heavy snow showers",
                 95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Severe thunderstorm"}


def _hours(weather: dict, start: int, end: int) -> list[int]:
    times = weather["hourly"]["time"]
    date = weather["daily"]["time"][0]
    return [i for i, value in enumerate(times) if value[:10] == date and start <= int(value[11:13]) <= end]


def analyse_weather(weather: dict) -> dict:
    current, daily = weather["current"], weather["daily"]
    evening = _hours(weather, 17, 21)
    hourly = weather["hourly"]
    rain_probs = [hourly["precipitation_probability"][i] for i in evening
                  if hourly.get("precipitation_probability") and hourly["precipitation_probability"][i] is not None]
    rain_mm = [hourly["precipitation"][i] for i in evening
               if hourly.get("precipitation") and hourly["precipitation"][i] is not None]
    today_probs = [v for v in (daily.get("precipitation_probability_max") or []) if v is not None]
    current_code = int(current["weather_code"])
    rainy_code = current_code in {51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99}
    umbrella = rainy_code or current.get("precipitation", 0) > 0 or (today_probs and max(today_probs) >= 40)
    evening_rain = (max(rain_probs) >= 40 if rain_probs else (max(rain_mm) > 0 if rain_mm else None))
    bottle = current.get("apparent_temperature", current["temperature_2m"]) >= 30 or current["temperature_2m"] >= 32
    return {
        "condition": WEATHER_CODES.get(current_code, "Unknown conditions"),
        "umbrella": {"yes": bool(umbrella), "reason": (f"Rain probability reaches {max(today_probs):g}% today." if today_probs and max(today_probs) >= 40 else
            "Current conditions show rain." if rainy_code or current.get("precipitation", 0) > 0 else "No rain signal meets the configured threshold.")},
        "evening_rain": {"yes": evening_rain, "reason": (f"Evening rain probability reaches {max(rain_probs):g}%." if rain_probs else
            "Evening precipitation is forecast." if evening_rain else "No rain is forecast in the available evening hours." if evening_rain is False else
            "Evening forecast hours are unavailable; decision cannot be made.")},
        "water_bottle": {"yes": bool(bottle), "reason": f"Current temperature is {current['temperature_2m']}°C and feels like {current.get('apparent_temperature', current['temperature_2m'])}°C."},
        "evening_hours_available": bool(evening),
    }
