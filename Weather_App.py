import os
import time
from datetime import datetime, timezone, timedelta
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY")
BASE_URL = "https://api.openweathermap.org/data/2.5/"
cache = {}


def fetch(endpoint, city):
    response = requests.get(BASE_URL + endpoint,
                            params={"q": city, "appid": API_KEY, "units": "metric"},
                            timeout=10)
    errors = {401: "Invalid or inactive API key.", 404: "City not found.",
              429: "Request limit reached. Try again later."}
    if response.status_code != 200:
        raise ValueError(errors.get(response.status_code, "Weather service error."))
    return response.json()


def get_weather(city):
    key = city.strip().casefold()
    if key in cache and time.monotonic() - cache[key][0] < 300:
        return cache[key][1]
    current = fetch("weather", city)
    forecast = fetch("forecast", city)
    result = (current, forecast)
    cache[key] = (time.monotonic(), result)
    return result


def display_weather(current, forecast):
    print(f"\nWeather in {current['name']}, {current['sys']['country']}")
    print(f"Temperature: {current['main']['temp']} °C")
    print(f"Humidity: {current['main']['humidity']}%")
    print("Condition:", current['weather'][0]['description'].title())
    print("\nShort forecast (local time):")
    local = timezone(timedelta(seconds=forecast['city']['timezone']))
    for item in forecast['list'][:3]:
        stamp = datetime.fromtimestamp(item['dt'], local).strftime('%d %b, %H:%M')
        print(f"{stamp}: {item['main']['temp']} °C, "
              f"{item['weather'][0]['description']}")


def main():
    if not API_KEY:
        print("Set OPENWEATHER_API_KEY in your environment first.")
        return
    while True:
        city = input("\nEnter city (or quit): ").strip()
        if city.lower() == "quit":
            break
        if not city:
            print("Please enter a city name.")
            continue
        try:
            display_weather(*get_weather(city))
        except requests.RequestException:
            print("Network or response error. Try again later.")
        except ValueError as error:
            print(error)
        except (KeyError, IndexError, TypeError):
            print("Unexpected weather data received.")


if __name__ == "__main__":
    main()
