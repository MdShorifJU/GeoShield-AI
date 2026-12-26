
from pathlib import Path
import joblib
import pandas as pd
import streamlit as st
import plotly.express as px
import folium

from streamlit_folium import st_folium
from sklearn.ensemble import RandomForestClassifier

# Project modules
from src.weather_api import get_weather_features
from src.river_api import get_river_features
from src.alert_system import send_flood_alert


# ==============================
# PATH CONFIGURATION
# ==============================

ROOT = Path(__file__).resolve().parent

PROJECT_ROOT = (
    ROOT.parent if ROOT.name == "src" else ROOT
)

DATA_CANDIDATES = [
    ROOT / "data" / "sample_flood_data.csv",
    PROJECT_ROOT / "src" / "data" / "sample_flood_data.csv",
    PROJECT_ROOT / "data" / "sample_flood_data.csv"
]

DATA_PATH = next(
    (path for path in DATA_CANDIDATES if path.exists()),
    DATA_CANDIDATES[0]
)

MODEL_PATH = (
    PROJECT_ROOT / "models" / "flood_model.joblib"
)

FEATURES = [
    "rainfall_1d",
    "rainfall_3d",
    "rainfall_7d",
    "temperature",
    "humidity",
    "river_level",
    "danger_level"
]


# ==============================
# DISTRICT COORDINATES
# ==============================

COORDS = {
    "Sunamganj": (25.065, 91.395),
    "Sylhet": (24.894, 91.868),
    "Kurigram": (25.807, 89.650),
    "Feni": (23.015, 91.397),
    "Gaibandha": (25.328, 89.543),
    "Jamalpur": (24.937, 89.937),
    "Netrokona": (24.883, 90.728),
    "Habiganj": (24.374, 91.416),
}


# ==============================
# DATA LOADING
# ==============================

def load_dataset():

    if not DATA_PATH.exists():

        raise FileNotFoundError(
            f"Flood dataset not found: {DATA_PATH}"
        )

    sample = pd.read_csv(DATA_PATH)

    required_columns = FEATURES + [
        "flood",
        "district"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in sample.columns
    ]

    if missing_columns:

        raise ValueError(
            f"Dataset missing columns: {missing_columns}"
        )

    if sample.empty:

        raise ValueError(
            "Flood dataset is empty."
        )

    return sample


# ==============================
# MODEL LOADING
# ==============================

@st.cache_resource
def load_model():

    sample = load_dataset()

    if MODEL_PATH.exists():

        saved = joblib.load(MODEL_PATH)

        if (
            isinstance(saved, dict)
            and saved.get("features") == FEATURES
        ):

            return saved["model"]

        st.warning(
            "Model feature mismatch. Retraining model..."
        )

    model = RandomForestClassifier(
        n_estimators=250,
        max_depth=8,
        class_weight="balanced",
        random_state=42
    )

    model.fit(
        sample[FEATURES],
        sample["flood"]
    )

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(
        {
            "model": model,
            "features": FEATURES
        },
        MODEL_PATH
    )

    return model


# ==============================
# RISK CLASSIFICATION
# ==============================

def risk_label(prob):

    if prob < 0.25:
        return "LOW"

    if prob < 0.50:
        return "MODERATE"

    if prob < 0.75:
        return "HIGH"

    return "CRITICAL"


def risk_color(level):

    return {
        "LOW": "#2E8B57",
        "MODERATE": "#D6A51D",
        "HIGH": "#E67E22",
        "CRITICAL": "#C0392B"
    }[level]


# ==============================
# RECOMMENDATIONS
# ==============================

def recommendations(level):

    if level == "LOW":

        return [
            "Check weather and official flood updates regularly.",
            "Keep emergency contacts available."
        ]

    if level == "MODERATE":

        return [
            "Prepare drinking water, dry food and essential medicine.",
            "Charge phones and power banks.",
            "Monitor river levels and official alerts."
        ]

    if level == "HIGH":

        return [
            "Follow official forecasts and local authority instructions.",
            "Keep documents, medicines and valuables in waterproof bags.",
            "Prepare to move to higher ground or an official shelter if instructed.",
            "Avoid walking or driving through floodwater."
        ]

    return [
        "Check official warnings immediately.",
        "Follow evacuation instructions from local authorities.",
        "Move to a designated safe shelter if instructed.",
        "Do not cross floodwater."
    ]


# ==============================
# FLOOD PREDICTION
# ==============================

def predict_row(model, row):

    X = pd.DataFrame([row])[FEATURES]

    proba = model.predict_proba(X)[0]

    classes = list(model.classes_)

    if 1 not in classes:
        return 0.0

    flood_index = classes.index(1)

    return float(proba[flood_index])


# ==============================
# LIVE WEATHER
# ==============================

def get_live_weather(district):

    try:

        data = get_weather_features(district)

        if not data:

            raise ValueError(
                "Weather API returned empty data."
            )

        return {
            "success": True,
            "data": data
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# =====================================================
# FLOOD PREDICTION DASHBOARD
# =====================================================

def show_flood_prediction():

    # ==============================
    # DASHBOARD STYLE
    # ==============================

    st.markdown("""
    <style>

    .block-container {
        padding-top: 1.4rem;
    }

    div[data-testid="stMetric"] {
        background: #f3f6fa;
        padding: 14px;
        border-radius: 12px;
        border: 1px solid #e3eaf2;
    }

    </style>
    """, unsafe_allow_html=True)


    # ==============================
    # DASHBOARD HEADER
    # ==============================

    st.title("FloodGuard AI")

    st.caption(
        "Bangladesh Flood Risk Prediction & Response System"
    )


    # ==============================
    # LOAD MODEL AND DATA
    # ==============================

    try:

        sample = load_dataset()

        model = load_model()

    except Exception as e:

        st.error(
            f"Project loading error: {e}"
        )

        st.info(
            "Check your dataset location and CSV columns."
        )

        st.code(str(DATA_PATH))

        return


    # ==============================
    # SAMPLE DATA PREDICTION
    # ==============================

    latest = sample.groupby(
        "district",
        as_index=False
    ).tail(1).copy()

    latest = latest[
        latest["district"].isin(COORDS)
    ].copy()

    if latest.empty:

        st.error(
            "No matching district data found in the dataset."
        )

        return

    latest["latitude"] = latest["district"].map(
        lambda d: COORDS[d][0]
    )

    latest["longitude"] = latest["district"].map(
        lambda d: COORDS[d][1]
    )

    latest["flood_probability"] = latest.apply(
        lambda r: predict_row(model, r.to_dict()),
        axis=1
    )

    latest["risk_level"] = latest[
        "flood_probability"
    ].apply(risk_label)


    # ==============================
    # SIDEBAR
    # ==============================

    st.sidebar.header(
        "Flood Risk Simulator"
    )

    selected_district = st.sidebar.selectbox(
        "Select District",
        list(COORDS.keys()),
        key="flood_prediction_district"
    )


    # ==============================
    # WEATHER API INTEGRATION
    # ==============================

    with st.spinner(
        f"Fetching live weather data for {selected_district}..."
    ):

        weather_result = get_live_weather(
            selected_district
        )

    if not weather_result["success"]:

        st.error(
            f"Unable to fetch weather data: "
            f"{weather_result['error']}"
        )

        return

    weather_data = weather_result["data"]


    # ==============================
    # WEATHER KEY VALIDATION
    # ==============================

    required_keys = [
        "rainfall_1d",
        "rainfall_3d",
        "rainfall_7d",
        "temperature",
        "humidity",
        "rain_probability_24h",
        "rain_probability_3d",
        "rainfall_forecast_24h",
        "rainfall_forecast_3d",
        "forecast_24h"
    ]

    missing_keys = [
        key for key in required_keys
        if key not in weather_data
    ]

    if missing_keys:

        st.error(
            f"Weather API missing keys: {missing_keys}"
        )

        st.write(
            "Available keys:",
            list(weather_data.keys())
        )

        return


    try:

        rain_1d = float(weather_data["rainfall_1d"])
        rain_3d = float(weather_data["rainfall_3d"])
        rain_7d = float(weather_data["rainfall_7d"])

        temp = float(weather_data["temperature"])
        humidity = float(weather_data["humidity"])

    except (TypeError, ValueError) as e:

        st.error(
            f"Invalid weather data: {e}"
        )

        return

    weather_status = "Live Open-Meteo API"

    st.success(
        f"Live weather data loaded for {selected_district}"
    )


    # ==============================
    # RIVER API INTEGRATION
    # ==============================

    try:

        river_data = get_river_features(
            selected_district
        )

    except Exception as e:

        st.error(
            f"River API error: {e}"
        )

        return

    if not river_data:

        st.error(
            f"River data unavailable for {selected_district}."
        )

        return

    try:

        river = float(river_data["water_level"])
        danger = float(river_data["danger_level"])

        river_difference = float(
            river_data.get("difference", river - danger)
        )

    except (KeyError, TypeError, ValueError) as e:

        st.error(
            f"Invalid river data: {e}"
        )

        return

    if river_data.get("source") == "FFWC Live API":

        st.success(
            "Live River Data Retrieved from FFWC"
        )

    st.info(
        f"River Station: {river_data.get('station', 'Unknown')}"
    )

    st.metric(
        "River Water Level",
        f"{river:.2f} m"
    )

    st.metric(
        "Danger Level",
        f"{danger:.2f} m"
    )

    st.metric(
        "Difference from Danger Level",
        f"{river_difference:.2f} m"
    )

    st.write(
        "River Status:",
        river_data.get("status", "Unknown")
    )


    # ==============================
    # INPUT ROW
    # ==============================

    input_row = {

        "rainfall_1d": rain_1d,
        "rainfall_3d": rain_3d,
        "rainfall_7d": rain_7d,
        "temperature": temp,
        "humidity": humidity,
        "river_level": river,
        "danger_level": danger

    }


    # ==============================
    # FLOOD PREDICTION
    # ==============================

    input_probability = predict_row(
        model,
        input_row
    )

    input_level = risk_label(
        input_probability
    )


    # ==============================
    # TOP METRICS
    # ==============================

    high_count = int(
        latest["risk_level"].isin(
            ["HIGH", "CRITICAL"]
        ).sum()
    )

    avg_rain = float(
        latest["rainfall_1d"].mean()
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Locations in Demo",
        len(latest)
    )

    c2.metric(
        "High / Critical Demo Areas",
        high_count
    )

    c3.metric(
        "Selected Rainfall",
        f"{rain_1d:.1f} mm"
    )

    c4.metric(
        "Selected Location Risk",
        input_level,
        f"{input_probability * 100:.1f}%"
    )


    # ==============================
    # WEATHER INFORMATION
    # ==============================

    st.subheader(
        "Weather Information"
    )

    w1, w2, w3, w4 = st.columns(4)

    w1.metric(
        "Rainfall 24h",
        f"{rain_1d:.1f} mm"
    )

    w2.metric(
        "Rainfall 3 Days",
        f"{rain_3d:.1f} mm"
    )

    w3.metric(
        "Temperature",
        f"{temp:.1f} °C"
    )

    w4.metric(
        "Humidity",
        f"{humidity:.1f}%"
    )

    st.caption(
        f"Weather source: {weather_status}"
    )


    # ==============================
    # RIVER INFORMATION
    # ==============================

    st.subheader(
        "River Water Level Monitoring"
    )

    r1, r2, r3 = st.columns(3)

    r1.metric(
        "Water Level",
        f"{river:.2f} m"
    )

    r2.metric(
        "Danger Level",
        f"{danger:.2f} m"
    )

    r3.metric(
        "Difference",
        f"{river - danger:.2f} m"
    )

    st.write(
        f"**River:** {river_data.get('river', 'Unknown')}"
    )

    st.write(
        f"**Station:** {river_data.get('station', 'Unknown')}"
    )


    # ==============================
    # FLOOD RISK MAP
    # ==============================

    st.subheader(
        "Flood Risk Map"
    )

    m = folium.Map(
        location=[24.8, 90.7],
        zoom_start=7,
        tiles="OpenStreetMap"
    )

    for _, r in latest.iterrows():

        level = r["risk_level"]

        pct = r["flood_probability"] * 100

        folium.CircleMarker(

            location=[
                r["latitude"],
                r["longitude"]
            ],

            radius=10,

            color=risk_color(level),

            fill=True,

            fill_color=risk_color(level),

            fill_opacity=0.8,

            popup=(
                f"<b>{r['district']}</b><br>"
                f"Demo risk: {level}<br>"
                f"Probability: {pct:.1f}%"
            )

        ).add_to(m)


    # Selected location marker

    lat, lon = COORDS[selected_district]

    folium.Marker(

        [lat, lon],

        tooltip=f"Selected: {selected_district}",

        popup=(
            f"Simulator result: {input_level} "
            f"({input_probability * 100:.1f}%)"
        ),

        icon=folium.Icon(
            color="blue",
            icon="info-sign"
        )

    ).add_to(m)


    st_folium(
        m,
        height=500,
        use_container_width=True,
        key="flood_prediction_map"
    )


    # ==============================
    # ANALYTICS
    # ==============================

    left, right = st.columns(2)

    with left:

        st.subheader(
            "Rainfall by Location"
        )

        chart = px.bar(

            latest.sort_values(
                "rainfall_1d",
                ascending=False
            ),

            x="district",

            y="rainfall_1d",

            color="risk_level",

            color_discrete_map={
                "LOW": "#2E8B57",
                "MODERATE": "#D6A51D",
                "HIGH": "#E67E22",
                "CRITICAL": "#C0392B"
            },

            labels={
                "rainfall_1d": "Sample rainfall (mm, 24h)",
                "district": "District"
            }

        )

        st.plotly_chart(
            chart,
            use_container_width=True
        )


    with right:

        st.subheader(
            "Flood Probability"
        )

        chart2 = px.bar(

            latest.sort_values(
                "flood_probability",
                ascending=False
            ),

            x="district",

            y="flood_probability",

            color="risk_level",

            color_discrete_map={
                "LOW": "#2E8B57",
                "MODERATE": "#D6A51D",
                "HIGH": "#E67E22",
                "CRITICAL": "#C0392B"
            },

            labels={
                "flood_probability": "Demo probability",
                "district": "District"
            }

        )

        chart2.update_yaxes(
            tickformat=".0%",
            range=[0, 1]
        )

        st.plotly_chart(
            chart2,
            use_container_width=True
        )


    # ==============================
    # SELECTED DISTRICT PREDICTION
    # ==============================

    st.subheader(
        "Selected District Prediction"
    )

    st.write(
        f"**Location:** {selected_district}"
    )

    st.progress(
        input_probability,
        text=(
            f"Experimental model probability: "
            f"{input_probability:.0%}"
        )
    )

    st.markdown(
        f"### Risk: {input_level}"
    )

    st.caption(
        "This probability comes from a model trained "
        "on synthetic labels. It has not been validated "
        "for real-world flood forecasting."
    )


    # ==============================
    # RESPONSE SUGGESTIONS
    # ==============================

    st.subheader(
        "Response Suggestions"
    )

    for item in recommendations(input_level):

        st.markdown(
            f"- {item}"
        )


    # ==============================
    # EMAIL AND SMS ALERT
    # ==============================

    st.subheader(
        "Flood Alert System"
    )

    st.write(
        "Send an alert manually when the selected district "
        "has a HIGH or CRITICAL experimental risk result."
    )

    receiver_phone = st.text_input(
        "SMS Receiver Phone Number",
        placeholder="+8801XXXXXXXXX",
        key="flood_alert_phone"
    )

    if input_level in ["HIGH", "CRITICAL"]:

        st.warning(
            f"{selected_district} has an experimental "
            f"{input_level} risk result."
        )

        if st.button(
            "Send Flood Alert",
            key="send_flood_alert_button"
        ):

            alert_risk = (
                "SEVERE"
                if input_level == "CRITICAL"
                else "HIGH"
            )

            try:

                result = send_flood_alert(

                    district=selected_district,

                    risk_level=alert_risk,

                    rainfall=rain_1d,

                    water_level=river,

                    danger_level=danger,

                    phone_number=receiver_phone.strip() or None

                )

                if result.get("alert_sent"):

                    st.success(
                        "At least one alert channel succeeded."
                    )

                else:

                    st.error(
                        "No alert was sent successfully."
                    )

                st.write(
                    "Email result:",
                    result.get("email")
                )

                st.write(
                    "SMS result:",
                    result.get("sms")
                )

            except Exception as e:

                st.error(
                    f"Alert sending error: {e}"
                )

    else:

        st.info(
            "Alert sending is disabled for LOW and MODERATE risk."
        )


    # ==============================
    # RAIN FORECAST & PREDICTION
    # ==============================

    st.subheader(
        "Rain Forecast & Prediction"
    )

    rain_prob_24h = float(
        weather_data["rain_probability_24h"]
    )

    rain_prob_3d = float(
        weather_data["rain_probability_3d"]
    )

    forecast_rain_24h = float(
        weather_data["rainfall_forecast_24h"]
    )

    forecast_rain_3d = float(
        weather_data["rainfall_forecast_3d"]
    )


    # Rain prediction summary

    if forecast_rain_24h >= 20:

        rain_status = "Heavy Rain Expected"

        st.error(
            "Heavy rainfall may occur in the next 24 hours."
        )

    elif forecast_rain_24h >= 5:

        rain_status = "Moderate Rain Expected"

        st.warning(
            "Moderate rainfall may occur in the next 24 hours."
        )

    elif forecast_rain_24h > 0.1:

        rain_status = "Light Rain Expected"

        st.info(
            "Light rainfall may occur in the next 24 hours."
        )

    else:

        rain_status = "No Significant Rain Expected"

        st.success(
            "No significant rainfall is expected in the next 24 hours."
        )


    st.markdown(
        f"### {rain_status}"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Peak Hourly Rain Chance (24h)",
        f"{rain_prob_24h:.0f}%"
    )

    c2.metric(
        "Expected Rain (24h)",
        f"{forecast_rain_24h:.1f} mm"
    )

    c3.metric(
        "Peak Hourly Rain Chance (3d)",
        f"{rain_prob_3d:.0f}%"
    )

    c4.metric(
        "Expected Rain (3d)",
        f"{forecast_rain_3d:.1f} mm"
    )


    # ==============================
    # HOURLY FORECAST
    # ==============================

    forecast_df = pd.DataFrame(
        weather_data["forecast_24h"]
    )

    required_forecast_columns = [
        "Time",
        "Rain Probability (%)",
        "Expected Rain (mm)"
    ]

    missing_forecast_columns = [
        col for col in required_forecast_columns
        if col not in forecast_df.columns
    ]

    if missing_forecast_columns:

        st.warning(
            f"Forecast data missing columns: "
            f"{missing_forecast_columns}"
        )

    elif forecast_df.empty:

        st.warning(
            "Hourly forecast data is unavailable."
        )

    else:

        st.write(
            "Hourly Rain Probability (%)"
        )

        st.line_chart(
            forecast_df.set_index("Time")[
                ["Rain Probability (%)"]
            ]
        )

        st.write(
            "Hourly Rainfall Forecast (mm)"
        )

        st.bar_chart(
            forecast_df.set_index("Time")[
                ["Expected Rain (mm)"]
            ]
        )


    st.caption(
        "Source: Open-Meteo Forecast API. "
        "Rain categories are indicative thresholds, "
        "not official warnings."
    )
