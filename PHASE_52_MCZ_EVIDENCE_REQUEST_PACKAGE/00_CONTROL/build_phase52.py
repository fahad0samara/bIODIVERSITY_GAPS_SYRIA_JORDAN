import csv,json,hashlib
from pathlib import Path
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_52_MCZ_EVIDENCE_REQUEST_PACKAGE")
for d in ["01_TARGET_SPECIMENS","02_REQUEST_DRAFTS","03_EVIDENCE_SCOPE","04_REPORTS"]:(B/d).mkdir(parents=True,exist_ok=True)
rows=[
("843621","5930562","6181874806"),("843622","5930564","6181874865"),("843623","5930566","6181874871"),
("843624","5930568","6181874812"),("843625","5930572","6181874828"),("843626","5930570","6181874823")]
with (B/"01_TARGET_SPECIMENS"/"PHASE52_TARGET_SPECIMEN_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.writer(f);w.writerow(["MCZ_catalog_number","MCZbase_collection_object_id","GBIF_occurrence_id","reported_taxon_level","verbatim_locality_context"]); 
 for a,b,c in rows:w.writerow([f"MCZ:Ent:{a}",b,c,"Monomorium genus-level","Bahr Ataibe 135-c; Christiansen leg. Syria"])
draft="""Subject: Research enquiry — historical labels and collection records for six MCZ Entomology specimens (Bahr Ataibe 135-c)

Dear MCZ Entomology and Collections Operations colleagues,

I am conducting a documentary review of historical biodiversity records from Syria and would be grateful for assistance with six specimens in the MCZ Entomology collection:

- MCZ:Ent:843621
- MCZ:Ent:843622
- MCZ:Ent:843623
- MCZ:Ent:843624
- MCZ:Ent:843625
- MCZ:Ent:843626

The public specimen records report the locality string “Bahr Ataibe 135-c; Christiansen leg. Syria”. The records are currently represented at genus level as *Monomorium*. I have checked the public MCZbase media service using the exact catalogue numbers and their internal record identifiers; it returned no linked media for these six records.

If available and permissible to share, could you please advise whether the following source materials exist?

1. Images or scans of the original specimen labels, including reverse/secondary labels and any labels attached to unit trays or series.
2. The corresponding original register, ledger, accession or transaction entry, field notebook page, collecting list, or curatorial correspondence.
3. Any original collection date, collector details, verbatim locality, collection-event/series number, and the source from which “135-c” was transcribed.
4. Any original documentation supporting an interpretation of Bahr Ataibe / Bahrat-el-Atēbe, including any historical georeferencing record. I am not requesting a new coordinate estimate unless one is already documented in the source.
5. Whether the six specimens constitute a single series, and whether the catalogue notation 135-c has any documented relationship to MCZ Ent 543980 (235-b) or the separately published 235-c series of *Patapius spinosus*. I am treating these as distinct evidence entities unless the museum's original records establish otherwise.

If no digital images are currently linked in MCZbase, I would appreciate guidance on whether the physical labels or associated analog records remain available and whether staff could provide a scan or transcription. If this enquiry is better directed to a specific curator, archivist or collections manager, please let me know.

I will cite the museum and follow any applicable image-use, attribution, and reproduction conditions. I do not require specimen loans or physical handling.

Thank you for your time and assistance.

Kind regards,
Fahad Samara
Independent Researcher
"""
(B/"02_REQUEST_DRAFTS"/"MCZ_ENTOMOLOGY_ARCHIVAL_ENQUIRY_DRAFT.md").write_text(draft,encoding="utf-8")
scope={"phase":52,"request_type":"draft_only","recipients":{"entomology":"mcz_entomology@fas.harvard.edu","collections_operations":"mcz_collections_operations@oeb.harvard.edu","library_archives":"mayrlib@oeb.harvard.edu"},"target_count":6,"requested_material":["original specimen labels and images","register/ledger/accession/transaction records","field notebooks, collecting lists and correspondence","original date/collector/verbatim locality/series number","existing locality georeference provenance","documented relation or non-relation of 135-c, 235-b, 235-c"],"explicit_exclusions":["no request for specimen loan","no request for physical handling","no request to infer a coordinate where none is documented","no presumption that 135-c, 235-b and 235-c are the same series"],"sent":False,"external_contact_requires_user_authorization":True}
(B/"03_EVIDENCE_SCOPE"/"PHASE52_REQUEST_SCOPE.json").write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding="utf-8")
qa={"phase":52,"status":"READY_FOR_AUTHOR_REVIEW","target_specimens":6,"request_draft_created":True,"specimen_register_created":True,"external_messages_sent":0,"authorization_required_before_contact":True,"no_spatial_or_taxonomic_changes":True,"previous_phases_modified":False}
(B/"04_REPORTS"/"PHASE52_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
report="""# Phase 52 — MCZ Evidence Request Package

**Status: READY_FOR_AUTHOR_REVIEW**

A draft-only request package was prepared for six MCZ Entomology specimens carrying the historical locality notation Bahr Ataibe 135-c.

## Package contents
- Target specimen register with MCZbase internal IDs and GBIF occurrence IDs.
- Draft enquiry to MCZ Entomology and Collections Operations.
- Separate request scope identifying desired primary evidence and explicit exclusions.

## Request scope
The request seeks original label images, collection ledgers/registers, accession or transaction records, field notes, collecting lists, correspondence, and any already documented locality/georeferencing provenance. It asks the museum to clarify whether the six specimens form a series and whether there is any documented relation to 235-b or 235-c, without assuming such a relation.

## Authorization
No email or other external message has been sent. The package is prepared for review only. Explicit user authorization is required before any external contact.

## Safeguards
No taxonomic rank, specimen identity, coordinates, candidate-site assignment, site priority or field authorisation has changed. Previous phases were not modified.
"""
(B/"04_REPORTS"/"PHASE_52_REPORT.md").write_text(report,encoding="utf-8")
entries=[]
for f in sorted(B.rglob("*")):
 if f.is_file() and f.name!="PHASE_52_SHA256_MANIFEST.json":
  b=f.read_bytes();entries.append({"path":str(f.relative_to(B)),"size_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
(B/"PHASE_52_SHA256_MANIFEST.json").write_text(json.dumps({"phase":52,"algorithm":"SHA-256","file_count":len(entries),"files":entries},ensure_ascii=False,indent=2),encoding="utf-8")
bad=[]
for e in entries:
 b=(B/e["path"]).read_bytes()
 if len(b)!=e["size_bytes"] or hashlib.sha256(b).hexdigest()!=e["sha256"]:bad.append(e["path"])
print(json.dumps({"status":qa["status"],"targets":6,"draft_created":True,"sent":False,"manifest_entries":len(entries),"hash_failures":len(bad)},ensure_ascii=False,indent=2))
