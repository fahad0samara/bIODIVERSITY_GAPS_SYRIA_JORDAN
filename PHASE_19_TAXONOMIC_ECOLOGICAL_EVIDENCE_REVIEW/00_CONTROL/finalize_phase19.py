from pathlib import Path
import json,hashlib,csv
import pandas as pd
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_19_TAXONOMIC_ECOLOGICAL_EVIDENCE_REVIEW"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""): h.update(b)
 return h.hexdigest()
def verify_phase13():
 p=ROOT/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN"/"00_CONTROL"/"PHASE_13_SHA256_MANIFEST.json"
 if not p.exists(): return {"present":False}
 m=json.loads(p.read_text(encoding="utf-8-sig")); checks=[]
 for e in m.get("files",[]):
  fp=ROOT/e["path"]
  checks.append(fp.exists() and fp.stat().st_size==e["bytes"] and sha(fp)==e["sha256"])
 return {"present":True,"entries":len(checks),"failures":sum(not x for x in checks)}
def verify_phase18():
 p=ROOT/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS"/"PHASE_18_SHA256_MANIFEST.json"
 m=json.loads(p.read_text(encoding="utf-8-sig")); checks=[]
 for e in m.get("files",[]):
  fp=ROOT/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS"/e["path"]
  checks.append(fp.exists() and fp.stat().st_size==e["bytes"] and sha(fp)==e["sha256"])
 return {"present":True,"entries":len(checks),"failures":sum(not x for x in checks)}
def main():
 issue=pd.read_csv(OUT/"02_TAXONOMIC_ISSUES"/"TAXONOMIC_STATUS_AND_ISSUE_COUNTS.csv")
 iu=issue[issue.field=="iucnRedListCategory"].copy()
 iu.to_csv(OUT/"01_TAXONOMIC_PROFILE"/"GBIF_IUCN_CATEGORY_FIELD_COUNTS.csv",index=False)
 counts=dict(zip(iu.value.astype(str),iu.occurrence_records.astype(int)))
 evaluated=sum(v for k,v in counts.items() if k not in ["NE","NOT_RECORDED"])
 summary=json.loads((OUT/"04_REPORTS"/"PHASE19_SUMMARY.json").read_text(encoding="utf-8"))
 summary["iucn_field_category_record_counts"]=counts
 summary["records_with_category_other_than_NE_pct"]=round(evaluated/summary["source_rows_raw"]*100,4)
 summary["iucn_field_caveat"]="NE means Not Evaluated; category values are GBIF occurrence-level metadata, may repeat across records, and have not been independently validated against the current IUCN Red List."
 integrity={"phase13":verify_phase13(),"phase18":verify_phase18()}
 summary["upstream_integrity"]=integrity
 (OUT/"04_REPORTS"/"PHASE19_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
 rp=OUT/"04_REPORTS"/"PHASE_19_REPORT.md"
 txt=rp.read_text(encoding="utf-8")
 txt=txt.replace("- Records with a populated IUCN Red List category field: 99.3709%",f"- Records with a populated IUCN category field: {summary['records_with_iucn_category_pct']}% (this includes NE = Not Evaluated).\\n- Records with a category other than NE or blank: {summary['records_with_category_other_than_NE_pct']}%.\\n- Category breakdown (occurrence records): "+", ".join(f"{k}: {v:,}" for k,v in counts.items()))
 txt=txt.replace("An empty IUCN category is unknown/not supplied, not Least Concern and not evidence that a taxon is unthreatened.","NE means Not Evaluated. Empty values are not supplied. Neither state means Least Concern or demonstrates that a taxon is unthreatened. These are GBIF occurrence-level fields, not independently validated current Red List assessments.")
 rp.write_text(txt,encoding="utf-8")
 qa={"phase":19,"input_occurrences":summary["source_rows_raw"],"unique_occurrence_ids":summary["unique_occurrence_records_by_gbifID"],"unique_species_level_taxon_keys":summary["unique_species_level_taxon_keys"],"candidate_rows":summary["candidate_rows"],"candidate_unique_ids":summary["candidate_unique_ids"],"phase13_integrity":integrity["phase13"],"phase18_integrity":integrity["phase18"],"iucn_NE_records":counts.get("NE",0),"iucn_other_category_records":evaluated,"pass":bool(integrity["phase13"].get("failures")==0 and integrity["phase18"].get("failures")==0 and summary["candidate_rows"]==57 and summary["candidate_unique_ids"]==57)}
 (OUT/"00_CONTROL"/"PHASE19_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
 # Manifest all current files, excluding itself; paths relative to Phase19 root.
 entries=[]
 for p in sorted(OUT.rglob("*")):
  if p.is_file() and p.name!="PHASE_19_SHA256_MANIFEST.json":
   entries.append({"path":p.relative_to(OUT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
 manifest={"phase":19,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries}
 mp=OUT/"PHASE_19_SHA256_MANIFEST.json"
 mp.write_text(json.dumps(manifest,indent=2),encoding="utf-8")
 # Verify all entries after manifest write.
 bad=[]
 for e in entries:
  p=OUT/e["path"]
  if not p.exists() or p.stat().st_size!=e["bytes"] or sha(p)!=e["sha256"]: bad.append(e["path"])
 qa["manifest_entries"]=len(entries); qa["manifest_failures"]=bad; qa["pass"]=qa["pass"] and not bad
 (OUT/"00_CONTROL"/"PHASE19_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
 # Rebuild manifest because QA was updated.
 entries=[]
 for p in sorted(OUT.rglob("*")):
  if p.is_file() and p.name!="PHASE_19_SHA256_MANIFEST.json":
   entries.append({"path":p.relative_to(OUT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
 mp.write_text(json.dumps({"phase":19,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},indent=2),encoding="utf-8")
 # final check
 final_bad=[e["path"] for e in entries if not (OUT/e["path"]).exists() or (OUT/e["path"]).stat().st_size!=e["bytes"] or sha(OUT/e["path"])!=e["sha256"]]
 qa["manifest_entries"]=len(entries); qa["manifest_failures"]=final_bad; qa["pass"]=qa["pass"] and not final_bad
 (OUT/"00_CONTROL"/"PHASE19_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
 # QA file is manifest-listed; refresh its entry and recheck.
 for e in entries:
  if e["path"]=="00_CONTROL/PHASE19_FINAL_QA.json":
   p=OUT/e["path"]; e.update({"bytes":p.stat().st_size,"sha256":sha(p)})
 mp.write_text(json.dumps({"phase":19,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},indent=2),encoding="utf-8")
 print(json.dumps(qa,indent=2))
if __name__=="__main__": main()
