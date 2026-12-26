
import streamlit as st
import pandas as pd
import plotly.express as px
import folium
from streamlit_folium import st_folium


def show_earthquake_monitoring():

    st.title("Earthquake Monitoring")
    st.caption(
        "Earthquake Activity Monitoring System"
    )

    # --------------------------------
    # Prototype Earthquake Dataset
    # --------------------------------

    earthquake_data = [
        {
            "location": "Dhaka, Bangladesh",
            "latitude": 23.8103,
            "longitude": 90.4125,
            "magnitude": 3.8,
            "depth": 15,
            "date": "2026-11-25 10:30",
        },
        {
            "location": "Sylhet, Bangladesh",
            "latitude": 24.8949,
            "longitude": 91.8687,
            "magnitude": 4.5,
            "depth": 22,
            "date": "2026-11-24 18:45",
        },
        {
            "location": "Chittagong, Bangladesh",
            "latitude": 22.3569,
            "longitude": 91.7832,
            "magnitude": 3.2,
            "depth": 10,
            "date": "2026-11-23 14:20",
        },
        {
            "location": "Mymensingh, Bangladesh",
            "latitude": 24.7471,
            "longitude": 90.4203,
            "magnitude": 5.1,
            "depth": 35,
            "date": "2026-11-22 09:15",
        },
        {
            "location": "Rangpur, Bangladesh",
            "latitude": 25.7439,
            "longitude": 89.2752,
            "magnitude": 2.9,
            "depth": 12,
            "date": "2026-11-21 16:10",
        },
        {
            "location": "Cox's Bazar, Bangladesh",
            "latitude": 21.4272,
            "longitude": 92.0058,
            "magnitude": 4.2,
            "depth": 28,
            "date": "2026-11-20 11:50",
        },
        {
            "location": "Bandarban, Bangladesh",
            "latitude": 22.1953,
            "longitude": 92.2184,
            "magnitude": 5.8,
            "depth": 40,
            "date": "2026-11-19 07:30",
        }
    ]

    df = pd.DataFrame(earthquake_data)

    # --------------------------------
    # Severity Classification
    # --------------------------------

    def get_severity(magnitude):

        if magnitude < 3.0:
            return "Minor"

        elif magnitude < 4.0:
            return "Light"

        elif magnitude < 5.0:
            return "Moderate"

        elif magnitude < 6.0:
            return "Strong"

        else:
            return "Major"

    df["severity"] = df["magnitude"].apply(get_severity)

    # --------------------------------
    # Dashboard Statistics
    # --------------------------------

    total_events = len(df)

    highest_magnitude = df["magnitude"].max()

    average_magnitude = round(
        df["magnitude"].mean(), 2
    )

    strong_events = len(
        df[df["magnitude"] >= 5.0]
    )

    st.subheader("📊 Earthquake Statistics")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Events",
        total_events
    )

    col2.metric(
        "Highest Magnitude",
        highest_magnitude
    )

    col3.metric(
        "Average Magnitude",
        average_magnitude
    )

    col4.metric(
        "Strong Events",
        strong_events
    )

    st.divider()

    # --------------------------------
    # Earthquake Map
    # --------------------------------

    st.subheader("📍 Earthquake Location Map")

    earthquake_map = folium.Map(
        location=[23.8, 90.4],
        zoom_start=7
    )

    for _, row in df.iterrows():

        if row["magnitude"] >= 5:
            color = "red"

        elif row["magnitude"] >= 4:
            color = "orange"

        else:
            color = "green"

        folium.CircleMarker(
            location=[
                row["latitude"],
                row["longitude"]
            ],
            radius=5 + row["magnitude"] * 2,
            popup=f"""
            Location: {row['location']}<br>
            Magnitude: {row['magnitude']}<br>
            Depth: {row['depth']} km<br>
            Severity: {row['severity']}
            """,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.7
        ).add_to(earthquake_map)

    st_folium(
        earthquake_map,
        width=None,
        height=450
    )

    st.caption(
        "Map markers represent prototype earthquake locations, not verified seismic events."
    )

    st.divider()

    # --------------------------------
    # Magnitude Distribution
    # --------------------------------

    st.subheader("📈 Magnitude Distribution")

    fig = px.bar(
        df,
        x="location",
        y="magnitude",
        color="severity",
        title="Earthquake Magnitude by Location",
        labels={
            "location": "Location",
            "magnitude": "Magnitude"
        }
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # --------------------------------
    # Earthquake Records
    # --------------------------------

    st.subheader("📋 Earthquake Records")

    st.dataframe(
        df[
            [
                "location",
                "magnitude",
                "depth",
                "severity",
                "date"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # --------------------------------
    # Magnitude Filter
    # --------------------------------

    st.subheader("🔎 Filter Earthquake Events")

    min_magnitude = st.slider(
        "Minimum Magnitude",
        min_value=0.0,
        max_value=8.0,
        value=3.0,
        step=0.1
    )

    filtered_df = df[
        df["magnitude"] >= min_magnitude
    ]

    st.write(
        f"Found {len(filtered_df)} earthquake records."
    )

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Prototype Mode: All earthquake records are "
        "synthetic demonstration data. This module "
        "does not provide real-time earthquake alerts."
    )
