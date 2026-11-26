import requests

# Maps standard WMO weather codes into plain spoken English
WEATHER_CODES = {
    0: "clear skies",
    1: "mainly clear skies",
    2: "partly cloudy skies",
    3: "overcast skies",
    45: "foggy conditions",
    48: "depositing rime fog",
    51: "light drizzle",
    53: "moderate drizzle",
    55: "dense drizzle",
    61: "slight rain",
    63: "moderate rain",
    65: "heavy rain",
    80: "slight rain showers",
    81: "moderate rain showers",
    82: "violent rain showers",
    95: "thunderstorms",
}


def get_weather(city: str) -> str:
    """Fetches current live weather, temperature, and humidity for any city."""
    try:
        # 1. Convert city name to coordinates
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"
        geo_res = requests.get(geo_url, params={"name": city, "count": 1}, timeout=5).json()

        if not geo_res.get("results"):
            return f"I could not find location coordinates for {city}."

        place = geo_res["results"][0]
        lat, lon = place["latitude"], place["longitude"]
        resolved_name = f"{place['name']}, {place.get('country', '')}".strip(", ")

        # 2. Fetch current weather telemetry
        weather_url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
        }
        w_res = requests.get(weather_url, params=params, timeout=5).json()
        current = w_res["current"]

        condition = WEATHER_CODES.get(current["weather_code"], "mixed weather conditions")
        temp = round(current["temperature_2m"])
        feels_like = round(current["apparent_temperature"])
        humidity = current["relative_humidity_2m"]

        return (
            f"In {resolved_name}, it is currently {temp} degrees Celsius "
            f"(feels like {feels_like}) with {condition} and {humidity} percent humidity."
        )
    except Exception as e:
        return f"Weather lookup failed: {e}"


if __name__ == "__main__":
    print(get_weather("Kochi"))