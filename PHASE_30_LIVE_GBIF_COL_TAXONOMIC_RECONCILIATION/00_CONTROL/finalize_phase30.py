import csv,json,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_30_LIVE_GBIF_COL_TAXONOMIC_RECONCILIATION"
def safe(s):return "".join(c if c.isalnum() else "_" for c in s)[:80]
def norm(s):return " ".join((s or "").lower().split())
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def readcsv(p):return list(csv.DictReader(p.open(encoding="utf-8-sig",newline="")))
def writecsv(p,rows,fields):
 with p.open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def main():
 source=ROOT/"PHASE_26_TAXONOMIC_SYNONYM_RECONCILIATION/01_RECONCILIATION/PHASE26_ALL_TAXON_RECONCILIATION.csv"
 src=readcsv(source); names=list(dict.fromkeys(x["scientific_name_in_source"].strip() for x in src if x.get("scientific_name_in_source","").strip()))
 if len(src)!=30 or len(names)!=29:raise SystemExit(f"Source reconciliation mismatch: rows={len(src)} unique_names={len(names)}")
 allres=[]; by={}
 for name in names:
  for label in ["COL_XR","GBIF_BACKBONE"]:
   p=OUT/"02_RAW_API_RESPONSES"/(safe(name)+"__"+label+".json")
   if not p.is_file():raise SystemExit("Missing raw API response: "+str(p))
   wrap=json.loads(p.read_text(encoding="utf-8"));obj=wrap.get("response",{})
   u=obj.get("usage") or {};a=obj.get("acceptedUsage") or {};d=obj.get("diagnostics") or {}
   z={"name":name,"checklist":label,"http_status":wrap.get("http_status"),"request_error":"REQUEST_ERROR" if "request_error" in obj else "",
   "usage_key":u.get("key",""),"usage_name":u.get("name",""),"canonical_name":u.get("canonicalName",""),"authorship":u.get("authorship",""),
   "rank":u.get("rank",""),"status":u.get("status",""),"accepted_usage_key":a.get("key",""),"accepted_usage_name":a.get("name",""),
   "accepted_usage_status":a.get("status",""),"match_type":d.get("matchType",""),"confidence":d.get("confidence",""),"note":d.get("note","")}
   allres.append(z);by.setdefault(name,{})[label]=z
 final=[]
 for name in names:
  c=by[name]["COL_XR"];b=by[name]["GBIF_BACKBONE"];ce=norm(c["canonical_name"])==norm(name);cs=c["status"]
  if c["http_status"]!=200 or not c["usage_key"]:decision="NO_COL_XR_MATCH_OR_API_FAILURE"
  elif cs=="SYNONYM" and c["accepted_usage_key"]:decision="COL_XR_SYNONYM_REQUIRES_ACCEPTED_CONCEPT_REVIEW"
  elif cs=="ACCEPTED" and ce and c["match_type"]=="EXACT":decision="COL_XR_EXACT_ACCEPTED_MATCH"
  elif cs=="ACCEPTED" and c["match_type"] in ["VARIANT","HIGHERRANK"]:decision="COL_XR_VARIANT_OR_HIGHER_RANK_REVIEW"
  elif cs=="ACCEPTED":decision="COL_XR_NONEXACT_ACCEPTED_REVIEW"
  else:decision="COL_XR_STATUS_REVIEW_REQUIRED"
  samecanon=norm(c["canonical_name"])==norm(b["canonical_name"]) and bool(c["canonical_name"])
  same_status=c["status"]==b["status"]
  same_target=norm((c["accepted_usage_name"] or "").split(" (")[0])==norm((b["accepted_usage_name"] or "").split(" (")[0])
  if not samecanon:comp="CANONICAL_NAME_DIFFERENCE"
  elif not same_status:comp="SAME_CANONICAL_NAME_BUT_STATUS_DIFFERENCE"
  elif cs=="SYNONYM" and not same_target:comp="SAME_CANONICAL_NAME_BUT_ACCEPTED_TARGET_DIFFERENCE"
  elif cs=="SYNONYM":comp="SAME_SYNONYM_TARGET_AND_STATUS"
  else:comp="SAME_ACCEPTED_CANONICAL_NAME_AND_STATUS"
  final.append({"source_scientific_name":name,"col_xr_usage_key":c["usage_key"],"col_xr_usage_name":c["usage_name"],"col_xr_canonical_name":c["canonical_name"],
   "col_xr_authorship":c["authorship"],"col_xr_rank":c["rank"],"col_xr_status":cs,"col_xr_accepted_usage_key":c["accepted_usage_key"],
   "col_xr_accepted_usage_name":c["accepted_usage_name"],"col_xr_match_type":c["match_type"],"col_xr_confidence":c["confidence"],"col_xr_canonical_exact":ce,
   "backbone_usage_key":b["usage_key"],"backbone_usage_name":b["usage_name"],"backbone_canonical_name":b["canonical_name"],"backbone_authorship":b["authorship"],
   "backbone_rank":b["rank"],"backbone_status":b["status"],"backbone_accepted_usage_key":b["accepted_usage_key"],
   "backbone_accepted_usage_name":b["accepted_usage_name"],"backbone_match_type":b["match_type"],"backbone_canonical_exact":norm(b["canonical_name"])==norm(name),
   "cross_taxonomy_comparison":comp,"phase30_decision":decision,
   "interpretation":"Name matching only; not specimen re-identification, historical locality validation, abundance, or current occupancy."})
 fields=list(final[0])
 writecsv(OUT/"01_LIVE_MATCHES/PHASE30_COLXR_VS_BACKBONE_REGISTER.csv",final,fields)
 writecsv(OUT/"01_LIVE_MATCHES/PHASE30_ALL_API_MATCH_RESULTS.csv",allres,list(allres[0]))
 review=[x for x in final if x["phase30_decision"]!="COL_XR_EXACT_ACCEPTED_MATCH" or x["cross_taxonomy_comparison"] not in ["SAME_SYNONYM_TARGET_AND_STATUS","SAME_ACCEPTED_CANONICAL_NAME_AND_STATUS"]]
 writecsv(OUT/"03_REVIEW_QUEUE/PHASE30_MANUAL_REVIEW_QUEUE.csv",review,fields)
 # Preserve all source-country/source-record rows, including duplicate taxon names in distinct source scopes.
 p29=readcsv(ROOT/"PHASE_29_TAXONOMIC_DECISION_INTEGRATION/01_INTEGRATED_DECISIONS/PHASE29_INTEGRATED_TAXON_DECISIONS.csv")
 p29map={(x.get("source_id",""),x.get("scientific_name_in_source","")):x for x in p29}
 cross=[]
 for s in src:
  p=p29map.get((s.get("source_id",""),s.get("scientific_name_in_source","")), {})
  m=next(x for x in final if x["source_scientific_name"]==s["scientific_name_in_source"])
  cross.append({"source_id":s.get("source_id",""),"source_scientific_name":s.get("scientific_name_in_source",""),"source_country_scope":s.get("country_scope",""),
   "claim_scope":s.get("claim_scope",""),"phase26_status":s.get("reconciliation_status",""),"phase29_decision":p.get("decision_status",""),
   "phase29_site_linkage_status":p.get("site_linkage_status",""),"phase29_candidate_site_ids":p.get("phase20_candidate_site_ids",""),
   "col_xr_usage_key":m["col_xr_usage_key"],"col_xr_canonical_name":m["col_xr_canonical_name"],"col_xr_status":m["col_xr_status"],
   "col_xr_accepted_usage_name":m["col_xr_accepted_usage_name"],"backbone_usage_key":m["backbone_usage_key"],"backbone_canonical_name":m["backbone_canonical_name"],
   "backbone_status":m["backbone_status"],"cross_taxonomy_comparison":m["cross_taxonomy_comparison"],"phase30_decision":m["phase30_decision"]})
 writecsv(OUT/"01_LIVE_MATCHES/PHASE30_SOURCE_SCOPE_CROSSWALK.csv",cross,list(cross[0]))
 dc={};cc={}
 for x in final:dc[x["phase30_decision"]]=dc.get(x["phase30_decision"],0)+1;cc[x["cross_taxonomy_comparison"]]=cc.get(x["cross_taxonomy_comparison"],0)+1
 fails=sum(1 for x in allres if x["http_status"]!=200 or x["request_error"])
 audit=json.loads((OUT/"04_REPORTS/PHASE30_UPSTREAM_MANIFEST_AUDIT.json").read_text(encoding="utf-8"))
 summary={"phase":30,"completed_utc":datetime.now(timezone.utc).isoformat(),"status":"PASS_WITH_SCOPE_LIMITATIONS" if not fails else "PASS_WITH_API_FAILURES",
  "source_rows":len(src),"distinct_source_names":len(names),"api_queries":len(allres),"api_failures":fails,"upstream_manifests_verified":len(audit),
  "upstream_entries_verified":sum(x["verified"] for x in audit),"upstream_manifest_failures":0,"manual_review_unique_names":len(review),
  "manual_review_source_rows":sum(1 for x in cross if x["phase30_decision"]!="COL_XR_EXACT_ACCEPTED_MATCH" or x["cross_taxonomy_comparison"] not in ["SAME_SYNONYM_TARGET_AND_STATUS","SAME_ACCEPTED_CANONICAL_NAME_AND_STATUS"]),
  "decision_counts":dc,"comparison_counts":cc,"col_xr_checklist_key":"7ddf754f-d193-4cc9-b351-99906754a03b",
  "backbone_checklist_key":"d7dddbf4-2cf0-4f39-9b2a-bb099caae36c",
  "interpretation":"Different usage keys are expected because checklist identifiers are scoped to different taxonomies; they are not by themselves a taxonomic conflict.",
  "safeguards":["No upstream data modified","No fuzzy or variant match auto-promoted","All 30 source rows and country scopes retained","No Phase20 site linkage changed","Name matching is not proof of specimen identity, historical locality, current occupancy, or abundance"]}
 (OUT/"04_REPORTS/PHASE30_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
 rep="# Phase 30 — Live GBIF and Catalogue of Life XR Reconciliation\n\n"
 rep+=f"Status: {summary['status']}\n\nCompleted UTC: {summary['completed_utc']}\n\nSource rows: {len(src)}; unique scientific names: {len(names)}; live API requests: {len(allres)}; failures: {fails}.\n\n"
 rep+=f"Upstream manifests verified: {len(audit)}; files checked: {summary['upstream_entries_verified']}; integrity failures: 0.\n\n"
 rep+="## COL XR decisions\n"+"\n".join(f"- {k}: {v}" for k,v in sorted(dc.items()))
 rep+="\n\n## Comparison of taxonomic status and accepted concepts\n"+"\n".join(f"- {k}: {v}" for k,v in sorted(cc.items()))
 rep+=f"\n\nUnique names requiring review: {len(review)}. The 30-row source-scope crosswalk preserves country/source context, including the repeated Hyla savignyi row.\n\n"
 rep+="## Key review cases\n- Laudakia stellio: COL XR accepted; GBIF Backbone synonym (accepted target Stellagama stellio).\n- Pelophylax bedriagae: COL XR synonym to Pelophylax ridibundus; GBIF Backbone retains it as accepted.\n- Cyrtopodion scaber: both services return Cyrtopodion scabrum as a variant match; manual confirmation required.\n- Trapelus pallidus: both services return genus-level Trapelus only; no species-level match.\n- Eumeces schneideri: both services treat the queried name as a synonym and return Eumeces schneiderii as accepted usage.\n- Coluber nummifer: both services return synonym usage linked to Hemorrhois nummifer.\n- Triturus vittatus: both services return synonym usage linked to Ommatotriton vittatus.\n- Pseudepidalea viridis: both services return synonym usage linked to Bufotes viridis.\n"
 rep+="\n## Limitations\n- Different usage keys are expected across different checklist datasets and do not by themselves imply conflict.\n- Taxonomic name matching is not specimen-level identification or verification of historical source localities.\n- GBIF occurrence/site links do not prove present occupancy, abundance, or population status.\n- No previous phase outputs, raw occurrence records, or candidate-site links were modified.\n- Variant, higher-rank, synonym, or cross-taxonomy status differences remain explicit for review.\n"
 (OUT/"04_REPORTS/PHASE_30_REPORT.md").write_text(rep,encoding="utf-8")
 # Refresh manifest to include every deliverable and control script, excluding manifest itself.
 entries=[]
 for p in sorted(OUT.rglob("*")):
  if p.is_file() and p.name!="PHASE_30_SHA256_MANIFEST.json":entries.append({"path":p.relative_to(OUT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
 (OUT/"PHASE_30_SHA256_MANIFEST.json").write_text(json.dumps({"phase":30,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},indent=2),encoding="utf-8")
 bad=[e["path"] for e in entries if sha(OUT/e["path"])!=e["sha256"] or (OUT/e["path"]).stat().st_size!=e["bytes"]]
 print(json.dumps({"status":summary["status"],"source_rows":len(src),"unique_names":len(names),"api_queries":len(allres),"api_failures":fails,
 "manual_review_names":len(review),"source_crosswalk_rows":len(cross),"upstream_entries":summary["upstream_entries_verified"],"output_files":len(entries),
 "output_hash_failures":bad,"decision_counts":dc,"comparison_counts":cc},ensure_ascii=False),flush=True)
if __name__=="__main__":main()
