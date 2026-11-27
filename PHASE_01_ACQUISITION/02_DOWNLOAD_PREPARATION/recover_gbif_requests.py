import json, re, getpass, requests
from pathlib import Path
from datetime import datetime, timezone

OUT = Path(__file__).resolve().parent
LOG = OUT / "GBIF_DOWNLOAD_RECOVERY_LOG.json"
API = "https://api.gbif.org/v1/occurrence/download/request"
SY_KEY = "0018211-261118162104854"

# Verify the already-created Syria request first; never resubmit it.
r = requests.get(f"https://api.gbif.org/v1/occurrence/download/{SY_KEY}", timeout=30)
r.raise_for_status()
syria = r.json()
if syria.get("key") != SY_KEY or syria.get("request", {}).get("predicate", {}).get("value") != "SY":
    raise SystemExit("Syria key verification failed; no new request submitted.")
print(f"Syria verified: {SY_KEY} | status={syria.get('status')} | records={syria.get('totalRecords')}")

# Do not create a second Jordan request if this recovery script already recorded one.
if LOG.exists():
    prior = json.loads(LOG.read_text(encoding="utf-8"))
    if prior.get("jordan", {}).get("download_key"):
        print("Jordan request key already recorded; refusing duplicate submission.")
        raise SystemExit(0)

username = input("GBIF username (not email): ").strip()
password = getpass.getpass("New GBIF password (hidden; entered locally only): ")
if not username or not password:
    raise SystemExit("Missing credentials; no Jordan request submitted.")

payload = {
    "sendNotification": True,
    "format": "DWCA",
    "predicate": {"type": "equals", "key": "COUNTRY", "value": "JO"}
}
resp = requests.post(API, json=payload, auth=(username, password),
                     headers={"User-Agent":"Biodiversity-Gaps-Syria-Jordan/0.3",
                              "Content-Type":"application/json"},
                     timeout=120)
print("Jordan submission HTTP:", resp.status_code)
if resp.status_code not in (200, 201):
    print("Jordan request not accepted. Response (first 500 chars):", resp.text[:500])
    raise SystemExit("Stopped. No automatic retry; credentials were not saved.")

body = resp.text.strip()
try:
    parsed = resp.json()
    key = parsed.get("key") if isinstance(parsed, dict) else None
except ValueError:
    parsed = None
    key = None
if not key:
    match = re.search(r"\\b\\d{7}-\\d{15}\\b", body)
    key = match.group(0) if match else (body if re.fullmatch(r"[0-9]{7}-[0-9]{15}", body) else None)
if not key:
    raise SystemExit("GBIF accepted response but no download key could be safely parsed. Preserve response manually; do not retry.")

record = {
    "verified_utc": datetime.now(timezone.utc).isoformat(),
    "syria": {"download_key": SY_KEY, "status": syria.get("status"),
              "total_records": syria.get("totalRecords"), "format": syria.get("request", {}).get("format")},
    "jordan": {"download_key": key, "http_status": resp.status_code,
               "response": parsed if parsed is not None else body}
}
LOG.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
print("Jordan submitted. Download key:", key)
print("Recovery log saved:", LOG)
print("Credentials were not saved.")
