import os
import time
import requests

# Bounding box roughly 60 NM (~111 km) around Riyadh (24.7136, 46.6753)
# Format: north,south,west,east
BOUNDS = "25.7136,23.7136,45.5753,47.7753"

FR24_API_KEY = os.environ["FR24APIKEY2026"]
NTFY_TOPIC = os.environ["NTFY_TOPIC"]

def get_aircraft_count():
    url = "https://fr24api.flightradar24.com/api/live/flight-positions/light"
    headers = {
        "Accept": "application/json",
        "Accept-Version": "v1",
        "Authorization": f"Bearer {FR24_API_KEY}"
    }
    params = {
        "bounds": BOUNDS,
        "limit": 1  # Caps cost at 6 credits per check
    }
    response = requests.get(url, headers=headers, params=params, timeout=15)
    response.raise_for_status()
    data = response.json().get("data", [])
    return len(data)

def send_alert():
    requests.post(
        f"https://ntfy.sh/{NTFY_TOPIC}",
        data="0 aircraft detected within 60 NM of Riyadh on Flightradar24 (confirmed twice).",
        headers={
            "Title": "Riyadh Airspace Alert",
            "Priority": "urgent",
            "Tags": "warning,airplane"
        },
        timeout=15
    )

def main():
    try:
        count = get_aircraft_count()
        print(f"First check: {'1+ aircraft' if count > 0 else '0 aircraft'} in Riyadh bounds")
        if count == 0:
            time.sleep(20)
            second_count = get_aircraft_count()
            print(f"Second check: {'1+ aircraft' if second_count > 0 else '0 aircraft'} in Riyadh bounds")
            if second_count == 0:
                send_alert()
                print("Alert sent.")
    except Exception as e:
        print(f"FR24 API check failed (not alerting): {e}")

if __name__ == "__main__":
    main()
