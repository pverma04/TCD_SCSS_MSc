import csv, json, ssl, sys, time
import urllib.error, urllib.parse, urllib.request
from datetime import date
from pathlib import Path

API = "https://archive-api.open-meteo.com/v1/archive"
START, END = "1950-01-01", "2025-12-31"
DAYS = (date.fromisoformat(END) - date.fromisoformat(START)).days + 1
HERE = Path(__file__).resolve().parent
CACHE = HERE / "city_data"

# name, country, continent, climate group, latitude, longitude
# Ordered so that a partial download is still a useful mix.
CITIES = [
    ("New York", "USA", "North America", "Humid subtropical", 40.71, -74.01),
    ("Tokyo", "Japan", "Asia", "Humid subtropical", 35.68, 139.69),
    ("London", "UK", "Europe", "Oceanic", 51.51, -0.13),
    ("Sao Paulo", "Brazil", "South America", "Humid subtropical", -23.55, -46.63),
    ("Cairo", "Egypt", "Africa", "Desert", 30.04, 31.24),
    ("Sydney", "Australia", "Oceania", "Humid subtropical", -33.87, 151.21),
    ("Los Angeles", "USA", "North America", "Mediterranean", 34.05, -118.24),
    ("Chicago", "USA", "North America", "Continental", 41.88, -87.63),
    ("Mexico City", "Mexico", "North America", "Highland", 19.43, -99.13),
    ("Moscow", "Russia", "Europe", "Continental", 55.76, 37.62),
    ("Delhi", "India", "Asia", "Humid subtropical", 28.61, 77.21),
    ("Johannesburg", "South Africa", "Africa", "Highland", -26.20, 28.05),
    ("Buenos Aires", "Argentina", "South America", "Humid subtropical", -34.60, -58.38),
    ("Jakarta", "Indonesia", "Asia", "Tropical", -6.21, 106.85),
    ("Madrid", "Spain", "Europe", "Mediterranean", 40.42, -3.70),
    ("Shanghai", "China", "Asia", "Humid subtropical", 31.23, 121.47),
    ("Ulaanbaatar", "Mongolia", "Asia", "Continental", 47.89, 106.91),
    ("Anchorage", "USA", "North America", "Subarctic", 61.22, -149.90),
    ("Riyadh", "Saudi Arabia", "Asia", "Desert", 24.71, 46.68),
    ("Lagos", "Nigeria", "Africa", "Tropical", 6.52, 3.38),
    ("Paris", "France", "Europe", "Oceanic", 48.86, 2.35),
    ("Seoul", "South Korea", "Asia", "Continental", 37.57, 126.98),
    ("Beijing", "China", "Asia", "Continental", 39.90, 116.41),
    ("Istanbul", "Turkey", "Europe", "Mediterranean", 41.01, 28.98),
    ("Santiago", "Chile", "South America", "Mediterranean", -33.45, -70.67),
    ("Toronto", "Canada", "North America", "Continental", 43.65, -79.38),
    ("Perth", "Australia", "Oceania", "Mediterranean", -31.95, 115.86),
    ("Casablanca", "Morocco", "Africa", "Mediterranean", 33.57, -7.59),
    ("Tehran", "Iran", "Asia", "Desert", 35.69, 51.39),
    ("Houston", "USA", "North America", "Humid subtropical", 29.76, -95.37),
    ("Dhaka", "Bangladesh", "Asia", "Tropical", 23.81, 90.41),
    ("Lima", "Peru", "South America", "Desert", -12.05, -77.04),
    ("Auckland", "New Zealand", "Oceania", "Oceanic", -36.85, 174.76),
    ("Guangzhou", "China", "Asia", "Humid subtropical", 23.13, 113.26),
    ("Kolkata", "India", "Asia", "Tropical", 22.57, 88.36),
    ("Nairobi", "Kenya", "Africa", "Highland", -1.29, 36.82),
    ("Bogota", "Colombia", "South America", "Highland", 4.71, -74.07),
    ("Manila", "Philippines", "Asia", "Tropical", 14.60, 120.98),
    ("Kinshasa", "DR Congo", "Africa", "Tropical", -4.44, 15.27),
    ("Dublin", "Ireland", "Europe", "Oceanic", 53.35, -6.26),
]


class DailyLimit(Exception):
    pass


def ssl_context():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


CTX = ssl_context()


def fetch(lat, lon):
    query = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon, "start_date": START, "end_date": END,
        "daily": "temperature_2m_mean", "timezone": "auto", "models": "era5"})
    errors = 0
    while True:
        try:
            with urllib.request.urlopen(f"{API}?{query}", timeout=180, context=CTX if API.startswith("https") else None) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if e.code == 429:
                text = body.lower()
                if "daily" in text or "tomorrow" in text or "monthly" in text:
                    raise DailyLimit(body)
                wait = 3660 - time.time() % 3600 if "hour" in text else 65
                print(f"\n    free limit reached, waiting {wait / 60:.0f} min ...", end=" ", flush=True)
                time.sleep(wait)
                continue
            if e.code < 500:
                raise SystemExit(f"\nThe site rejected the request ({e.code}): {body}")
            problem = f"HTTP {e.code}"
        except (OSError, ValueError) as e:
            if "CERTIFICATE_VERIFY_FAILED" in str(e):
                raise SystemExit("\nSecurity certificate problem. Run: python3 -m pip install certifi\nThen run this script again.")
            problem = str(e)
        errors += 1
        if errors == 5:
            raise SystemExit(f"\nStopped after 5 failed tries ({problem}). Check your connection and re-run.")
        time.sleep(5 * errors)


def check(data):
    """Return (dates, temps), or stop if the series is incomplete."""
    days, temps = data["daily"]["time"], data["daily"]["temperature_2m_mean"]
    missing = sum(t is None for t in temps)
    if len(days) != DAYS or len(temps) != DAYS or missing:
        raise SystemExit(f"\nIncomplete data: {len(days)} of {DAYS} days, {missing} missing values.")
    return days, temps


def combine():
    done = [c for c in CITIES if (CACHE / f"{c[0]}.json").exists()]
    if not done:
        return 0
    series, dates = [], None
    with open(HERE / "cities.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow("city country continent climate lat lon grid_lat grid_lon elevation".split())
        for c in done:
            data = json.loads((CACHE / f"{c[0]}.json").read_text())
            dates, temps = check(data)
            series.append(temps)
            w.writerow([*c, data["latitude"], data["longitude"], data.get("elevation")])
    with open(HERE / "city_temperatures.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date"] + [c[0] for c in done])
        w.writerows(zip(dates, *series))
    return len(done)


def main():
    CACHE.mkdir(exist_ok=True)
    note = ""
    try:
        for i, (name, *_, lat, lon) in enumerate(CITIES, 1):
            path = CACHE / f"{name}.json"
            if path.exists():
                continue
            print(f"[{i}/{len(CITIES)}] {name} ...", end=" ", flush=True)
            data = fetch(lat, lon)
            check(data)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(data))
            tmp.replace(path)
            print("ok")
            time.sleep(2)
    except DailyLimit:
        note = "Today's free limit is used up. Run the script again tomorrow to continue."
    except KeyboardInterrupt:
        note = "Stopped. Run the script again to continue."
    finally:
        n = combine()
        print(f"\n{n} of {len(CITIES)} cities saved in city_temperatures.csv and cities.csv")
        if note:
            print(note)


if __name__ == "__main__":
    main()