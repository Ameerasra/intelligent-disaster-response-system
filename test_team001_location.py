
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("ORS_API_KEY")

url = (
    "https://api.heigit.org/openrouteservice/"
    "v2/directions/driving-car"
)

headers = {
    "Authorization": api_key,
    "Content-Type": "application/json"
}

# TEAM001 candidate location -> Nuwara Eliya incident
payload = {
    "coordinates": [
        [80.7700, 6.9700],
        [80.7891, 6.9497]
    ]
}

response = requests.post(
    url,
    json=payload,
    headers=headers,
    timeout=30
)

print("Status:", response.status_code)

if response.status_code == 200:
    summary = response.json()["routes"][0]["summary"]

    print("ORS ROUTE SUCCESS!")
    print("Distance:", round(summary["distance"] / 1000, 2), "km")
    print("Duration:", round(summary["duration"] / 60, 2), "minutes")
else:
    print("ORS ROUTE FAILED")
    print(response.text[:1000])
