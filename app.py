
import streamlit as st
import requests
from datetime import datetime


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Weather Forecast App",
    page_icon="🌤️",
    layout="wide"
)


# ==========================================
# 2. WEATHER CONDITION FUNCTION
# ==========================================

def get_weather_description(code):

    weather_conditions = {
        0: ("Clear Sky", "☀️"),
        1: ("Mainly Clear", "🌤️"),
        2: ("Partly Cloudy", "⛅"),
        3: ("Overcast", "☁️"),
        45: ("Fog", "🌫️"),
        48: ("Depositing Rime Fog", "🌫️"),
        51: ("Light Drizzle", "🌦️"),
        53: ("Moderate Drizzle", "🌦️"),
        55: ("Dense Drizzle", "🌧️"),
        61: ("Slight Rain", "🌧️"),
        63: ("Moderate Rain", "🌧️"),
        65: ("Heavy Rain", "🌧️"),
        71: ("Slight Snow", "🌨️"),
        73: ("Moderate Snow", "🌨️"),
        75: ("Heavy Snow", "❄️"),
        80: ("Rain Showers", "🌦️"),
        81: ("Moderate Rain Showers", "🌧️"),
        82: ("Violent Rain Showers", "⛈️"),
        95: ("Thunderstorm", "⛈️"),
        96: ("Thunderstorm with Hail", "⛈️"),
        99: ("Heavy Thunderstorm with Hail", "⛈️")
    }

    return weather_conditions.get(
        code,
        ("Unknown Weather", "🌍")
    )


# ==========================================
# 3. GET CITY COORDINATES
# ==========================================

def get_city_coordinates(city):

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    response = requests.get(
        url,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    if not data.get("results"):
        return None

    location = data["results"][0]

    return {
        "name": location["name"],
        "country": location.get("country", "Unknown"),
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "timezone": location.get("timezone", "Unknown")
    }


# ==========================================
# 4. GET WEATHER INFORMATION
# ==========================================

def get_weather_data(latitude, longitude):

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,

        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "is_day,"
            "precipitation,"
            "weather_code,"
            "wind_speed_10m"
        ),

        "daily": (
            "weather_code,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "sunrise,"
            "sunset,"
            "precipitation_probability_max"
        ),

        "timezone": "auto",
        "forecast_days": 7
    }

    response = requests.get(
        url,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    return response.json()


# ==========================================
# 5. APPLICATION HEADER
# ==========================================

st.title("🌤️ Weather Forecast Application")

st.write(
    "Check current weather conditions "
    "and 7-day weather forecasts for any city."
)

st.divider()


# ==========================================
# 6. CITY SEARCH
# ==========================================

with st.form("weather_search"):

    city = st.text_input(
        "Enter City Name",
        placeholder="Example: Chennai, Madurai, London"
    )

    search_button = st.form_submit_button(
        "🔍 Get Weather"
    )


# ==========================================
# 7. FETCH AND DISPLAY WEATHER
# ==========================================

if search_button:

    if not city.strip():

        st.warning("Please enter a city name.")

    else:

        try:

            with st.spinner("Fetching weather information..."):

                location = get_city_coordinates(city.strip())

                if location is None:

                    st.error(
                        "City not found. Please enter a valid city name."
                    )

                else:

                    weather = get_weather_data(
                        location["latitude"],
                        location["longitude"]
                    )

                    current = weather["current"]
                    daily = weather["daily"]

                    description, icon = get_weather_description(
                        current["weather_code"]
                    )

                    # ------------------------------
                    # LOCATION DETAILS
                    # ------------------------------

                    st.subheader(
                        f"📍 {location['name']}, {location['country']}"
                    )

                    st.caption(
                        f"Timezone: {location['timezone']}"
                    )

                    # ------------------------------
                    # CURRENT WEATHER
                    # ------------------------------

                    st.markdown("## Current Weather")

                    col1, col2 = st.columns([1, 2])

                    with col1:

                        st.metric(
                            label="Temperature",
                            value=f"{current['temperature_2m']} °C"
                        )

                        st.markdown(
                            f"### {icon} {description}"
                        )

                    with col2:

                        c1, c2 = st.columns(2)

                        c1.metric(
                            "Feels Like",
                            f"{current['apparent_temperature']} °C"
                        )

                        c2.metric(
                            "Humidity",
                            f"{current['relative_humidity_2m']} %"
                        )

                        c3, c4 = st.columns(2)

                        c3.metric(
                            "Wind Speed",
                            f"{current['wind_speed_10m']} km/h"
                        )

                        c4.metric(
                            "Precipitation",
                            f"{current['precipitation']} mm"
                        )

                    st.caption(
                        f"Last weather observation: {current['time']}"
                    )

                    st.divider()

                    # ------------------------------
                    # SEVEN DAY FORECAST
                    # ------------------------------

                    st.markdown("## 📅 7-Day Weather Forecast")

                    columns = st.columns(4)

                    for index in range(7):

                        date = datetime.strptime(
                            daily["time"][index],
                            "%Y-%m-%d"
                        )

                        forecast_description, forecast_icon = (
                            get_weather_description(
                                daily["weather_code"][index]
                            )
                        )

                        with columns[index % 4]:

                            with st.container(border=True):

                                st.markdown(
                                    f"**{date.strftime('%A')}**"
                                )

                                st.caption(
                                    date.strftime("%d %b %Y")
                                )

                                st.markdown(
                                    f"## {forecast_icon}"
                                )

                                st.write(
                                    forecast_description
                                )

                                st.metric(
                                    "Max Temperature",
                                    f"{daily['temperature_2m_max'][index]} °C"
                                )

                                st.metric(
                                    "Min Temperature",
                                    f"{daily['temperature_2m_min'][index]} °C"
                                )

                                st.write(
                                    "🌧️ Rain probability:",
                                    f"{daily['precipitation_probability_max'][index]} %"
                                )

                    st.divider()

                    # ------------------------------
                    # SUNRISE AND SUNSET
                    # ------------------------------

                    st.markdown("## 🌅 Sunrise & Sunset")

                    sun1, sun2 = st.columns(2)

                    sun1.metric(
                        "Sunrise",
                        daily["sunrise"][0].split("T")[1]
                    )

                    sun2.metric(
                        "Sunset",
                        daily["sunset"][0].split("T")[1]
                    )

                    # ------------------------------
                    # FOOTER
                    # ------------------------------

                    st.divider()

                    st.caption(
                        "Weather data provided by Open-Meteo API."
                    )

        except requests.exceptions.Timeout:

            st.error(
                "The weather service took too long to respond. "
                "Please try again."
            )

        except requests.exceptions.RequestException as error:

            st.error(
                f"Unable to connect to the weather service: {error}"
            )

        except (KeyError, IndexError, ValueError) as error:

            st.error(
                f"Unable to process weather information: {error}"
            )


# ==========================================
# 8. FOOTER
# ==========================================

st.divider()

st.caption(
    "Developed using Python, Streamlit and Open-Meteo API."
)
