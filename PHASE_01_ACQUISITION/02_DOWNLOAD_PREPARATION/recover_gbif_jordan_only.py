import json
import getpass
import requests
from pathlib import Path
from datetime import datetime, timezone

BASE = Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_01_ACQUISITION\02_DOWNLOAD_PREPARATION")
LOG = BASE / "GBIF_RECOVERY_LOG.json"
API = "https://api.gbif.org/v1/occurrence/download/request"
SYRIA_KEY = "0018211-261118162104854"

def read_log():
    if LOG.exists():
        try:
            return json.loads(LOG.read_text(encoding="utf-8"))
        except Exception:
            raise SystemExit("Recovery log exists but is not valid JSON; stopping without overwrite.")
    return {"created_utc": datetime.now(timezone.utc).isoformat(), "format": "DWCA", "requests": []}

def save(data):
    LOG.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

def main():
    data = read_log()
    if any(x.get("country") == "JO" and x.get("download_key") for x in data["requests"]):
        raise SystemExit("A Jordan download key is already recorded. No new request submitted.")

    # Verify the already-created Syria request; never resubmit it.
    s = requests.get(f"https://api.gbif.org/v1/occurrence/download/{SYRIA_KEY}", timeout=30)
    print(f"Syria verification HTTP: {s.status_code}")
    if s.ok:
        sj = s.json()
        print(f"Syria status: {sj.get('status')}; records: {sj.get('totalRecords')}; key: {SYRIA_KEY}")
        if not any(x.get("country") == "SY" for x in data["requests"]):
            data["requests"].append({
                "country": "SY", "name": "Syria", "download_key": SYRIA_KEY,
                "status": sj.get("status"), "total_records": sj.get("totalRecords"),
                "verification_http": s.status_code,
                "verified_utc": datetime.now(timezone.utc).isoformat()
            })
            save(data)
    else:
        print("Could not verify Syria request; continuing only with the separate Jordan request.")

    print("Jordan-only GBIF DWCA submission. Credentials are requested locally and never saved.")
    username = input("GBIF username (not email): ").strip()
    password = getpass.getpass("New GBIF password (hidden): ")
    if not username or not password:
        raise SystemExit("Missing credentials; no Jordan request submitted.")

    payload = {
        "sendNotification": True,
        "format": "DWCA",
        "predicate": {"type": "equals", "key": "COUNTRY", "value": "JO"}
    }
    response = requests.post(
        API, json=payload, auth=(username, password), timeout=120,
        headers={"User-Agent": "Biodiversity-Gaps-Syria-Jordan/0.3",
                 "Content-Type": "application/json"}
    )
    print(f"Jordan submission HTTP: {response.status_code}")
    body = response.text.strip()
    if response.status_code not in (200, 201):
        data["requests"].append({
            "country": "JO", "name": "Jordan", "http_status": response.status_code,
            "error_excerpt": body[:1000],
            "attempted_utc": datetime.now(timezone.utc).isoformat()
        })
        save(data)
        raise SystemExit("Jordan request was not accepted. See recovery log; credentials were not saved.")

    # GBIF download-request endpoint returns the download key as plain text.
    key = body.strip().strip('"')
    if not key or len(key) < 10:
        raise SystemExit("Unexpected success response format; key not recorded. Inspect response safely.")
    data["requests"].append({
        "country": "JO", "name": "Jordan", "http_status": response.status_code,
        "download_key": key, "status": "SUBMITTED",
        "submitted_utc": datetime.now(timezone.utc).isoformat()
    })
    save(data)
    print(f"Jordan submitted successfully. Download key: {key}")
    print("Recovery log saved. Credentials were not saved.")

if __name__ == "__main__":
    main()
