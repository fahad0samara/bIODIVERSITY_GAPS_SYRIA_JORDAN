from pathlib import Path
import json,hashlib,pandas as pd
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");O=R/"PHASE_22_ECOLOGICAL_EVIDENCE_DISCOVERY"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
s=json.loads((O/"05_REPORTS"/"PHASE22_SUMMARY.json").read_text(encoding="utf-8"))
t=pd.read_csv(O/"03_LITERATURE_DISCOVERY"/"PHASE22_OPENALEX_TITLE_SEARCH_CANDIDATES.csv",low_memory=False)
l=pd.read_csv(O/"03_LITERATURE_DISCOVERY"/"PHASE22_OPENALEX_TITLE_SEARCH_LOG.csv",low_memory=False)
literal=t[t.canonical_name_literal_in_title.astype(bool)]
s["title_field_queries_attempted"]=len(l)
s["title_field_queries_succeeded"]=int((l.status=="QUERIED").sum())
s["title_field_queries_failed"]=int((l.status!="QUERIED").sum())
s["title_field_candidate_rows"]=len(t)
s["literal_canonical_name_title_matches"]=len(literal)
s["taxa_with_literal_canonical_name_title_matches"]=int(literal.source_taxon_key.nunique())
s["literature_screening_status"]="ALL_METADATA_CANDIDATES_UNSCREENED"
(O/"05_REPORTS"/"PHASE22_SUMMARY.json").write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding="utf-8")
rp=O/"05_REPORTS"/"PHASE_22_REPORT.md";r=rp.read_text(encoding="utf-8")
r=r.replace("Candidate work records: 77; exact canonical-name title matches: 1. These are bibliographic discovery hits only.","Broad full-text discovery returned 77 candidate records (40/40 queries successful). A second, more restrictive title-field search returned 156 candidates across 40/40 successful queries; 154 records contain the literal canonical scientific name in the title, covering "+str(literal.source_taxon_key.nunique())+" focal taxa. Title matches are still discovery leads only: they have not been read or screened for taxonomic identity, geography, methods, or ecological relevance.")
r=r.replace("OpenAlex queries attempted: 40; successful: 40; failed: 0.","OpenAlex broad full-text queries attempted: 40; successful: 40; failed: 0. Refined title-field queries attempted: 40; successful: 40; failed: 0.")
rp.write_text(r,encoding="utf-8")
q=json.loads((O/"00_CONTROL"/"PHASE22_QA.json").read_text(encoding="utf-8"))
q["title_field_queries"]=len(l);q["title_field_query_failures"]=int((l.status!="QUERIED").sum());q["title_field_candidates"]=len(t);q["literal_name_title_matches"]=len(literal);q["taxa_with_literal_title_matches"]=int(literal.source_taxon_key.nunique());q["all_title_candidates_unscreened"]=bool(t.evidence_status.eq("TITLE_SEARCH_CANDIDATE_NOT_SCREENED").all())
(O/"00_CONTROL"/"PHASE22_QA.json").write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding="utf-8")
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_22_SHA256_MANIFEST.json":files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":sha(f)})
(O/"PHASE_22_SHA256_MANIFEST.json").write_text(json.dumps({"phase":22,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},ensure_ascii=False,indent=2),encoding="utf-8")
checks=[sha(O/x["path"])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in files]
print(json.dumps({"status":s["status"],"broad_search_rows":s["literature_candidate_rows"],"title_field_candidates":len(t),"literal_title_matches":len(literal),"taxa_with_literal_title_matches":int(literal.source_taxon_key.nunique()),"title_query_success":int((l.status=="QUERIED").sum()),"manifest_entries":len(files),"manifest_valid":all(checks)},ensure_ascii=False))
