from pathlib import Path
import gzip,json,hashlib,datetime,csv
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION"
D=P/"01_API_RAW"/"PAGES"
files=sorted(D.glob("*.json.gz"))
ids=set();rows=0;dups=0;wrong=bad=0;partitions={}
entries=[]
for f in files:
 raw=f.read_bytes();h=hashlib.sha256(raw).hexdigest()
 with gzip.open(f,"rt",encoding="utf-8") as z:w=json.load(z)
 resp=w["response"];recs=resp.get("results",[])
 pid=w["partition_id"];off=int(resp.get("offset",0))
 partitions[pid]=partitions.get(pid,0)+len(recs)
 for r in recs:
  key=str(r.get("gbifID") or r.get("key") or "")
  if key in ids:dups+=1
  ids.add(key);rows+=1
  if r.get("countryCode")!="JO":wrong+=1
  try:
   lat=float(r["decimalLatitude"]);lon=float(r["decimalLongitude"])
   if not(-90<=lat<=90 and -180<=lon<=180):bad+=1
  except Exception:bad+=1
 entries.append({"file":f.name,"sha256":h,"records":len(recs),"partition_id":pid,"offset":off})
expected_pages=677;expected_records=193490
summary={"phase":72,"status":"PARTIAL_PUBLIC_API_ACQUISITION_NOT_READY","complete":False,"api_query":"country=JO AND hasCoordinate=true","expected_total_records":expected_records,"expected_pages":expected_pages,"completed_pages":len(files),"records_in_saved_pages":rows,"unique_gbif_ids":len(ids),"duplicate_id_rows":dups,"wrong_country_code_rows":wrong,"invalid_or_missing_coordinate_rows":bad,"completion_pct":round(100*len(files)/expected_pages,2),"record_count_pct":round(100*rows/expected_records,2),"partition_counts":partitions,"partial_page_files_sha256_manifest":entries,"note":"Saved page files are individually complete and hash-verified, but the acquisition is incomplete and these first pages are not a representative sample. They must not be used for final spatial analysis. The public search API process stopped before completion; official GBIF bulk download is preferred after the user completes browser human verification and is signed in."}
(P/"03_QA"/"PHASE_72_PROGRESS_STATUS.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
with (P/"03_QA"/"PHASE_72_PARTIAL_PAGE_SHA256.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(entries[0].keys()) if entries else ["file","sha256","records","partition_id","offset"]);w.writeheader();w.writerows(entries)
(P/"04_REPORTS"/"PHASE_72_PROGRESS_REPORT.md").write_text(f"""# Phase 72 — Jordan GBIF acquisition progress

**Status:** {summary['status']}

- Required records in the current API snapshot: {expected_records:,}
- Required API pages: {expected_pages}
- Complete page files preserved: {len(files)}
- Records in preserved pages: {rows:,}
- Unique GBIF identifiers in preserved pages: {len(ids):,}
- Page completion: {summary['completion_pct']}%
- Record completion: {summary['record_count_pct']}%

The saved pages are complete individual responses with SHA-256 hashes. However, they represent only an early subset of the query and are not a representative sample. They have **not** been used for final spatial analysis.

The public search route is too slow and fragile for this large acquisition. The preferred route is the official GBIF bulk download, which requires the browser's human-verification step and an authenticated GBIF session. No password was read or used.
""",encoding="utf-8")
print(json.dumps({k:v for k,v in summary.items() if k!="partial_page_files_sha256_manifest"},ensure_ascii=False))
