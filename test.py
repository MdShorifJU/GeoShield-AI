
import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")

COORDS = {
    "Sunamganj": (25.065, 91.395),
    "Sylhet": (24.894, 91.868),
    "Kurigram": (25.807, 89.650),
    "Gaibandha": (25.328, 89.543),
    "Jamalpur": (24.937, 89.937),
}

# ==========================================
# Open-Meteo API
# ==========================================

def get_weather_features(district):

    if district not in COORDS:
        raise ValueError("District not found!")

    lat, lon = COORDS[district]

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "rain,temperature_2m,relative_humidity_2m",
        "past_days": 7,
        "forecast_days": 0,
        "timezone": "Asia/Dhaka"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()
    hourly = data["hourly"]

    rain = pd.Series(hourly["rain"])
    temperature = pd.Series(hourly["temperature_2m"])
    humidity = pd.Series(hourly["relative_humidity_2m"])

    rainfall_1d = float(rain.tail(24).sum())
    rainfall_3d = float(rain.tail(72).sum())
    rainfall_7d = float(rain.tail(168).sum())

    avg_temperature = float(temperature.tail(24).mean())
    avg_humidity = float(humidity.tail(24).mean())

    return {
        "district": district,
        "rainfall_1d": rainfall_1d,
        "rainfall_3d": rainfall_3d,
        "rainfall_7d": rainfall_7d,
        "temperature": avg_temperature,
        "humidity": avg_humidity
    }


# ==========================================
# OpenWeather API
# ==========================================

def get_weather(city="Dhaka"):

    if not API_KEY:
        return {
            "success": False,
            "error": "OpenWeather API key not found!"
        }

    BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": f"{city},BD",
        "appid": API_KEY,
        "units": "metric"
    }

    try:

        response = requests.get(
            BASE_URL,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        return {
            "success": True,
            "city": data["name"],
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "rainfall": data.get("rain", {}).get("1h", 0),
            "wind_speed": data["wind"]["speed"],
            "weather": data["weather"][0]["description"]
        }

    except requests.exceptions.RequestException as e:

        return {
            "success": False,
            "error": str(e)
        }


# ==========================================
# Main Testing
# ==========================================

if __name__ == "__main__":

    print("\nFloodGuard AI - API Testing")

    # Test Open-Meteo
    print("\n========== Open-Meteo API ==========")

    try:

        result = get_weather_features("Sunamganj")

        for key, value in result.items():
            print(f"{key}: {value}")

    except Exception as e:

        print("Open-Meteo API Error:", e)


    # Test OpenWeather
    print("\n========== OpenWeather API ==========")

    result = get_weather("Dhaka")

    for key, value in result.items():
        print(f"{key}: {value}")


    print("\nAPI Testing Completed!")
