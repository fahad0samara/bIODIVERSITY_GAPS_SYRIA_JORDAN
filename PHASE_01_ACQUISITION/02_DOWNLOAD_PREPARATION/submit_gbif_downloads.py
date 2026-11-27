import json, requests, getpass
from pathlib import Path
from datetime import datetime, timezone

OUT = Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_01_ACQUISITION\02_DOWNLOAD_PREPARATION")
API = "https://api.gbif.org/v1/occurrence/download/request"
print("GBIF authenticated download submission — credentials are requested locally and never written to disk.")
username = input("GBIF username (not email): ").strip()
password = getpass.getpass("GBIF password (hidden): ")
if not username or not password:
    raise SystemExit("Username/password missing; no request submitted.")

session = requests.Session()
session.headers.update({"User-Agent":"Biodiversity-Gaps-Syria-Jordan/0.2","Content-Type":"application/json"})
results = {"submitted_utc":datetime.now(timezone.utc).isoformat(),"format":"DWCA","scope":"All taxa; all occurrence records (coordinate and non-coordinate records retained)","requests":[]}
for code,name in [("SY","Syria"),("JO","Jordan")]:
    payload = {
      "sendNotification": True,
      "format": "DWCA",
      "predicate": {
        "type":"equals",
        "key":"COUNTRY",
        "value":code
      }
    }
    response = session.post(API,json=payload,auth=(username,password),timeout=120)
    if response.status_code not in (200,201):
        results["requests"].append({"country":code,"name":name,"http_status":response.status_code,"error":response.text[:2000]})
        print(f"{name}: request failed HTTP {response.status_code}; stopping to avoid duplicate or ambiguous submissions.")
        break
    data=response.json()
    results["requests"].append({"country":code,"name":name,"http_status":response.status_code,"download_key":data.get("key"),"response":data})
    print(f"{name}: submitted; download key = {data.get('key')}")
(OUT/"GBIF_DOWNLOAD_REQUESTS.json").write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding="utf-8")
print("Request log saved. Credentials were not saved.")
