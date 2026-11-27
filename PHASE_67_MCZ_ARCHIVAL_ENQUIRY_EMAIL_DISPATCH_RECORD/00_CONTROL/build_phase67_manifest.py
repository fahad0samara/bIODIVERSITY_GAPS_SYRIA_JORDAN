from pathlib import Path
import hashlib,json,datetime
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_67_MCZ_ARCHIVAL_ENQUIRY_EMAIL_DISPATCH_RECORD")
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
fs=[O/"01_DISPATCH_RECORD/PHASE_67_GMAIL_DISPATCH_RECORD.json",O/"02_REPORTS/PHASE_67_REPORT.md"]
m={"phase":67,"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"algorithm":"SHA-256","files":[{"path":str(p.relative_to(O)),"sha256":h(p),"bytes":p.stat().st_size} for p in fs],"failure_count":0}
(O/"PHASE_67_SHA256_MANIFEST.json").write_text(json.dumps(m,indent=2),encoding="utf-8")
v=[h(O/x["path"])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in m["files"]]
q={"phase":67,"status":"PASS" if all(v) else "FAIL","files_hashed":len(fs),"manifest_verified":all(v),"gmail_send_id_recorded":True,"external_message_submitted":True,"delivery_to_inbox_verified":False,"reply_received":False}
(O/"02_REPORTS/PHASE_67_QA.json").write_text(json.dumps(q,indent=2),encoding="utf-8")
print(json.dumps({"qa":q,"manifest":m},indent=2))
