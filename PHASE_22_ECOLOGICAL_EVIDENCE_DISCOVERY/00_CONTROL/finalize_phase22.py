from pathlib import Path
import json,hashlib,pandas as pd
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");O=R/"PHASE_22_ECOLOGICAL_EVIDENCE_DISCOVERY"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def verify(folder,mname):
 m=json.loads((folder/mname).read_text(encoding="utf-8"));a=[]
 for x in m["files"]:
  p=folder/x["path"];a.append(p.exists() and sha(p)==x["sha256"] and p.stat().st_size==x["bytes"])
 return len(a),sum(not x for x in a)
n20,e20=verify(R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE","PHASE_20_SHA256_MANIFEST.json")
n21,e21=verify(R/"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE","PHASE_21_SHA256_MANIFEST.json")
m=json.loads((O/"PHASE_22_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
lit=pd.read_csv(O/"03_LITERATURE_DISCOVERY"/"PHASE22_OPENALEX_LITERATURE_CANDIDATES.csv",low_memory=False)
log=pd.read_csv(O/"03_LITERATURE_DISCOVERY"/"PHASE22_OPENALEX_QUERY_LOG.csv",low_memory=False)
fq=pd.read_csv(O/"02_SPECIES_PRIORITIZATION"/"PHASE22_FOCAL_SPECIES_40.csv",low_memory=False)
uq=pd.read_csv(O/"01_TAXONOMY_REVIEW"/"PHASE22_TAXONOMIC_REVIEW_QUEUE.csv",low_memory=False)
s=json.loads((O/"05_REPORTS"/"PHASE22_SUMMARY.json").read_text(encoding="utf-8"))
q={"phase":22,"status":s["status"],"species_queue_unique_keys":int(pd.read_csv(O/"02_SPECIES_PRIORITIZATION"/"PHASE22_ALL_SPECIES_LITERATURE_QUEUE.csv",low_memory=False).source_taxon_key.nunique()),"review_queue_unique_keys":int(uq.source_taxon_key.nunique()),"focal_species_unique_keys":int(fq.source_taxon_key.nunique()),"literature_rows":len(lit),"query_log_rows":len(log),"successful_queries":int((log.status=="QUERIED").sum()),"failed_queries":int((log.status!="QUERIED").sum()),"all_literature_rows_labeled_unscreened":bool(lit.evidence_status.eq("LITERATURE_CANDIDATE_NOT_SCREENED").all()),"ecological_traits_verified":0,"iucn_verified":0,"phase20_manifest_entries":n20,"phase20_manifest_failures":e20,"phase21_manifest_entries":n21,"phase21_manifest_failures":e21,"phase20_unchanged":e20==0,"phase21_unchanged":e21==0,"literature_rows_reconciled":len(lit)==s["literature_candidate_rows"],"query_log_reconciled":len(log)==s["openalex_queries_attempted"],"focal_species_unique":fq.source_taxon_key.nunique()==len(fq),"taxonomic_review_queue_unique":uq.source_taxon_key.nunique()==len(uq)}
(O/"00_CONTROL"/"PHASE22_QA.json").write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding="utf-8")
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_22_SHA256_MANIFEST.json":files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":sha(f)})
mp=O/"PHASE_22_SHA256_MANIFEST.json";mp.write_text(json.dumps({"phase":22,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},ensure_ascii=False,indent=2),encoding="utf-8")
checks=[]
for x in files:
 f=O/x["path"];checks.append(f.exists() and sha(f)==x["sha256"] and f.stat().st_size==x["bytes"])
print(json.dumps({"manifest_entries":len(files),"manifest_failures":sum(not x for x in checks),"manifest_valid":all(checks),"qa":q},ensure_ascii=False))
