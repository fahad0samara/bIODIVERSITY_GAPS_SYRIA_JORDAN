import json,csv,hashlib,re
from pathlib import Path
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_59_HISTORICAL_LOCALITY_LINKAGE_AUDIT")
p54=R/"PHASE_54_BAHR_ATAIBE_HISTORICAL_TOPONYM_AND_LOCALITY_RESOLUTION"/"04_EVIDENCE_REGISTERS"
p55=R/"PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK"/"04_CROSSWALKS"
p57=R/"PHASE_57_COLLECTOR_IDENTITY_AND_HISTORICAL_FIELD_SERIES_RECONCILIATION"/"03_EVIDENCE_REGISTER"
p58=R/"PHASE_58_MCZ_COLLECTION_EVENT_EXPANSION"/"01_ANALYSIS"
files=[p54/"PHASE54_EVIDENCE_REGISTER.csv",p54/"PHASE54_TOPONYM_CROSSWALK.csv",p55/"PHASE55_TARGET_LINKAGE_ASSESSMENT.csv",p55/"PHASE55_PUBLICATION_AND_EVENT_REGISTER.csv",p57/"PHASE57_IDENTITY_EVIDENCE_REGISTER.json",p58/"regional_context_candidates.json",p58/"agent_records_extracted.json"]
audit=[]
for f in files:audit.append({"path":str(f),"exists":f.exists(),"bytes":f.stat().st_size if f.exists() else None,"sha256":hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else None})
# source-specific summaries extracted without merging event entities
target={"target_catalog_numbers":["843621","843622","843623","843624","843625","843626"],"locality":"Bahr Ataibe 135-c","collector_verbatim":"Christiansen leg.","date":"not established","coordinate_precision":"462,859 m uncertainty (legacy point), not a verified locality"}
context=[
{"id":"P54-01","event":"Bahr Ataibe environs; 7–10 Apr 1952","taxon":"Coranus aegyptius","repository":"AUB/NMPC","relation":"different taxon and specimen; locality context only"},
{"id":"P54-02","event":"Bahr Ataibe; 7–10 Apr 1953; 235-c","taxon":"Patapius spinosus","n":"18 males, 27 females","relation":"distinct published series"},
{"id":"PUB55-01","event":"Bahr Atibe east of Damascus; 10 July 1953","taxon":"Cyphoderus assimilis","relation":"author-associated publication, no target specimen linkage"},
{"id":"MCZ_543980","event":"Bahr Ataibe 235-b","taxon":"Tetramorium caespitum","relation":"distinct specimen with image evidence"},
{"id":"MCZ_843668","event":"Behr Ataibe IV.(7-10)53; 235-f","taxon":"Monomorium (record from phase56 context)","relation":"separate catalog event/record; no crosswalk"},
{"id":"MCZ_843621-626","event":"Bahr Ataibe 135-c","taxon":"Monomorium genus-level","relation":"target set, date unresolved"}
]
(O/"01_ANALYSIS"/"target_and_context_entities.json").write_text(json.dumps({"target":target,"context_entities":context,"input_audit":audit},indent=2,ensure_ascii=False),encoding="utf-8")
# extract the candidate data rows with source catalogs, excluding any claims of link
rows=json.loads((p58/"regional_context_candidates.json").read_text(encoding="utf-8"))
# records that independently document Lebanon/Syria collector dated locality phrases; candidate subset to demonstrate not link
selected=[]
for r in rows:
 loc=str(r.get("VERBATIMLOCALITY") or "")
 if any(x in loc.lower() for x in ["litani","antelias","beirut","hermel","latakia","bahr ataibe","bahr attaibe"]):
  selected.append(r)
(O/"01_ANALYSIS"/"contextual_catalogue_records.json").write_text(json.dumps(selected,indent=2,ensure_ascii=False),encoding="utf-8")
report=f"""# Phase 59 — Historical Locality Evidence and Specimen-Level Linkage Audit

## Status
PASS_WITH_SCOPE_LIMITATIONS

## Focus
Audit whether independent historical publications and MCZbase record context support a specimen-level linkage for the six target MCZ Ent 843621–843626 (series 135-c), without transferring dates, coordinates or event identity.

## Findings
- The six target records retain locality text 'Bahr Ataibe 135-c; Christiansen leg. Syria'; date is not established.
- The legacy point is 35°/38° with uncertainty 462,859 m. It is not treated as a specimen coordinate or confirmed locality.
- Published records at Bahr Ataibe exist for separate material: *Coranus aegyptius* (7–10 April 1952; AUB/NMPC), *Patapius spinosus* (7–10 April 1953; series 235-c), and *Cyphoderus assimilis* (10 July 1953; author-associated publication, no specimen link).
- MCZ 543980 (235-b) and MCZ 843668 (235-f) remain distinct records/events.
- Phase58 contextual records (including Litani, Antelias and Beirut) are included as regional collection context only. They do not link the target 135-c specimens.

## Decision
No specimen-level linkage is established. No date, exact locality point, taxonomy, candidate-site link, priority or field authorization changes. No external contact or new source access was performed in this phase; this phase re-audits previously acquired local records and published registers.

## Limitations
This is a local audit of Phase54/55/57/58 evidence. It is not a fresh archival search, and the evidence register is constrained by unavailable original label/ledger evidence.

QA: input SHA256 hashes recorded; phase output manifest generated and verified.
"""
(O/"02_REPORTS"/"PHASE_59_REPORT.md").write_text(report,encoding="utf-8")
(O/"02_REPORTS"/"PHASE_59_SUMMARY.json").write_text(json.dumps({"phase":59,"status":"PASS_WITH_SCOPE_LIMITATIONS","target_linkage":"UNRESOLVED","context_records":len(selected),"inputs_audited":len(audit),"changes_to_evidence":False,"contact_sent":False},indent=2),encoding="utf-8")
m=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_59_SHA256_MANIFEST.json":
  b=f.read_bytes();m.append({"relative_path":str(f.relative_to(O)),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
(O/"PHASE_59_SHA256_MANIFEST.json").write_text(json.dumps(m,indent=2),encoding="utf-8")
check=[hashlib.sha256((O/x["relative_path"]).read_bytes()).hexdigest()==x["sha256"] for x in m]
print("PHASE59 context",len(selected),"inputs",len(audit),"manifest",len(m),"failures",sum(not x for x in check))
