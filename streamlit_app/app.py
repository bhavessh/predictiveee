import os

import pandas as pd
import pydeck as pdk
import requests
import streamlit as st

API_BASE_URL = os.getenv("https://predictiveee.onrender.com", "http://localhost:4000")
CITIES = ["NCR", "Jaipur", "Pune", "Hyderabad"]

st.set_page_config(page_title="Growth Velocity", layout="wide")

st.title("Predictive Urban Growth Modeling")
st.caption("Heatmap of growth velocity scores for high-growth zones")

city = st.selectbox("City", CITIES)

@st.cache_data(ttl=300)
def load_zones(city_name):
    url = f"{API_BASE_URL}/api/zones?city={city_name}"
    res = requests.get(url, timeout=20)
    res.raise_for_status()
    return res.json()

try:
    zones = load_zones(city)
except Exception as exc:
    st.error(f"Failed to load zones: {exc}")
    zones = []

if zones:
    df = pd.DataFrame(
        {
            "name": [z["name"] for z in zones],
            "score": [z["score"] for z in zones],
            "municipal": [z["metrics"]["municipal_declarations"] for z in zones],
            "listing": [z["metrics"]["listing_density"] for z in zones],
            "pricing": [z["metrics"]["pricing_velocity"] for z in zones],
            "rental": [z["metrics"]["rental_absorption"] for z in zones],
            "lat": [z["geo"]["lat"] for z in zones],
            "lng": [z["geo"]["lng"] for z in zones]
        }
    )

    st.subheader("Heatmap")
    layer = pdk.Layer(
        "HeatmapLayer",
        data=df,
        get_position="[lng, lat]",
        get_weight="score",
        radius_pixels=60
    )
    view_state = pdk.ViewState(
        latitude=df["lat"].mean(),
        longitude=df["lng"].mean(),
        zoom=10
    )
    st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view_state))

    st.subheader("Top zones")
    st.dataframe(df.sort_values("score", ascending=False), use_container_width=True)

    st.subheader("Score breakdown")
    st.bar_chart(df.set_index("name")[["municipal", "listing", "pricing", "rental"]])
else:
    st.info("No data available. Run the pipeline to ingest zones.")
