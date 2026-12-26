
import requests
import pandas as pd
import streamlit as st


COORDS = {
    "Sunamganj": (25.065, 91.395),
    "Sylhet": (24.894, 91.868),
    "Kurigram": (25.807, 89.650),
    "Gaibandha": (25.328, 89.543),
    "Jamalpur": (24.937, 89.937),
    "Feni": (23.015, 91.397),
    "Netrokona": (24.883, 90.728),
    "Habiganj": (24.374, 91.416),
}


@st.cache_data(ttl=1800)
def get_weather_features(district):

    if district not in COORDS:
        raise ValueError(f"District not found: {district}")

    lat, lon = COORDS[district]

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": (
            "rain,"
            "precipitation_probability,"
            "temperature_2m,"
            "relative_humidity_2m"
        ),
        "past_days": 7,
        "forecast_days": 7,
        "timezone": "Asia/Dhaka"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    hourly = response.json()["hourly"]

    df = pd.DataFrame({
        "time": pd.to_datetime(hourly["time"]),
        "rain": pd.to_numeric(hourly["rain"], errors="coerce"),
        "rain_probability": pd.to_numeric(
            hourly["precipitation_probability"],
            errors="coerce"
        ),
        "temperature": pd.to_numeric(
            hourly["temperature_2m"],
            errors="coerce"
        ),
        "humidity": pd.to_numeric(
            hourly["relative_humidity_2m"],
            errors="coerce"
        )
    })

    now = pd.Timestamp.now(
        tz="Asia/Dhaka"
    ).tz_localize(None).floor("h")

    # Historical weather
    past = df[df["time"] < now]

    # Future weather
    future = df[df["time"] >= now]

    if len(past) < 168:
        raise ValueError("Insufficient historical weather data.")

    if len(future) < 24:
        raise ValueError("Insufficient forecast data.")

    # Historical rainfall
    rainfall_1d = past["rain"].tail(24).sum()
    rainfall_3d = past["rain"].tail(72).sum()
    rainfall_7d = past["rain"].tail(168).sum()

    # Historical temperature and humidity
    temperature = past["temperature"].tail(24).mean()
    humidity = past["humidity"].tail(24).mean()

    # Next 24 hours forecast
    next_24h = future.head(24)

    # Next 3 days forecast
    next_3d = future.head(72)

    rain_probability_24h = next_24h[
        "rain_probability"
    ].max()

    rain_probability_3d = next_3d[
        "rain_probability"
    ].max()

    rainfall_forecast_24h = next_24h["rain"].sum()

    rainfall_forecast_3d = next_3d["rain"].sum()

    forecast_24h = next_24h[
        ["time", "rain_probability", "rain"]
    ].copy()

    forecast_24h["time"] = (
        forecast_24h["time"].dt.strftime("%H:%M")
    )

    forecast_24h = forecast_24h.rename(
        columns={
            "time": "Time",
            "rain_probability": "Rain Probability (%)",
            "rain": "Expected Rain (mm)"
        }
    )

    return {

        # Historical weather
        "rainfall_1d": float(rainfall_1d),
        "rainfall_3d": float(rainfall_3d),
        "rainfall_7d": float(rainfall_7d),

        "temperature": float(temperature),
        "humidity": float(humidity),

        # Rain forecast
        "rain_probability_24h": float(
            rain_probability_24h
        ),

        "rain_probability_3d": float(
            rain_probability_3d
        ),

        "rainfall_forecast_24h": float(
            rainfall_forecast_24h
        ),

        "rainfall_forecast_3d": float(
            rainfall_forecast_3d
        ),

        "forecast_24h": forecast_24h.to_dict(
            orient="records"
        )
    }
