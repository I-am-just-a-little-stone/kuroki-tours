"""Resolve approximate destination coordinates with Photon.

Results are cached in tools/coordinates.json. Coordinates are deliberately
region-level rather than door-to-door; the interface says so.
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

from destinations_data import DESTINATIONS

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "tools" / "coordinates.json"
UA = "KurokiConcept/1.0 (portfolio project; hello@kurokitours.com)"
REGION_CENTRES = {
    "hokkaido": (43.2, 142.9),
    "tohoku": (38.9, 140.7),
    "kanto": (36.0, 139.7),
    "chubu": (36.2, 137.6),
    "kansai": (34.7, 135.5),
    "chugoku": (34.7, 132.5),
    "shikoku": (33.7, 133.5),
    "kyushu": (32.2, 130.7),
    "okinawa": (26.3, 127.8),
}


def safe(text: str) -> str:
    return text.encode("ascii", "backslashreplace").decode("ascii")


def fetch(query: str):
    url = (
        "https://photon.komoot.io/api/?q="
        + urllib.parse.quote(query)
        + "&limit=5&lang=en"
    )
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.load(response)


def main() -> None:
    cache = {}
    if CACHE.exists():
        cache = json.loads(CACHE.read_text(encoding="utf-8"))

    for name, region, query, _blurb, _image in DESTINATIONS:
        key = f"{region}:{name}"
        if key in cache and cache[key].get("source") != "fallback":
            continue
        search = query or f"{name}, Japan"
        result = None
        try:
            data = fetch(search)
            for feature in data.get("features", []):
                props = feature.get("properties", {})
                if props.get("countrycode") != "JP":
                    continue
                lng, lat = feature.get("geometry", {}).get("coordinates", [0, 0])
                if 24 <= lat <= 46 and 122 <= lng <= 146:
                    result = {
                        "lat": round(float(lat), 5),
                        "lng": round(float(lng), 5),
                        "label": props.get("name") or name,
                        "region": props.get("state") or "",
                        "source": "photon",
                        "query": search,
                    }
                    break
        except Exception as exc:  # noqa: BLE001
            print(safe(f"  error {name}: {exc}"))
        if result is None:
            lat, lng = REGION_CENTRES[region]
            result = {
                "lat": lat,
                "lng": lng,
                "label": name,
                "region": region,
                "source": "fallback",
                "query": search,
            }
            print(safe(f"  fallback {name}"))
        else:
            print(safe(f"  {name} -> {result['lat']},{result['lng']} ({result['label']})"))
        cache[key] = result
        CACHE.write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")
        time.sleep(0.36)

    fallbacks = [k for k, v in cache.items() if v.get("source") == "fallback"]
    print(f"\nDone. {len(cache)} cached; {len(fallbacks)} fallbacks.")
    for key in fallbacks:
        print("  FALLBACK", safe(key))


if __name__ == "__main__":
    main()
