"""
UrbanPulse Dashboard
--------------------
Streamlit dashboard for current environmental data
(weather + air quality) using OpenWeatherMap and AirVisual APIs.
"""

import streamlit as st
from datetime import datetime

from urban_pulse.analytics.aggregator import aggregate_data
from urban_pulse.analytics.insights import compute_city_summary, detect_aqi_alerts
from urban_pulse.data.weather_api import get_weather
from urban_pulse.data.air_quality_api import get_air_quality

# -------------------------------------------------
# STREAMLIT CONFIG
# -------------------------------------------------
st.set_page_config(
    page_title="🌆 UrbanPulse Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("🌆 UrbanPulse: Smart City Environmental Dashboard")
st.markdown(
    "Real-time **weather** and **air quality analytics** for sustainable urban monitoring."
)

# -------------------------------------------------
# CITY SELECTION
# -------------------------------------------------
CITY_MAP = {
    "Hyderabad": ("Telangana", "India"),
    "Delhi": ("Delhi", "India"),
    "Mumbai": ("Maharashtra", "India"),
    "Bangalore": ("Karnataka", "India"),
    "Chennai": ("Tamil Nadu", "India"),
}

selected_city = st.selectbox("🏙️ Select City", list(CITY_MAP.keys()), index=0)

# -------------------------------------------------
# FETCH AND DISPLAY DATA
# -------------------------------------------------
if st.button("🔄 Fetch Environmental Data"):
    with st.spinner("Fetching latest data..."):
        try:
            state, country = CITY_MAP[selected_city]

            # --- Current snapshot ---
            weather_now = get_weather(selected_city, country=country)
            air_now = get_air_quality(selected_city, state=state, country=country)
            current_df = aggregate_data(weather_now, air_now)

            if current_df.empty:
                st.warning("⚠️ No current data available. Try again later.")
            else:
                st.success("✅ Data fetched successfully!")

                # ========================
                # SECTION 1: Current Snapshot
                # ========================
                st.subheader("📍 Current Environmental Snapshot")

                current_data = current_df.iloc[-1]  # most recent
                col1, col2, col3 = st.columns(3)
                col1.metric("🌡️ Temperature (°C)", f"{current_data['temperature']:.1f}")
                col2.metric("💧 Humidity (%)", f"{current_data['humidity']}")
                col3.metric("🌫️ AQI (US)", f"{current_data['aqi']}")

                # AQI Alert (if any)
                if current_data['aqi'] > 100:
                    st.warning("⚠️ Unhealthy air quality detected! Consider limiting outdoor activities.")
                else:
                    st.info("✅ Air quality is within safe range.")

                # ========================
                # SECTION 2: City Summary & AQI Alerts
                # ========================
                st.subheader("📊 City Summary")
                summary = compute_city_summary(current_df)
                st.dataframe(summary, use_container_width=True)

                st.subheader("⚠️ AQI Alerts (Threshold > 100)")
                alerts = detect_aqi_alerts(current_df)
                if alerts.empty:
                    st.info("No AQI alerts at the current snapshot.")
                else:
                    st.dataframe(alerts, use_container_width=True)

                st.caption(
                    f"Last updated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}"
                )

        except Exception as e:
            st.error(f"❌ Error fetching data: {e}")
