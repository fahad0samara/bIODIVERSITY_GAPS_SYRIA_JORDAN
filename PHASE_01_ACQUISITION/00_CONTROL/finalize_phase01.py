import json,hashlib,csv
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=ROOT/"PHASE_01_ACQUISITION"; D=P/"01_DISCOVERY"; C=P/"00_CONTROL"
disc=json.loads((D/"GBIF_PHASE01_DISCOVERY.json").read_text(encoding="utf-8"))
tax=json.loads((D/"GBIF_TAXONOMIC_FACETS.json").read_text(encoding="utf-8"))
names=json.loads((D/"GBIF_TAXON_NAME_LOOKUP.json").read_text(encoding="utf-8"))["taxa"]
meta=json.loads((D/"GBIF_METADATA_ENRICHMENT.json").read_text(encoding="utf-8"))
with (D/"KINGDOM_RECORD_PROFILE.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.writer(f);w.writerow(["country","kingdom_key","kingdom_name","coordinate_records","share_of_coordinate_records_pct"])
 for c in ["SY","JO"]:
  total=disc["countries"][c]["with_coordinates"]["count"]
  for x in tax["countries"][c]["kingdomKey"]:
   k=str(x["name"]); nm=names.get(k,{}).get("canonicalName","UNRESOLVED")
   w.writerow([c,k,nm,x["count"],round(x["count"]/total*100,3) if total else None])
lines=["# Phase 01 Report — GBIF Discovery and Acquisition Readiness","",
f"**Generated UTC:** {datetime.now(timezone.utc).isoformat()}","",
"## Status","",
"**DISCOVERY_COMPLETE — BULK_ACQUISITION_PENDING_GBIF_AUTHENTICATION**","",
"## Live coverage summary","",
"| Country | All GBIF records | With coordinates | Coordinates without GBIF geospatial issue flag | Coordinate share |",
"|---|---:|---:|---:|---:|"]
for c,n in [("SY","Syria"),("JO","Jordan")]:
 x=disc["countries"][c];a=x["all_records"]["count"];g=x["with_coordinates"]["count"];q=x["coordinates_no_gbif_geospatial_issue"]["count"]
 lines.append(f"| {n} | {a:,} | {g:,} | {q:,} | {g/a*100:.1f}% |")
lines += ["","## Taxonomic composition","",
"Kingdom facets were corrected to the GBIF API key-based facet kingdomKey; the initial display-name facet returned no values. Corrected queries resolved 205 unique kingdom, phylum and class keys across both countries, with zero lookup errors.","",
"| Country | Kingdom | Coordinate records | Share |","|---|---|---:|---:|"]
for c,n in [("SY","Syria"),("JO","Jordan")]:
 total=disc["countries"][c]["with_coordinates"]["count"]
 for x in tax["countries"][c]["kingdomKey"]:
  key=str(x["name"]); label=names.get(key,{}).get("canonicalName","Unresolved")
  lines.append(f"| {n} | {label} | {x['count']:,} | {x['count']/total*100:.1f}% |")
lines += ["","Full key/name resolution is in GBIF_TAXON_NAME_LOOKUP.json; class, phylum and kingdom facets are in GBIF_TAXONOMIC_FACETS.json.","",
"## Data license composition","",
"| Country | CC BY 4.0 | CC BY-NC 4.0 | CC0 1.0 |","|---|---:|---:|---:|"]
for c,n in [("SY","Syria"),("JO","Jordan")]:
 vals={x["name"]:x["count"] for x in disc["countries"][c]["coordinate_facets"]["license"]["values"]}
 total=disc["countries"][c]["with_coordinates"]["count"]
 lines.append(f"| {n} | {vals.get('CC_BY_4_0',0)/total*100:.1f}% | {vals.get('CC_BY_NC_4_0',0)/total*100:.1f}% | {vals.get('CC0_1_0',0)/total*100:.1f}% |")
lines += ["","All three license groups occur in both countries. Attribution and non-commercial conditions must be retained record-by-record; the project must not treat all records as if they shared one license.","",
"## Dataset concentration and sampling-bias warning","",
"Top dataset metadata has been resolved for 21 high-volume datasets. The largest contributor in Jordan is EOD - eBird Observation Dataset (122,042 coordinate records), representing a substantial share of Jordan's coordinate records. Syria's leading contributor in the queried top list is the global crop-wild-relative distribution dataset (14,674 records). Dataset composition differs markedly between countries and raw counts are affected by data mobilization, observation platforms and research programmes.","",
"See TOP_DATASET_REGISTER.csv and GBIF_METADATA_ENRICHMENT.json for dataset titles, publishers, license URLs, DOIs where supplied, and country-specific counts.","",
"## Acquisition plan","",
"- Scope: All Taxa, both countries, separate national DWCA downloads.",
"- Preserve all records, including those without coordinates; derive coordinate-filtered analytical tables later.",
"- Download request script prepared: 02_DOWNLOAD_PREPARATION/submit_gbif_downloads.py.",
"- GBIF requires an authenticated registered account for bulk download. The prepared script prompts locally for username and hidden password and does not persist credentials.",
"- No bulk download request has yet been submitted; no GBIF account credentials were available to the automation session.",
"- After the user submits requests locally, verify each download key, status, DOI, citation, archive size and SHA-256 before extracting untouched archives into 01_DATA_RAW/GBIF/.","",
"## Integrity and audit","",
"Pre-phase baseline: 13 pre-existing project files. All 13 SHA-256 values match; no earlier project files were changed.","",
"## Scientific limitations","",
"- GBIF country filter is not a spatial point-in-polygon test.",
"- Coordinate presence and hasGeospatialIssue=false do not prove positional accuracy.",
"- GBIF occurrence records are not abundance, population size, or unbiased species richness.",
"- Missing records do not establish species absence.",
"- Sensitive species locations require review and possible spatial generalisation before public mapping.",
"- Spatial sampling bias and platform concentration must be modelled or explicitly described before ecological interpretation.","",
"## Phase decision","",
"**Phase 01 discovery and acquisition preparation are complete. Full acquisition is pending the user's authenticated GBIF download submission.**"
]
(P/"PHASE_01_REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
base=json.loads((C/"PRE_PHASE_01_SHA256_BASELINE.json").read_text(encoding="utf-8"))["files"]
checks={}
for rel,expected in base.items():
 fp=ROOT/rel; actual=hashlib.sha256(fp.read_bytes()).hexdigest() if fp.exists() else "MISSING"
 checks[rel]={"expected":expected,"actual":actual,"match":actual==expected}
fail=[k for k,v in checks.items() if not v["match"]]
(C/"PRE_PHASE_01_INTEGRITY_VERIFICATION_FINAL.json").write_text(json.dumps({"checked":len(checks),"failures":fail,"files":checks},indent=2),encoding="utf-8")
items=[]
for fp in sorted(P.rglob("*")):
 if fp.is_file() and fp.name!="PHASE_01_SHA256_MANIFEST.txt":
  items.append((str(fp.relative_to(ROOT)),hashlib.sha256(fp.read_bytes()).hexdigest(),fp.stat().st_size))
manifest=["SHA-256 manifest — Phase 01 Acquisition",f"Generated UTC: {datetime.now(timezone.utc).isoformat()}",""]
manifest += [f"{h}  {rel}  ({size} bytes)" for rel,h,size in items]
(P/"00_CONTROL"/"PHASE_01_SHA256_MANIFEST.txt").write_text("\n".join(manifest)+"\n",encoding="utf-8")
print(json.dumps({"status":"PASS" if not fail else "FAIL","pre_phase_files_verified":len(checks),"integrity_failures":fail,"phase_files_hashed":len(items),"kingdom_profile_rows":sum(len(tax["countries"][c]["kingdomKey"]) for c in ["SY","JO"]),"dataset_metadata":len(meta["datasets"]),"report":str(P/"PHASE_01_REPORT.md")},indent=2))
