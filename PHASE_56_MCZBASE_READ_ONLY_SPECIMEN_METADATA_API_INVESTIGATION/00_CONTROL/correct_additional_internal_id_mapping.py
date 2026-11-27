import json
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
OUT=ROOT/"03_RECORD_RESPONSES";BAD=OUT/"INVALID_INTERNAL_ID_FIRST_PASS";BAD.mkdir(exist_ok=True)
p=ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_ADDITIONAL_RECORD_DETAIL_RESULTS.json"
rows=json.loads(p.read_text(encoding="utf-8"))
# Preserve the first-pass data before correcting the internal-ID field.
(ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_ADDITIONAL_RECORD_DETAIL_RESULTS_INVALID_FIRST_PASS.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
for rec in rows:
 cat=rec["catalog_number"]
 parsed=rec.get("autocomplete_parsed")
 iid=parsed[0].get("id") if isinstance(parsed,list) and parsed else None
 rec["previous_incorrect_internal_id"]=rec.get("internal_id")
 rec["internal_id"]=str(iid) if iid is not None else None
 rec["internal_id_extraction"]="autocomplete_parsed[0].id"
 rec["first_pass_details_invalid"]=True
 # Preserve the misaddressed responses under a clearly invalid folder.
 for suffix in ["getLocalityHTML.html","getMediaCounts.json","LOCALITY_TEXT.txt"]:
  old=OUT/f"MCZ_ENT_{cat}_{suffix}"
  if old.exists():
   new=BAD/f"MCZ_ENT_{cat}_{suffix}"
   if new.exists():new.unlink()
   old.rename(new)
p.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
print("corrected",sum(1 for x in rows if x["internal_id"]),"records")
for x in rows:print(x["catalog_number"],"old",x["previous_incorrect_internal_id"],"correct",x["internal_id"])
