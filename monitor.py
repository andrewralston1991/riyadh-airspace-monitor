import os
import time
import requests

LAT = 24.7136
LON = 46.6753
RADIUS_NM = 60
NTFY_TOPIC = os.environ["NTFY_TOPIC"]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

ENDPOINTS = [
    f"https://api.adsb.lol/v2/point/{LAT}/{LON}/{RADIUS_NM}",
    f"https://opendata.adsb.fi/api/v2/lat/{LAT}/lon/{LON}/dist/{RADIUS_NM}",
    f"https://api.airplanes.live/v2/point/{LAT}/{LON}/{RADIUS_NM}",
]

def get_aircraft_count():
    last_error = None
    for url in ENDPOINTS:
        try:
            response = requests.get(url, headers=HEADERS, timeout=15)
            response.raise_for_status()
            data = response.json()
            count = len(data.get("ac", []))
            print(f"Success from {url.split('/')[2]}: {count} aircraft")
            return count
        except Exception as e:
            print(f"Skipping {url.split('/')[2]}: {e}")
            last_error = e
    raise last_error

def send_alert():
    requests.post(
        f"https://ntfy.sh/{NTFY_TOPIC}",
        data=f"0 aircraft detected within {RADIUS_NM} NM of Riyadh (confirmed twice).",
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
        print(f"First check: {count} aircraft within {RADIUS_NM} NM")
        if count == 0:
            time.sleep(20)
            second_count = get_aircraft_count()
            print(f"Second check: {second_count} aircraft within {RADIUS_NM} NM")
            if second_count == 0:
                send_alert()
                print("Alert sent.")
    except Exception as e:
        print(f"All API checks failed (not alerting): {e}")

if __name__ == "__main__":
    main()
