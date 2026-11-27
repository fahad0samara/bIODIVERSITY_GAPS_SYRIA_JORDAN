import json,hashlib
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK")
tp=ROOT/"02_TEXT_EXTRACTION"/"PSYCHE_63_64_1956_1957_FULL_TEXT.txt"
text=tp.read_text(encoding="utf-8",errors="replace")
count=text.casefold().count("bahr atibe")
pos=text.casefold().find("bahr atibe")
context=text[max(0,pos-500):min(len(text),pos+1000)] if pos>=0 else ""
acqp=ROOT/"00_CONTROL"/"PHASE55_PSYche_VOLUME_ACQUISITION.json"
psy=json.loads(acqp.read_text(encoding="utf-8"))
hits=psy.get("term_hits",[])
hits=[x for x in hits if x.get("term")!="Bahr Atibe"]
hits.append({"term":"Bahr Atibe","count":count,"contexts":[context] if context else []})
psy["term_hits"]=hits
acqp.write_text(json.dumps(psy,ensure_ascii=False,indent=2),encoding="utf-8")
summary=json.loads((ROOT/"05_REPORTS"/"PHASE55_SUMMARY.json").read_text(encoding="utf-8"))
summary["bahr_atibe_occurrences_in_psyche_63_64"]=count
(ROOT/"05_REPORTS"/"PHASE55_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
qa=json.loads((ROOT/"05_REPORTS"/"PHASE55_FINAL_QA.json").read_text(encoding="utf-8"))
qa["checks"]["psyche_63_64_volume_acquired"]=bool(psy.get("saved_file")) and psy.get("pages")==350
qa["checks"]["bahr_atibe_1953_record_verified_in_full_text"]=count==1
qa["checks"]["psyche_63_64_page_count_matches_source_metadata"]=psy.get("pages")==350
qa["checks"]["mcz_bulletin_113_page_count_matches_source_metadata"]=json.loads((ROOT/"00_CONTROL"/"PHASE55_MCZ_BULLETIN113_ACQUISITION.json").read_text(encoding="utf-8")).get("pages")==574
qa["bahr_atibe_exact_full_text_count"]=count
(ROOT/"05_REPORTS"/"PHASE55_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
rp=ROOT/"05_REPORTS"/"PHASE_55_REPORT.md"
report=rp.read_text(encoding="utf-8").replace("full 574-page combined volume","full 350-page combined volume")
rp.write_text(report,encoding="utf-8")
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
mp=ROOT/"PHASE_55_SHA256_MANIFEST.json";files=[]
for fp in sorted(ROOT.rglob("*")):
 if fp.is_file() and fp!=mp:files.append({"path":str(fp.relative_to(ROOT)),"size_bytes":fp.stat().st_size,"sha256":sha(fp)})
mp.write_text(json.dumps({"phase":55,"algorithm":"SHA-256","file_count":len(files),"files":files,"manifest_self_hash_excluded":True},ensure_ascii=False,indent=2),encoding="utf-8")
fails=[]
for x in files:
 fp=ROOT/x["path"]
 if not fp.is_file() or fp.stat().st_size!=x["size_bytes"] or sha(fp)!=x["sha256"]:fails.append(x["path"])
print(json.dumps({"psyche_pages":psy.get("pages"),"bahr_atibe_full_text_count":count,"qa_checks":qa["checks"],"upstream_failures":qa["upstream_failures"],"manifest_entries":len(files),"manifest_failures":len(fails)},ensure_ascii=False,indent=2))
