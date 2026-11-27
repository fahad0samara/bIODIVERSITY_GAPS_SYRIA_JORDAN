import json, platform, sys, importlib.util
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT = Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT = ROOT / "00_PROJECT_FOUNDATION"
BASE = "https://api.gbif.org/v1/occurrence/search"
session = requests.Session()
session.headers.update({"User-Agent": "Biodiversity-Gaps-Syria-Jordan/0.1 (research data discovery)"})
results = {
    "retrieved_utc": datetime.now(timezone.utc).isoformat(),
    "api": BASE,
    "countries": {},
    "notes": [
        "Counts are live GBIF API search results, not a downloaded occurrence dataset.",
        "Country-filter totals and coordinate-filter totals are different measures.",
        "GBIF country filter is not a substitute for spatial point-in-polygon validation.",
        "Counts may change as GBIF records are added, corrected or removed."
    ]
}
for code, name in [("SY", "Syria"), ("JO", "Jordan")]:
    item = {"country_code": code, "country_name": name}
    for label, params in [
        ("all_records", {"country": code, "limit": 0}),
        ("records_with_coordinates", {"country": code, "hasCoordinate": "true", "limit": 0}),
        ("coordinate_records_with_basis_facets", {"country": code, "hasCoordinate": "true", "limit": 0, "facet": "basisOfRecord", "facetLimit": 30}),
    ]:
        try:
            response = session.get(BASE, params=params, timeout=60)
            response.raise_for_status()
            payload = response.json()
            item[label] = {"count": payload.get("count"), "http_status": response.status_code}
            if "facets" in payload:
                item[label]["facets"] = payload["facets"]
        except Exception as exc:
            item[label] = {"error": repr(exc)}
    results["countries"][code] = item

packages = ["pandas","geopandas","shapely","pyproj","rasterio","requests","matplotlib","scipy","fiona","pyogrio","folium"]
results["python_environment"] = {
    "python_version": sys.version,
    "platform": platform.platform(),
    "packages": {p: bool(importlib.util.find_spec(p)) for p in packages}
}
(OUT / "GBIF_LIVE_DISCOVERY.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
lines = [
    "# GBIF Live Data Discovery — 2026-11-26",
    "",
    f"Retrieved UTC: {results['retrieved_utc']}",
    "",
    "| Country | GBIF country-filter records | Records with coordinates |",
    "|---|---:|---:|"
]
for code, name in [("SY","Syria"),("JO","Jordan")]:
    x = results["countries"][code]
    lines.append(f"| {name} ({code}) | {x.get('all_records',{}).get('count','ERROR')} | {x.get('records_with_coordinates',{}).get('count','ERROR')} |")
lines += ["", "## Interpretation and limitations", ""]
lines += ["- These are live API counts, not a registered download and not unique individuals.",
          "- Coordinate availability does not establish coordinate accuracy or country correctness.",
          "- The GBIF country filter can include records whose coordinates need independent spatial validation.",
          "- Counts are time-sensitive and can change.",
          "- Review the JSON file for query responses, basis-of-record facets and package availability."]
(OUT / "DATA_AVAILABILITY_REPORT.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
print(json.dumps(results, indent=2, ensure_ascii=False))
