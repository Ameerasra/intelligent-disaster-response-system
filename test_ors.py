
import os
import requests
from dotenv import load_dotenv

# Load API key from .env
load_dotenv()

api_key = os.getenv("ORS_API_KEY")

if not api_key:
    print("ERROR: ORS API key not found.")
    raise SystemExit

# OpenRouteService Directions API
url = "https://api.heigit.org/openrouteservice/v2/directions/driving-car"

headers = {
    "Authorization": api_key,
    "Content-Type": "application/json"
}

# Coordinates must be [longitude, latitude]
# Colombo -> Kandy
payload = {
    "coordinates": [
        [79.8612, 6.9271],
        [80.6337, 7.2906]
    ]
}

try:
    print("Connecting to OpenRouteService...")

    response = requests.post(
        url,
        json=payload,
        headers=headers,
        timeout=30
    )

    if response.status_code == 200:
        data = response.json()
        route = data["routes"][0]["summary"]

        distance_km = route["distance"] / 1000
        duration_minutes = route["duration"] / 60

        print("\nSUCCESS: ORS route retrieved!")
        print("--------------------------------")
        print(f"Distance: {distance_km:.2f} km")
        print(f"Estimated duration: {duration_minutes:.1f} minutes")
        print("--------------------------------")

    else:
        print("\nORS REQUEST FAILED")
        print("Status code:", response.status_code)
        print("Response:", response.text)

except requests.exceptions.RequestException as error:
    print("Connection error:", error)

except (KeyError, IndexError, ValueError) as error:
    print("Unexpected API response:", error)

