
# =====================================================
# PROJECT: WEATHER DATA SCRAPER & ANALYZER
# LANGUAGE: PYTHON
# DATA SOURCE: OPEN-METEO API
# =====================================================

import requests
import pandas as pd
import matplotlib.pyplot as plt
import os

print("=" * 50)
print("       WEATHER DATA SCRAPER & ANALYZER")
print("=" * 50)

# 1. GET CITY NAME
city = input("\nEnter City Name: ").strip()

if not city:
    print("Please enter a city name.")
    raise SystemExit

try:

    # 2. GET CITY COORDINATES
    print("\nSearching for city...")

    geo_url = "https://geocoding-api.open-meteo.com/v1/search"

    geo_response = requests.get(
        geo_url,
        params={
            "name": city,
            "count": 1,
            "language": "en"
        },
        timeout=15
    )

    geo_response.raise_for_status()
    geo_data = geo_response.json()

    if not geo_data.get("results"):
        print("City not found!")
        raise SystemExit

    place = geo_data["results"][0]

    latitude = place["latitude"]
    longitude = place["longitude"]
    city_name = place["name"]
    country = place.get("country", "Unknown")

    # 3. FETCH WEATHER DATA
    print("Fetching weather information...")

    weather_url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "precipitation",
            "wind_speed_10m"
        ],
        "timezone": "auto"
    }

    response = requests.get(
        weather_url,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    weather = response.json()
    current = weather["current"]
    units = weather["current_units"]

    # 4. DISPLAY WEATHER INFORMATION
    print("\n" + "=" * 40)
    print("         CURRENT WEATHER REPORT")
    print("=" * 40)

    print("City:", city_name)
    print("Country:", country)
    print("Temperature:",
          current["temperature_2m"],
          units["temperature_2m"])

    print("Feels Like:",
          current["apparent_temperature"],
          units["apparent_temperature"])

    print("Humidity:",
          current["relative_humidity_2m"], "%")

    print("Wind Speed:",
          current["wind_speed_10m"],
          units["wind_speed_10m"])

    print("Precipitation:",
          current["precipitation"],
          units["precipitation"])

    # 5. SAVE DATA TO CSV
    record = {
        "Date": current["time"],
        "City": city_name,
        "Country": country,
        "Temperature": current["temperature_2m"],
        "Feels_Like": current["apparent_temperature"],
        "Humidity": current["relative_humidity_2m"],
        "Wind_Speed": current["wind_speed_10m"],
        "Precipitation": current["precipitation"]
    }

    filename = "weather_data.csv"

    new_data = pd.DataFrame([record])

    new_data.to_csv(
        filename,
        mode="a",
        header=not os.path.exists(filename),
        index=False
    )

    print("\nWeather data saved successfully!")

    # 6. ANALYZE WEATHER DATA
    data = pd.read_csv(filename)

    city_data = data[
        data["City"].str.lower() == city_name.lower()
    ]

    print("\n" + "=" * 40)
    print("          WEATHER ANALYSIS")
    print("=" * 40)

    print("Total Records:", len(city_data))

    print("Average Temperature:",
          round(city_data["Temperature"].mean(), 2), "°C")

    print("Maximum Temperature:",
          city_data["Temperature"].max(), "°C")

    print("Minimum Temperature:",
          city_data["Temperature"].min(), "°C")

    print("Average Humidity:",
          round(city_data["Humidity"].mean(), 2), "%")

    print("Average Wind Speed:",
          round(city_data["Wind_Speed"].mean(), 2))

    # 7. GENERATE TEMPERATURE GRAPH
    plt.figure(figsize=(10, 5))

    plt.plot(
        range(1, len(city_data) + 1),
        city_data["Temperature"],
        marker="o",
        label="Temperature"
    )

    plt.title("Temperature Analysis - " + city_name)
    plt.xlabel("Record Number")
    plt.ylabel("Temperature (Celsius)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    plt.savefig("temperature_chart.png")

    plt.show()

    # 8. GENERATE HUMIDITY GRAPH
    plt.figure(figsize=(10, 5))

    plt.plot(
        range(1, len(city_data) + 1),
        city_data["Humidity"],
        marker="o",
        label="Humidity"
    )

    plt.title("Humidity Analysis - " + city_name)
    plt.xlabel("Record Number")
    plt.ylabel("Humidity (%)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    plt.savefig("humidity_chart.png")

    plt.show()

    # 9. FINAL REPORT
    print("\n" + "=" * 40)
    print("          PROJECT COMPLETED")
    print("=" * 40)

    print("CSV File: weather_data.csv")
    print("Temperature Chart: temperature_chart.png")
    print("Humidity Chart: humidity_chart.png")

    print("\nThank you for using Weather Analyzer!")

except requests.RequestException as error:
    print("API connection error:", error)

except (KeyError, ValueError) as error:
    print("Data processing error:", error)

except Exception as error:
    print("Unexpected error:", error)
