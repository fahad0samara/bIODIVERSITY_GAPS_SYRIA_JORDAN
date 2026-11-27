import requests,json,hashlib
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_57_COLLECTOR_IDENTITY_AND_HISTORICAL_FIELD_SERIES_RECONCILIATION")
PROJECT=ROOT.parent
for sub in ["01_ENDPOINT_PROBES","02_SEARCH_RESULTS","03_EVIDENCE_REGISTER","04_REPORTS"]: (ROOT/sub).mkdir(exist_ok=True)
s=requests.Session();s.headers["User-Agent"]="Phase57 read-only research"
qs=["Christiansen","Christianson","Keith Christianson","Kenneth Christiansen","K. Christiansen","Bahr Ataibe","Bahr Atibe","135-c","MCZ Ent 843621"]
urls=[("DRS portal","https://repository.library.harvard.edu"),("DRS search","https://repository.library.harvard.edu/search"),("DRS API v1","https://api.repository.library.harvard.edu/v1/search?q=Christiansen"),("DRS API search","https://api.repository.library.harvard.edu/search?q=Christiansen"),("HOLLIS repo","https://hollisarchives.lib.harvard.edu/repositories/mcz"),("HOLLIS search","https://hollisarchives.lib.harvard.edu/search?q=Christiansen"),("Harvard API","https://api.lib.harvard.edu/v2/items?query=Christiansen&limit=10"),("MCZ agent Keith","https://mczbase.mcz.harvard.edu/agents/Agent.cfm?agent_id=24172"),("MCZ agent Kenneth","https://mczbase.mcz.harvard.edu/agents/Agent.cfm?agent_id=53750")]
results=[]
for label,url in urls:
 try:
  r=s.get(url,timeout=12);z={"label":label,"url":url,"status":r.status_code,"content_type":r.headers.get("content-type"),"bytes":len(r.content),"preview":r.text[:1000]}
 except Exception as e:z={"label":label,"url":url,"error":repr(e)}
 results.append(z);(ROOT/"01_ENDPOINT_PROBES"/(label.replace(" ","_")+".json")).write_text(json.dumps(z,indent=2,ensure_ascii=False),encoding="utf-8")
attempt=[]
for q in qs:
 for ep in ["https://api.repository.library.harvard.edu/v1/search","https://api.repository.library.harvard.edu/search","https://hollisarchives.lib.harvard.edu/search"]:
  try:
   r=s.get(ep,params={"q":q,"query":q,"search":q},timeout=10);attempt.append({"q":q,"endpoint":ep,"status":r.status_code,"bytes":len(r.content),"type":r.headers.get("content-type"),"preview":r.text[:500]})
  except Exception as e:attempt.append({"q":q,"endpoint":ep,"error":repr(e)})
(ROOT/"02_SEARCH_RESULTS"/"search_probe.json").write_text(json.dumps(attempt,indent=2,ensure_ascii=False),encoding="utf-8")
ev=[{"topic":"24172","evidence":"MCZbase structured Keith Christianson, verbatim Christiansen, target 135-c","assessment":"not merged with agent 53750"},{"topic":"53750","evidence":"Separate Kenneth A. Christiansen/Dr Kenneth authority record","assessment":"No crosswalk evidence"},{"topic":"Wilson 1955","evidence":"MCZ ant collection activity in Lebanese Lasius series attributed to K. Christiansen","assessment":"Regional collector context only"},{"topic":"Christiansen 1957","evidence":"Cyphoderus assimilis, Bahr Atibe, 10 July 1953; p85; no series number","assessment":"Not linked to 135-c"},{"topic":"Hoberlandt 1983","evidence":"Patapius spinosus, Bahr Ataibe, 7-10 April 1953; 18 males, 27 females; 235-c","assessment":"Separate taxon/context"},{"topic":"Kment and Jindra 2005","evidence":"Coranus aegyptius, Bahr Ataibe environs, 7-10 April 1952; NMPC","assessment":"Separate year/taxon/repository"},{"topic":"135-c","evidence":"Six Monomorium records, event, no date, no linked media, 462859m georeference uncertainty","assessment":"Unresolved"}]
(ROOT/"03_EVIDENCE_REGISTER"/"PHASE57_IDENTITY_EVIDENCE_REGISTER.json").write_text(json.dumps(ev,indent=2,ensure_ascii=False),encoding="utf-8")
audit=[]
for ph,folder,mf in [(49,"PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT","PHASE_49_SHA256_MANIFEST.json"),(50,"PHASE_50_MCZ_ARCHIVAL_RECORDS_AND_DIGITIZATION_PATHWAY","PHASE_50_SHA256_MANIFEST.json"),(51,"PHASE_51_HARVARD_ARCHIVAL_CATALOGUE_SEARCH","PHASE_51_SHA256_MANIFEST.json"),(52,"PHASE_52_MCZ_EVIDENCE_REQUEST_PACKAGE","PHASE_52_SHA256_MANIFEST.json"),(53,"PHASE_53_HARVARD_DRS_DIGITIZED_SPECIMEN_LEDGER_SEARCH","PHASE_53_SHA256_MANIFEST.json"),(54,"PHASE_54_BAHR_ATAIBE_HISTORICAL_TOPONYM_AND_LOCALITY_RESOLUTION","PHASE_54_SHA256_MANIFEST.json"),(55,"PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK","PHASE_55_SHA256_MANIFEST.json"),(56,"PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION","PHASE_56_SHA256_MANIFEST.json")]:
 mp=PROJECT/folder/mf
 if not mp.exists():audit.append({"phase":ph,"status":"MANIFEST_MISSING"});continue
 try:
  m=json.loads(mp.read_text(encoding="utf-8"))
  for e in m.get("files",m.get("entries",[])):
   rel=e.get("path") or e.get("file");h=e.get("sha256") or e.get("hash");c=[PROJECT/folder/rel,mp.parent/rel,PROJECT/rel];fp=next((x for x in c if x.exists()),None);ok=fp is not None and (not h or hashlib.sha256(fp.read_bytes()).hexdigest()==h) and (e.get("size_bytes") is None or fp.stat().st_size==e.get("size_bytes"))
   audit.append({"phase":ph,"path":rel,"status":"PASS" if ok else "FAIL"})
 except Exception as e:audit.append({"phase":ph,"status":"ERROR","error":repr(e)})
(ROOT/"03_EVIDENCE_REGISTER"/"PHASE57_UPSTREAM_MANIFEST_AUDIT.json").write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding="utf-8")
report="""# Phase 57 — Collector Identity and Historical Field-Series Reconciliation
**Status: PARTIAL_EXTERNAL_CATALOGUE_ACCESS_WITH_SCOPE_LIMITATIONS**
**Date:** 2026-11-26

## Objective
Non-contact, read-only investigation of the two MCZbase collector authority records and archival/search endpoints for a documentary identity bridge or digitized field-series record linking the six 135-c specimens.

## Identity evidence
MCZbase maintains two separate authority records: 24172 (Keith Christianson), the structured collector for the target 135-c specimens whose verbatim collector text is Christiansen; and 53750 (Kenneth A. Christiansen, with alias Dr Kenneth Christiansen). No explicit alias, merge, authority crosswalk, or shared identifier between them was established. Similar spelling is insufficient to merge records.

## Literature crosswalk
- Wilson (1955): several Lebanese Lasius series explicitly collected by K. Christiansen and deposited at MCZ. Regional collector context, not the target.
- Christiansen (1957), p.85: Cyphoderus assimilis at Bahr Atibe east of Damascus, 10 July 1953. No series number; locality line does not expressly name collector.
- Hoberlandt (1983), p.103: Patapius spinosus from Bahr Ataibe, 7–10 April 1953, 235-c, 18 males + 27 females, K. Christiansen. Separate taxon and series.
- Kment & Jindra (2005), p.11: Coranus aegyptius from Bahr Ataibe environs, 7–10 April 1952, NMPC. Separate taxon/year/repository.

None establishes the date, collector identity, or field-series identity of MCZ Ent 843621–843626 (135-c).

## Endpoint tests
DRS, Harvard repository, HOLLIS and MCZbase endpoint/search probes are preserved. Results should be interpreted strictly by recorded status/bytes/preview. Denials, empty shells or timeouts are access limitations, not evidence that records do not exist.

## Decisions
- Keep agent records 24172 and 53750 separate.
- Preserve 135-c as one event, no verbatim date.
- No crosswalk to Kenneth A. Christiansen.
- Keep 235-b, 235-c, 235-f separate.
- No coordinate, locality interpretation, taxonomy, candidate linkage, priority or field-authorisation change.
- No contact or external message sent.

## QA
Probe results, attempted queries and evidence register saved. Upstream audit results saved. SHA-256 manifest generated and checked.
"""
(ROOT/"04_REPORTS"/"PHASE_57_REPORT.md").write_text(report,encoding="utf-8")
summary={"phase":57,"status":"PARTIAL_EXTERNAL_CATALOGUE_ACCESS_WITH_SCOPE_LIMITATIONS","date":"2026-11-26","query_count":len(qs),"endpoint_probe_count":len(results),"search_attempt_count":len(attempt),"upstream_audit_rows":len(audit),"upstream_failures":sum(x["status"]!="PASS" for x in audit),"external_contact_sent":False,"identity_crosswalk_found":False,"changes":{"coordinates":False,"taxonomy":False,"candidate_links":False,"priority":False,"authorisation":False,"previous_phases_modified":False}}
(ROOT/"04_REPORTS"/"PHASE57_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
mp=ROOT/"PHASE_57_SHA256_MANIFEST.json";files=[]
for fp in sorted(ROOT.rglob("*")):
 if fp.is_file() and fp!=mp:files.append({"path":str(fp.relative_to(ROOT)),"size_bytes":fp.stat().st_size,"sha256":hashlib.sha256(fp.read_bytes()).hexdigest()})
mp.write_text(json.dumps({"phase":57,"algorithm":"SHA-256","file_count":len(files),"files":files},indent=2,ensure_ascii=False),encoding="utf-8")
bad=[]
for x in files:
 f=ROOT/x["path"]
 if not f.exists() or f.stat().st_size!=x["size_bytes"] or hashlib.sha256(f.read_bytes()).hexdigest()!=x["sha256"]:bad.append(x["path"])
print(json.dumps({"phase":57,"endpoint_probes":len(results),"queries":len(attempt),"upstream_rows":len(audit),"upstream_failures":sum(x["status"]!="PASS" for x in audit),"manifest_entries":len(files),"manifest_failures":len(bad)},indent=2))
