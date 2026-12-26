
import requests
import pandas as pd
import streamlit as st
import folium
import plotly.express as px

from datetime import datetime, timedelta, timezone
from streamlit_folium import st_folium


# ==============================
# USGS API CONFIGURATION
# ==============================

USGS_API = "https://earthquake.usgs.gov/fdsnws/event/1/query"

# Bay of Bengal and surrounding region
REGION = {
    "minlatitude": 0,
    "maxlatitude": 30,
    "minlongitude": 75,
    "maxlongitude": 105
}


# ==============================
# FETCH LIVE EARTHQUAKE DATA
# ==============================

@st.cache_data(ttl=300)
def get_earthquake_data(days=7, min_magnitude=4.5):

    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(days=days)

    params = {
        "format": "geojson",
        "starttime": start_time.strftime("%Y-%m-%dT%H:%M:%S"),
        "endtime": end_time.strftime("%Y-%m-%dT%H:%M:%S"),
        "minmagnitude": min_magnitude,
        "orderby": "time",
        "limit": 500,
        **REGION
    }

    response = requests.get(
        USGS_API,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    earthquakes = []

    for feature in result.get("features", []):

        properties = feature.get("properties", {})
        geometry = feature.get("geometry", {})

        coordinates = geometry.get("coordinates", [])

        if len(coordinates) < 3:
            continue

        longitude = coordinates[0]
        latitude = coordinates[1]
        depth = coordinates[2]

        earthquake_time = datetime.fromtimestamp(
            properties["time"] / 1000,
            tz=timezone.utc
        )

        earthquakes.append({

            "Magnitude": properties.get("mag"),

            "Location": properties.get("place", "Unknown"),

            "Latitude": latitude,

            "Longitude": longitude,

            "Depth (km)": depth,

            "Time (UTC)": earthquake_time.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),

            "USGS Tsunami Flag": properties.get("tsunami", 0),

            "USGS Event URL": properties.get("url", "")

        })

    return pd.DataFrame(earthquakes)


# ==============================
# MAGNITUDE CLASSIFICATION
# ==============================

def magnitude_category(magnitude):

    if magnitude >= 7.0:
        return "Major Earthquake"

    elif magnitude >= 6.0:
        return "Strong Earthquake"

    elif magnitude >= 5.0:
        return "Moderate Earthquake"

    return "Light Earthquake"


# ==============================
# MAP MARKER COLOR
# ==============================

def get_marker_color(magnitude, tsunami_flag):

    if tsunami_flag == 1:
        return "red"

    if magnitude >= 7.0:
        return "red"

    elif magnitude >= 6.0:
        return "orange"

    return "blue"


# ==============================
# TSUNAMI MONITORING DASHBOARD
# ==============================

def show_tsunami_monitoring():

    st.title("🌊 Tsunami Monitoring System")

    st.caption(
        "Bay of Bengal Earthquake Monitoring & Tsunami Event Tracking"
    )

    st.info(
        "Live earthquake observations are retrieved from the USGS API. "
        "The USGS tsunami field is an event flag, not a live official "
        "tsunami warning."
    )

    # ==============================
    # SIDEBAR FILTERS
    # ==============================

    st.sidebar.subheader("Tsunami Monitoring Settings")

    selected_days = st.sidebar.selectbox(
        "Monitoring Period",
        [1, 7, 30],
        index=1,
        format_func=lambda x: f"Last {x} Days",
        key="tsunami_monitoring_days"
    )

    min_magnitude = st.sidebar.selectbox(
        "Minimum Earthquake Magnitude",
        [4.0, 4.5, 5.0, 5.5, 6.0],
        index=1,
        key="tsunami_min_magnitude"
    )

    if st.sidebar.button(
        "Refresh Live Data",
        key="refresh_tsunami_data"
    ):
        get_earthquake_data.clear()

    # ==============================
    # FETCH DATA
    # ==============================

    try:

        with st.spinner(
            "Fetching live earthquake data from USGS..."
        ):

            df = get_earthquake_data(
                days=selected_days,
                min_magnitude=min_magnitude
            )

    except requests.RequestException as e:

        st.error(
            f"Unable to fetch USGS data: {e}"
        )

        st.link_button(
            "Open USGS Earthquake Map",
            "https://earthquake.usgs.gov/earthquakes/map/"
        )

        return

    except Exception as e:

        st.error(
            f"Monitoring error: {e}"
        )

        return

    # ==============================
    # NO DATA
    # ==============================

    if df.empty:

        st.success(
            "No earthquakes found matching the selected filters "
            "in the monitoring region."
        )

        return

    # ==============================
    # DATA PROCESSING
    # ==============================

    df["USGS Tsunami Flag"] = (
        pd.to_numeric(
            df["USGS Tsunami Flag"],
            errors="coerce"
        )
        .fillna(0)
        .astype(int)
    )

    df["Magnitude"] = pd.to_numeric(
        df["Magnitude"],
        errors="coerce"
    )

    df["Depth (km)"] = pd.to_numeric(
        df["Depth (km)"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["Magnitude", "Latitude", "Longitude"]
    )

    flagged_events = df[
        df["USGS Tsunami Flag"] == 1
    ]

    major_events = df[
        df["Magnitude"] >= 7.0
    ]

    latest_event = df.iloc[0]

    # ==============================
    # TOP METRICS
    # ==============================

    st.subheader("Earthquake Monitoring Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Earthquakes",
        len(df)
    )

    c2.metric(
        "Strong Earthquakes (M6+)",
        len(df[df["Magnitude"] >= 6.0])
    )

    c3.metric(
        "Major Earthquakes (M7+)",
        len(major_events)
    )

    c4.metric(
        "USGS Tsunami-Flagged Events",
        len(flagged_events)
    )

    st.divider()

    # ==============================
    # USGS TSUNAMI FLAG STATUS
    # ==============================

    st.subheader("USGS Tsunami Event Flags")

    if not flagged_events.empty:

        st.warning(
            f"{len(flagged_events)} earthquake event(s) "
            "have the USGS tsunami flag set to 1. "
            "Review the individual USGS event details and "
            "official warning sources."
        )

        for _, event in flagged_events.iterrows():

            st.markdown(
                f"""
                **Magnitude:** {event['Magnitude']}

                **Location:** {event['Location']}

                **Depth:** {event['Depth (km)']} km

                **Time (UTC):** {event['Time (UTC)']}
                """
            )

            if event["USGS Event URL"]:
                st.link_button(
                    "View USGS Event Details",
                    event["USGS Event URL"],
                    key=f"usgs_event_{event.name}"
                )

    else:

        st.success(
            "No USGS tsunami-flagged earthquake events "
            "were returned for the selected period and region."
        )

    st.divider()

    # ==============================
    # EARTHQUAKE MAP
    # ==============================

    st.subheader("Bay of Bengal Earthquake Map")

    earthquake_map = folium.Map(
        location=[15.0, 88.0],
        zoom_start=4,
        tiles="OpenStreetMap"
    )

    # Bay of Bengal reference marker

    folium.Marker(
        location=[15.0, 88.0],
        tooltip="Bay of Bengal",
        icon=folium.Icon(
            color="blue",
            icon="info-sign"
        )
    ).add_to(earthquake_map)

    for _, event in df.iterrows():

        magnitude = event["Magnitude"]

        color = get_marker_color(
            magnitude,
            event["USGS Tsunami Flag"]
        )

        tsunami_status = (
            "USGS tsunami flag: YES"
            if event["USGS Tsunami Flag"] == 1
            else "USGS tsunami flag: NO"
        )

        popup_html = f"""
        <b>Earthquake Information</b><br>
        Magnitude: {magnitude}<br>
        Location: {event['Location']}<br>
        Depth: {event['Depth (km)']} km<br>
        Time: {event['Time (UTC)']} UTC<br>
        {tsunami_status}
        """

        folium.CircleMarker(

            location=[
                event["Latitude"],
                event["Longitude"]
            ],

            radius=max(5, magnitude * 1.5),

            color=color,

            fill=True,

            fill_color=color,

            fill_opacity=0.7,

            popup=folium.Popup(
                popup_html,
                max_width=300
            )

        ).add_to(earthquake_map)

    st_folium(
        earthquake_map,
        height=550,
        use_container_width=True,
        key="tsunami_earthquake_map"
    )

    st.caption(
        "Red: USGS tsunami-flagged event or magnitude 7+. "
        "Orange: magnitude 6+. Blue: other monitored events. "
        "Marker colors are visualization categories, not warning levels."
    )

    st.divider()

    # ==============================
    # EARTHQUAKE ANALYTICS
    # ==============================

    st.subheader("Earthquake Analytics")

    left, right = st.columns(2)

    with left:

        st.write("Earthquake Magnitude Distribution")

        magnitude_chart = px.histogram(
            df,
            x="Magnitude",
            nbins=15,
            title="Magnitude Distribution",
            labels={
                "Magnitude": "Earthquake Magnitude"
            }
        )

        st.plotly_chart(
            magnitude_chart,
            use_container_width=True
        )

    with right:

        st.write("Earthquake Depth Analysis")

        depth_chart = px.scatter(
            df,
            x="Magnitude",
            y="Depth (km)",
            hover_name="Location",
            color="USGS Tsunami Flag",
            title="Magnitude vs Depth",
            labels={
                "Magnitude": "Magnitude",
                "Depth (km)": "Depth (km)",
                "USGS Tsunami Flag": "USGS Flag"
            }
        )

        st.plotly_chart(
            depth_chart,
            use_container_width=True
        )

    st.divider()

    # ==============================
    # EARTHQUAKE RECORDS
    # ==============================

    st.subheader("Recent Earthquake Records")

    display_df = df[
        [
            "Magnitude",
            "Location",
            "Depth (km)",
            "Time (UTC)",
            "USGS Tsunami Flag"
        ]
    ]

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    # ==============================
    # OFFICIAL INFORMATION
    # ==============================

    st.subheader("Official Tsunami Information")

    st.markdown(
        """
        - [USGS Earthquake Monitoring](https://earthquake.usgs.gov/earthquakes/map/)
        - [NOAA Tsunami Warning Center](https://www.tsunami.gov/)
        - [NOAA Tsunami Safety](https://www.weather.gov/safety/tsunami)
        """
    )

    st.warning(
        "IMPORTANT: This project is an earthquake and tsunami-event "
        "monitoring dashboard, NOT an operational tsunami warning or "
        "prediction system. USGS earthquake data and its tsunami flag "
        "must not be interpreted as a confirmed current tsunami threat. "
        "Always follow official warnings and instructions from "
        "the relevant national authorities."
    )
