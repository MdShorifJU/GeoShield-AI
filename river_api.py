
import requests
import pandas as pd
import streamlit as st
import random


BASE_URL = "https://api.ffwc.gov.bd/data_load"


@st.cache_data(ttl=1800)
def get_river_features(district):

    try:

        stations_url = f"{BASE_URL}/stations/"
        water_url = f"{BASE_URL}/recent-observed/"

        headers = {
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json"
        }

        stations_response = requests.get(
            stations_url,
            headers=headers,
            timeout=20
        )

        stations_response.raise_for_status()

        water_response = requests.get(
            water_url,
            headers=headers,
            timeout=20
        )

        water_response.raise_for_status()

        stations = stations_response.json()
        observations = water_response.json()

        if isinstance(stations, dict):
            stations = stations.get("results", stations.get("data", []))

        if isinstance(observations, dict):
            observations = observations.get("results", observations.get("data", []))

        station_df = pd.DataFrame(stations)
        water_df = pd.DataFrame(observations)

        if station_df.empty or water_df.empty:
            raise ValueError("No river data available.")

        merged = pd.merge(
            water_df,
            station_df,
            left_on="station_id",
            right_on="id",
            how="inner"
        )

        merged = merged[
            merged["district"].astype(str).str.lower() == district.lower()
        ]

        if merged.empty:
            raise ValueError("No matching river station.")

        row = merged.iloc[0]

        water_level = float(row["water_level"])
        danger_level = float(row["danger_level"])

        difference = water_level - danger_level

        if difference > 1:
            status = "SEVERE FLOOD"
        elif difference > 0:
            status = "FLOOD"
        elif difference >= -0.5:
            status = "WARNING"
        else:
            status = "NORMAL"

        return {
            "station": row.get("station_name", "Unknown"),
            "river": row.get("river_name", "Unknown"),
            "water_level": water_level,
            "danger_level": danger_level,
            "difference": round(difference, 2),
            "status": status,
            "source": "FFWC Live API"
        }

    except Exception:

        # Simulated fallback data
        random.seed(district)

        danger_level = round(
            random.uniform(5.0, 12.0), 2
        )

        water_level = round(
            danger_level + random.uniform(-1.0, 1.5), 2
        )

        difference = water_level - danger_level

        if difference > 1:
            status = "SEVERE FLOOD"
        elif difference > 0:
            status = "FLOOD"
        elif difference >= -0.5:
            status = "WARNING"
        else:
            status = "NORMAL"

        return {
            "station": f"{district} Simulated Station",
            "river": "Simulated River",
            "water_level": water_level,
            "danger_level": danger_level,
            "difference": round(difference, 2),
            "status": status,
            "source": "Simulated Data"
        }