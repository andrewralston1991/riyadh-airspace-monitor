import os
import time
import requests

LAT = 24.7136
LON = 46.6753
RADIUS_NM = 60
NTFY_TOPIC = os.environ["NTFY_TOPIC"]

def get_aircraft_count():
    url = f"https://api.airplanes.live/v2/point/{LAT}/{LON}/{RADIUS_NM}"
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    return len(response.json().get("ac", []))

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
        print(f"API check failed (not alerting): {e}")

if __name__ == "__main__":
    main()
