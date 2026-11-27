import json,csv,hashlib,re
from pathlib import Path
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_60_TARGETED_HISTORICAL_RECORD_DEEP_SEARCH")
folders=[R/f"PHASE_{n}_{suffix}" for n,suffix in [(54,"BAHR_ATAIBE_HISTORICAL_TOPONYM_AND_LOCALITY_RESOLUTION"),(55,"CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK"),(57,"COLLECTOR_IDENTITY_AND_HISTORICAL_FIELD_SERIES_RECONCILIATION"),(58,"MCZ_COLLECTION_EVENT_EXPANSION"),(59,"HISTORICAL_LOCALITY_LINKAGE_AUDIT")]]
terms=["135-c","135 c","135C","135-c","bahr ataibe","bahr atibe","bahr attaibe","bahrat","ataibe","christiansen"]
hits=[];audit=[]
for folder in folders:
 for f in folder.rglob("*"):
  if f.is_file() and f.suffix.lower() in [".txt",".csv",".json",".md",".html",".xml"]:
   try:b=f.read_bytes();s=b.decode("utf-8",errors="replace")
   except Exception:continue
   audit.append({"file":str(f),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
   low=s.lower()
   for term in terms:
    start=0
    while True:
     idx=low.find(term.lower(),start)
     if idx<0:break
     hits.append({"file":str(f),"term":term,"offset":idx,"context":s[max(0,idx-220):min(len(s),idx+300)]})
     start=idx+len(term)
(O/"01_ANALYSIS"/"text_match_hits.json").write_text(json.dumps(hits,ensure_ascii=False,indent=2),encoding="utf-8")
(O/"01_ANALYSIS"/"file_audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
# classify exact target series vs standalone contextual references
target_hits=[h for h in hits if h["term"].lower() in ["135-c","135 c","135c"]]
loc_hits=[h for h in hits if h["term"].lower() in ["bahr ataibe","bahr atibe","bahr attaibe","bahrat","ataibe"]]
summary={"files_text_audited":len(audit),"total_matches":len(hits),"series_code_hits":len(target_hits),"locality_term_hits":len(loc_hits),"folders":list(map(str,folders))}
(O/"01_ANALYSIS"/"search_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
report=f"""# Phase 60 — Targeted Historical Record Deep Search

## Status
PASS_WITH_SCOPE_LIMITATIONS

## Search scope
Read-only text search of local source files and registers across Phases 54, 55, 57, 58 and 59. Terms included 135-c variants and locality spellings (Bahr Ataibe, Bahr Atibe, Bahr Attaibe, Bahrat, Ataibe) and collector surname.

## Results
- Text-bearing files hashed/audited: {len(audit)}
- Total term matches: {len(hits)}
- Explicit 135-c series code matches: {len(target_hits)}
- Locality-spelling matches: {len(loc_hits)}

## Interpretation
This is an expanded local text-search audit, not a fresh archival or external search. Exact 135-c mentions are assessed separately from broad locality mentions. Repeated locality references in historical literature do not establish specimen identity or transfer collection date, collector identity, or coordinates to the six MCZ target records.

## Decision
The six target MCZ Ent 843621–843626 remain unresolved at specimen-level linkage. No date, precise locality, coordinates, taxonomy, candidate site, priority or authorization was changed. No external contact was sent.

## QA
Audited file hashes and match snippets are preserved. Phase output manifest generated.
"""
(O/"02_REPORTS"/"PHASE_60_REPORT.md").write_text(report,encoding="utf-8")
(O/"02_REPORTS"/"PHASE_60_SUMMARY.json").write_text(json.dumps(summary|{"phase":60,"status":"PASS_WITH_SCOPE_LIMITATIONS","target_linkage":"UNRESOLVED","changes_to_evidence":False,"contact_sent":False},indent=2),encoding="utf-8")
m=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_60_SHA256_MANIFEST.json":
  b=f.read_bytes();m.append({"relative_path":str(f.relative_to(O)),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
(O/"PHASE_60_SHA256_MANIFEST.json").write_text(json.dumps(m,indent=2),encoding="utf-8")
print("Phase60",summary,"manifest",len(m))
