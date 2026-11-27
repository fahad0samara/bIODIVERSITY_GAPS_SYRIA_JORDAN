from pathlib import Path
import json,hashlib,pandas as pd
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
O=R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def verify(d,mp,base=None):
 m=json.loads(mp.read_text(encoding="utf-8-sig"));bad=[]
 for e in m["files"]:
  p=(base or d)/e["path"]
  if not p.exists() or p.stat().st_size!=e["bytes"] or sha(p)!=e["sha256"]:bad.append(e["path"])
 return {"entries":len(m["files"]),"failures":len(bad),"bad_paths":bad}
def main():
 links=pd.read_csv(O/"01_SPATIAL_LINKAGE"/"GBIF_OCCURRENCES_LINKED_TO_CANDIDATE_POLYGONS.csv",low_memory=False)
 sites=pd.read_csv(O/"01_SPATIAL_LINKAGE"/"PHASE20_CANDIDATE_LINKAGE_SUMMARY.csv")
 taxa=pd.read_csv(O/"02_SITE_TAXA"/"PHASE20_SPECIES_EVIDENCE_BY_CANDIDATE.csv",low_memory=False)
 summ=json.loads((O/"04_REPORTS"/"PHASE20_SUMMARY.json").read_text(encoding="utf-8"))
 upstream={
 "phase13":verify(R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN",R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN"/"00_CONTROL"/"PHASE_13_SHA256_MANIFEST.json",R),
 "phase18":verify(R/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS",R/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS"/"PHASE_18_SHA256_MANIFEST.json"),
 "phase19":verify(R/"PHASE_19_TAXONOMIC_ECOLOGICAL_EVIDENCE_REVIEW",R/"PHASE_19_TAXONOMIC_ECOLOGICAL_EVIDENCE_REVIEW"/"PHASE_19_SHA256_MANIFEST.json")}
 checks={
 "site_rows_57":len(sites)==57 and sites.candidate_id.nunique()==57,
 "taxon_pair_unique":not taxa.duplicated(["candidate_id","taxon_key"]).any(),
 "linked_pair_unique":not links.duplicated(["gbifID","candidate_id"]).any(),
 "linked_count_matches":len(links)==summ["linked_occurrence_polygon_pairs"],
 "site_occurrence_sum_matches":int(sites.matched_occurrence_records.sum())==len(links),
 "taxa_pair_count_matches":len(taxa)==summ["unique_site_taxon_pairs"],
 "upstream_manifests_valid":all(v["failures"]==0 for v in upstream.values())}
 qa={"phase":20,"checks":checks,"upstream_integrity":upstream,"site_count":len(sites),"site_taxon_pairs":len(taxa),"linked_occurrence_rows":len(links),"pass":all(checks.values())}
 (O/"00_CONTROL"/"PHASE20_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
 entries=[]
 for p in sorted(O.rglob("*")):
  if p.is_file() and p.name!="PHASE_20_SHA256_MANIFEST.json":
   entries.append({"path":p.relative_to(O).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
 mp=O/"PHASE_20_SHA256_MANIFEST.json"
 mp.write_text(json.dumps({"phase":20,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},indent=2),encoding="utf-8")
 bad=[e["path"] for e in entries if not (O/e["path"]).exists() or (O/e["path"]).stat().st_size!=e["bytes"] or sha(O/e["path"])!=e["sha256"]]
 qa["manifest_entries"]=len(entries);qa["manifest_failures"]=bad;qa["pass"]=qa["pass"] and not bad
 (O/"00_CONTROL"/"PHASE20_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
 # Refresh the manifest entry for QA after writing final QA status.
 for e in entries:
  if e["path"]=="00_CONTROL/PHASE20_FINAL_QA.json":
   p=O/e["path"];e["bytes"]=p.stat().st_size;e["sha256"]=sha(p)
 mp.write_text(json.dumps({"phase":20,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},indent=2),encoding="utf-8")
 final_bad=[e["path"] for e in entries if not (O/e["path"]).exists() or (O/e["path"]).stat().st_size!=e["bytes"] or sha(O/e["path"])!=e["sha256"]]
 print(json.dumps({"qa":qa,"manifest_file_count":len(entries),"final_manifest_failures":final_bad},indent=2))
if __name__=="__main__":main()
