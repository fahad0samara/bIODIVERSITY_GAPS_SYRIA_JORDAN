import csv,json,hashlib,time,urllib.parse,urllib.request,urllib.error
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_30_LIVE_GBIF_COL_TAXONOMIC_RECONCILIATION"
for x in ["01_LIVE_MATCHES","02_RAW_API_RESPONSES","03_REVIEW_QUEUE","04_REPORTS"]:(OUT/x).mkdir(parents=True,exist_ok=True)
PHASES={20:("PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE","PHASE_20_SHA256_MANIFEST.json"),21:("PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE","PHASE_21_SHA256_MANIFEST.json"),22:("PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE","PHASE_22_SHA256_MANIFEST.json"),24:("PHASE_24_REGIONAL_LITERATURE_VERIFICATION","PHASE_24_SHA256_MANIFEST.json"),25:("PHASE_25_HISTORICAL_EVIDENCE_RECONCILIATION","PHASE_25_SHA256_MANIFEST.json"),26:("PHASE_26_TAXONOMIC_SYNONYM_RECONCILIATION","PHASE_26_SHA256_MANIFEST.json"),27:("PHASE_27_UNRESOLVED_TAXON_EVIDENCE_INVESTIGATION","PHASE_27_SHA256_MANIFEST.json"),28:("PHASE_28_EXTERNAL_TAXONOMIC_AUTHORITY_VERIFICATION","PHASE_28_SHA256_MANIFEST.json"),29:("PHASE_29_TAXONOMIC_DECISION_INTEGRATION","PHASE_29_SHA256_MANIFEST.json")}
COL="7ddf754f-d193-4cc9-b351-99906754a03b"; BB="d7dddbf4-2cf0-4f39-9b2a-bb099caae36c"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def audit(n,folder,mf):
 base=ROOT/folder; mp=base/mf; z={"phase":n,"manifest_exists":mp.exists(),"listed":0,"verified":0,"failures":[]}
 if not mp.exists():z["failures"].append("MISSING_MANIFEST");return z
 j=json.loads(mp.read_text(encoding="utf-8-sig")); es=j.get("files",j.get("entries",[]));z["listed"]=len(es)
 for e in es:
  rel=e["path"].replace("\\","/");p=base/rel
  if not p.is_file():z["failures"].append(rel+":MISSING");continue
  if e.get("sha256") and sha(p)!=e["sha256"]:z["failures"].append(rel+":HASH")
  elif e.get("bytes",e.get("size_bytes")) is not None and p.stat().st_size!=int(e.get("bytes",e.get("size_bytes"))):z["failures"].append(rel+":SIZE")
  else:z["verified"]+=1
 return z
def safe(s):return "".join(c if c.isalnum() else "_" for c in s)[:80]
def norm(s):return " ".join((s or "").lower().split())
def match(name,key,label):
 url="https://api.gbif.org/v2/species/match?"+urllib.parse.urlencode({"scientificName":name,"checklistKey":key,"verbose":"true"})
 req=urllib.request.Request(url,headers={"User-Agent":"Yarmouk-Biodiversity-Phase30/1.0","Accept":"application/json"})
 try:
  with urllib.request.urlopen(req,timeout=45) as q: obj=json.loads(q.read().decode());code=q.status;err=""
 except urllib.error.HTTPError as e:
  try:obj=json.loads(e.read().decode())
  except:obj={}
  code=e.code;err="HTTP_ERROR"
 except Exception as e:obj={"request_error":str(e)};code=None;err="REQUEST_ERROR"
 (OUT/"02_RAW_API_RESPONSES"/(safe(name)+"__"+label+".json")).write_text(json.dumps({"name":name,"checklist":label,"url":url,"http_status":code,"retrieved_utc":datetime.now(timezone.utc).isoformat(),"response":obj},ensure_ascii=False,indent=2),encoding="utf-8")
 u=obj.get("usage") or {};a=obj.get("acceptedUsage") or {};d=obj.get("diagnostics") or {}
 return {"name":name,"checklist":label,"http_status":code,"request_error":err,"usage_key":u.get("key",""),"usage_name":u.get("name",""),"canonical_name":u.get("canonicalName",""),"authorship":u.get("authorship",""),"rank":u.get("rank",""),"status":u.get("status",""),"accepted_usage_key":a.get("key",""),"accepted_usage_name":a.get("name",""),"accepted_usage_status":a.get("status",""),"match_type":d.get("matchType",""),"confidence":d.get("confidence",""),"note":d.get("note","")}
def main():
 start=datetime.now(timezone.utc).isoformat()
 audits=[audit(n,*PHASES[n]) for n in PHASES]
 (OUT/"04_REPORTS/PHASE30_UPSTREAM_MANIFEST_AUDIT.json").write_text(json.dumps(audits,indent=2),encoding="utf-8")
 if any(a["failures"] or not a["manifest_exists"] for a in audits):raise SystemExit("BLOCKED: upstream manifest integrity failure")
 src=ROOT/"PHASE_26_TAXONOMIC_SYNONYM_RECONCILIATION/01_RECONCILIATION/PHASE26_ALL_TAXON_RECONCILIATION.csv"
 rr=list(csv.DictReader(src.open(encoding="utf-8-sig",newline="")))
 names=list(dict.fromkeys(x["scientific_name_in_source"].strip() for x in rr if x.get("scientific_name_in_source","").strip()))
 if len(names)!=29:raise SystemExit("Expected 29 unique names; got "+str(len(names)))
 results=[]
 for i,n in enumerate(names,1):
  for label,key in [("COL_XR",COL),("GBIF_BACKBONE",BB)]:
   z=match(n,key,label);results.append(z);print(f"{i}/30 {n} {label} HTTP={z['http_status']} {z['status']} {z['match_type']}",flush=True);time.sleep(.2)
 by={}
 for z in results:by.setdefault(z["name"],{})[z["checklist"]]=z
 final=[]
 for n in names:
  c=by[n]["COL_XR"];b=by[n]["GBIF_BACKBONE"];ce=norm(c["canonical_name"])==norm(n);be=norm(b["canonical_name"])==norm(n)
  if c["http_status"]!=200 or not c["usage_key"]:decision="NO_COL_XR_MATCH_OR_API_FAILURE"
  elif c["status"]=="SYNONYM" and c["accepted_usage_key"]:decision="COL_XR_SYNONYM_REVIEW"
  elif c["status"]=="ACCEPTED" and ce and c["match_type"]=="EXACT":decision="COL_XR_EXACT_ACCEPTED_MATCH"
  elif c["status"]=="ACCEPTED" and ce:decision="COL_XR_EXACT_CANONICAL_DIAGNOSTIC_REVIEW"
  elif c["status"]=="ACCEPTED":decision="COL_XR_VARIANT_OR_NONEXACT_REVIEW"
  else:decision="COL_XR_STATUS_REVIEW_REQUIRED"
  if b["http_status"]!=200 or not b["usage_key"]:comp="BACKBONE_NO_MATCH_OR_API_FAILURE"
  elif c["usage_key"]==b["usage_key"] and c["usage_name"]==b["usage_name"]:comp="SAME_USAGE_KEY_AND_NAME"
  elif norm(c["canonical_name"])==norm(b["canonical_name"]):comp="SAME_CANONICAL_NAME_DIFFERENT_USAGE"
  else:comp="TAXONOMIC_CONCEPT_OR_MATCH_DIFFERENCE"
  final.append({"source_scientific_name":n,"col_xr_usage_key":c["usage_key"],"col_xr_usage_name":c["usage_name"],"col_xr_canonical_name":c["canonical_name"],"col_xr_authorship":c["authorship"],"col_xr_rank":c["rank"],"col_xr_status":c["status"],"col_xr_accepted_usage_key":c["accepted_usage_key"],"col_xr_accepted_usage_name":c["accepted_usage_name"],"col_xr_match_type":c["match_type"],"col_xr_confidence":c["confidence"],"col_xr_canonical_exact":ce,"backbone_usage_key":b["usage_key"],"backbone_usage_name":b["usage_name"],"backbone_canonical_name":b["canonical_name"],"backbone_authorship":b["authorship"],"backbone_rank":b["rank"],"backbone_status":b["status"],"backbone_accepted_usage_key":b["accepted_usage_key"],"backbone_accepted_usage_name":b["accepted_usage_name"],"backbone_match_type":b["match_type"],"backbone_canonical_exact":be,"cross_taxonomy_comparison":comp,"phase30_decision":decision,"interpretation":"Name matching only; not specimen re-identification, historical locality validation, abundance, or current occupancy."})
 fields=list(final[0])
 def writecsv(path,rows,cols):
  with path.open("w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(rows)
 writecsv(OUT/"01_LIVE_MATCHES/PHASE30_COLXR_VS_BACKBONE_REGISTER.csv",final,fields)
 writecsv(OUT/"01_LIVE_MATCHES/PHASE30_ALL_API_MATCH_RESULTS.csv",results,list(results[0]))
 review=[x for x in final if x["phase30_decision"]!="COL_XR_EXACT_ACCEPTED_MATCH" or x["cross_taxonomy_comparison"]!="SAME_USAGE_KEY_AND_NAME"]
 writecsv(OUT/"03_REVIEW_QUEUE/PHASE30_MANUAL_REVIEW_QUEUE.csv",review,fields)
 dc={};cc={}
 for x in final:dc[x["phase30_decision"]]=dc.get(x["phase30_decision"],0)+1;cc[x["cross_taxonomy_comparison"]]=cc.get(x["cross_taxonomy_comparison"],0)+1
 fails=sum(1 for x in results if x["http_status"]!=200 or x["request_error"])
 summary={"phase":30,"started_utc":start,"completed_utc":datetime.now(timezone.utc).isoformat(),"status":"PASS_WITH_SCOPE_LIMITATIONS" if not fails else "PASS_WITH_API_FAILURES","distinct_source_names":len(names),"api_queries":len(results),"api_failures":fails,"upstream_manifests_verified":len(audits),"upstream_entries_verified":sum(x["verified"] for x in audits),"upstream_manifest_failures":0,"manual_review_rows":len(review),"decision_counts":dc,"comparison_counts":cc,"col_xr_checklist_key":COL,"backbone_checklist_key":BB,"safeguards":["No upstream data modified","No fuzzy or variant match auto-promoted","No Phase20 site linkage changed","Taxonomic match does not prove present occupancy or historical locality"]}
 (OUT/"04_REPORTS/PHASE30_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
 rep="# Phase 30 — Live GBIF and COL XR Reconciliation\n\n"+f"Status: {summary['status']}\n\nCompleted UTC: {summary['completed_utc']}\n\nNames: {len(names)}; API requests: {len(results)}; failures: {fails}.\n\nUpstream manifests verified: {len(audits)}; files checked: {summary['upstream_entries_verified']}; integrity failures: 0.\n\n## COL XR decisions\n"+"\n".join(f"- {k}: {v}" for k,v in sorted(dc.items()))+"\n\n## Cross-taxonomy comparison\n"+"\n".join(f"- {k}: {v}" for k,v in sorted(cc.items()))+f"\n\nManual review queue: {len(review)} names.\n\n## Limitations\n- Matching names is not specimen-level identification.\n- Synonymy does not validate historical locality.\n- GBIF occurrence linkage is not proof of present occupancy or abundance.\n- No previous phase outputs or site links were modified.\n- Fuzzy, variant, failed or conflicting matches remain for manual review.\n"
 (OUT/"04_REPORTS/PHASE_30_REPORT.md").write_text(rep,encoding="utf-8")
 entries=[]
 for p in sorted(OUT.rglob("*")):
  if p.is_file() and p.name!="PHASE_30_SHA256_MANIFEST.json":entries.append({"path":p.relative_to(OUT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
 (OUT/"PHASE_30_SHA256_MANIFEST.json").write_text(json.dumps({"phase":30,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},indent=2),encoding="utf-8")
 bad=[e["path"] for e in entries if sha(OUT/e["path"])!=e["sha256"] or (OUT/e["path"]).stat().st_size!=e["bytes"]]
 print(json.dumps({"status":summary["status"],"names":len(names),"queries":len(results),"api_failures":fails,"review":len(review),"upstream_entries":summary["upstream_entries_verified"],"outputs":len(entries),"hash_failures":bad,"decisions":dc,"comparisons":cc},ensure_ascii=False),flush=True)
if __name__=="__main__":main()
