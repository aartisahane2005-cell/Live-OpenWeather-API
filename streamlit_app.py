
import os
import streamlit as st
import pandas as pd

# Configure page
st.set_page_config(
    page_title="Live Weather Dashboard",
    page_icon="🌤️",
    layout="wide"
)

# Read API key securely from Streamlit Secrets
try:
    api_key = st.secrets.get("OPENWEATHER_API_KEY", "")
except Exception:
    api_key = ""

if api_key:
    os.environ["OPENWEATHER_API_KEY"] = api_key

# Import after setting the API key
from weather_api import get_current_weather, get_forecast, WeatherAPIError

# Custom styling
st.markdown("""
<style>
.main {
    background-color: #101827;
}
.weather-card {
    padding: 22px;
    border-radius: 15px;
    background: #1e293b;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# Header
st.title("🌤️ Live Weather Dashboard")
st.caption("Real-time weather information powered by OpenWeather API")

# Sidebar
st.sidebar.header("Weather Settings")

city = st.sidebar.text_input("Enter City", "Pune")

unit = st.sidebar.selectbox(
    "Temperature Unit",
    ["Celsius (°C)", "Fahrenheit (°F)"]
)

units = "metric" if unit == "Celsius (°C)" else "imperial"
symbol = "°C" if units == "metric" else "°F"

search = st.sidebar.button("Get Weather", type="primary")

# Main dashboard
if search:
    if not city.strip():
        st.warning("Please enter a city name.")

    else:
        try:
            with st.spinner("Fetching weather information..."):

                current = get_current_weather(city.strip(), units)
                forecast = get_forecast(city.strip(), units, days=5)

            st.subheader(f"📍 Weather in {current['city']}")

            # Current weather
            st.markdown("### Current Weather")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Temperature",
                f"{current['temperature']} {symbol}"
            )

            col2.metric(
                "Feels Like",
                f"{current['feels_like']} {symbol}"
            )

            col3.metric(
                "Humidity",
                f"{current['humidity']}%"
            )

            col4.metric(
                "Wind Speed",
                f"{current['wind_speed']} {'m/s' if units == 'metric' else 'mph'}"
            )

            st.markdown("---")

            st.subheader("🌥️ Weather Conditions")

            st.info(
                f"**{current['condition']}** — "
                f"{current['description'].capitalize()}"
            )

            st.caption(
                f"Weather data timestamp (UTC): {current['timestamp']}"
            )

            # Forecast
            st.markdown("---")
            st.subheader("📅 5-Day Weather Forecast")

            if forecast:
                df = pd.DataFrame(forecast)

                df["date"] = pd.to_datetime(df["date"])

                st.dataframe(
                    df[["date", "temp_avg", "description"]].rename(
                        columns={
                            "date": "Date",
                            "temp_avg": f"Average Temperature ({symbol})",
                            "description": "Weather"
                        }
                    ),
                    use_container_width=True,
                    hide_index=True
                )

                chart_df = df.set_index("date")[["temp_avg"]]
                st.line_chart(chart_df)

            else:
                st.warning("No forecast information available.")

        except WeatherAPIError as e:
            st.error(str(e))

        except Exception as e:
            st.error(f"Something went wrong: {e}")

else:
    st.info("Enter a city in the sidebar and click Get Weather.")

    st.markdown("""
    ### Features
    - 🌡️ Current temperature
    - 🤗 Feels-like temperature
    - 💧 Humidity
    - 💨 Wind speed
    - 📅 Five-day weather forecast
    - 📊 Temperature trend chart
    """)
