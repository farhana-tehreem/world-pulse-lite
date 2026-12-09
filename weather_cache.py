import json
import os
import urllib.parse
import urllib.request
from datetime import datetime

# Save cache.json in the same directory as this script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_FILE = os.path.join(BASE_DIR, "cache.json")


def load_cache():
    """Read previously saved weather records from cache.json."""
    if not os.path.exists(CACHE_FILE):
        return {}
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as file:
            return json.load(file) # Here when the raw json string comes , json.load() converts that into python dictionary
    except (json.JSONDecodeError, OSError):
        return {}


def save_cache(cache_data):
    """Write updated weather records safely to cache.json."""
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as file:
            json.dump(cache_data, file, indent=4)
    except OSError as error:
        print(f"[Warning] Could not save cache file: {error}")


def fetch_city_weather(city_name):
    """
    Fetch live weather from the Open-Meteo API.
    Falls back to cached data (Stale) if offline or if the request fails.
    """
    clean_city = city_name.strip()
    cache_key = clean_city.lower()
    cache_data = load_cache()

    try:
        # Step 1: Convert city name into latitude and longitude
        encoded_city = urllib.parse.quote(clean_city)
        geo_url = (
            f"https://geocoding-api.open-meteo.com/v1/search"
            f"?name={encoded_city}&count=1&language=en&format=json"
        )
        with urllib.request.urlopen(geo_url, timeout=6) as response:
            geo_json = json.loads(response.read().decode("utf-8"))

        results = geo_json.get("results")
        if not results:
            return {
                "city": clean_city,
                "country": "Unknown",
                "temperature": None,
                "windspeed": None,
                "status": "City Not Found",
                "timestamp": "N/A",
            }

        place = results[0]
        lat = place["latitude"]
        lon = place["longitude"]
        resolved_name = place.get("name", clean_city)
        country_name = place.get("country", "Unknown")

        # Step 2: Fetch live weather using coordinates
        weather_url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}&current_weather=true"
        )
        with urllib.request.urlopen(weather_url, timeout=6) as response:
            weather_json = json.loads(response.read().decode("utf-8"))

        current = weather_json.get("current_weather")
        if not current:
            raise ValueError("Missing current_weather in API response")

        now_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        normalized_record = {
            "city": resolved_name,
            "country": country_name,
            "temperature": current["temperature"],
            "windspeed": current["windspeed"],
            "timestamp": now_time,
        }

        # Store successful result in local cache
        cache_data[cache_key] = normalized_record
        save_cache(cache_data)

        result = normalized_record.copy()
        result["status"] = "Live"
        return result

    except Exception:
        # Fallback to cache.json when offline or API fails
        if cache_key in cache_data:
            cached_record = cache_data[cache_key].copy()
            cached_record["status"] = "Stale (Offline Cache)"
            return cached_record

        return {
            "city": clean_city,
            "country": "Unknown",
            "temperature": None,
            "windspeed": None,
            "status": "Unavailable (No Internet & No Cache)",
            "timestamp": "Never Synced",
        }
