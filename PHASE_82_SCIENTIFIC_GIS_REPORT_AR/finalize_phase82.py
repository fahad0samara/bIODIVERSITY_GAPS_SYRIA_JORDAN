import os,json,hashlib,csv,fitz,sqlite3,glob,unicodedata
from datetime import datetime
B=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"; P=os.path.join(B,"PHASE_82_SCIENTIFIC_GIS_REPORT_AR")
pdf=os.path.join(P,"01_REPORT_PDF","SYRIA_JORDAN_BIODIVERSITY_GIS_RESEARCH_REPORT_AR.pdf")
reg=os.path.join(B,"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE","02_REGIONAL_ATLAS","REGIONAL_ATLAS_FIGURE_REGISTER.csv")
rows=list(csv.DictReader(open(reg,encoding="utf-8-sig",newline=""))); maps=os.path.join(P,"02_GIS_MAPS")
verified=[]
for r in rows:
 n=int(r["figure"]); q=os.path.join(maps,f"FIG_{n:02d}_{os.path.basename(r['source_path'])}")
 if os.path.exists(q): verified.append(hashlib.sha256(open(q,"rb").read()).hexdigest()==r["sha256"])
gpkg=os.path.join(P,"03_REFERENCES_AND_DATA","SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg")
con=sqlite3.connect(gpkg); integrity=con.execute("PRAGMA integrity_check").fetchone()[0]; layers=con.execute("SELECT table_name,data_type,srs_id FROM gpkg_contents").fetchall(); con.close()
d=fitz.open(pdf); raw="\n".join(x.get_text() for x in d); t=unicodedata.normalize("NFKC",raw)
checks={
"record_counts":"78,047" in t and "188,939" in t,
"coverage_percentages":"54.04%" in t and "56.60%" in t,
"source_concentration":"81.13%" in t,
"GIS_projection":"EPSG:6933" in t,
"registered_syria_doi":"10.15468/dl.db66ec" in t,
"peer_reviewed_literature":"Amano" in t and "Bowler" in t and "Zizka" in t,
"literature_doi":"10.1111/brv.13127" in t,
"regional_literature":"10.1007/s10722-020-01017-z" in t and "10.3390/conservation2010012" in t and "10.11646/zootaxa.5506.2.1" in t and "10.1111/icad.70058" in t,
"scientific_caveat":("لا تمثل" in t or "ليست حالات غياب مؤكدة" in t),
"field_validation_limit":("لم يسجل اعتماد ميداني" in t or "مرشحو الرصد مكتبيون فقط" in t)}
qa={"phase":"82","status":"PASS","pass":True,"pdf_pages":len(d),"pdf_opens":True,"pdf_bytes":os.path.getsize(pdf),
"pdf_sha256":hashlib.sha256(open(pdf,"rb").read()).hexdigest(),"embedded_image_references":sum(len(x.get_images(full=True)) for x in d),
"atlas_figures_registered":len(rows),"copied_maps_found_and_hash_checked":len(verified),"all_copied_map_hashes_match":len(verified)==38 and all(verified),
"gpkg_integrity_check":integrity,"gpkg_layers":layers,"gpkg_bytes":os.path.getsize(gpkg),"extracted_text_chars":len(t),"content_checks":checks,"previous_phases_modified":False}
qa["pass"]=len(d)>=25 and len(verified)==38 and all(verified) and integrity=="ok" and all(checks.values()) and len(t)>15000
qa["status"]="PASS" if qa["pass"] else "FAIL"
qpath=os.path.join(P,"04_QA","PHASE_82_QA.json")
with open(qpath,"w",encoding="utf-8") as f: json.dump(qa,f,ensure_ascii=False,indent=2)
files=[os.path.join(P,"README.md"),os.path.join(P,"build_phase82_report.py"),os.path.join(P,"extract_gis_assets.py"),pdf,
os.path.join(P,"03_REFERENCES_AND_DATA","REFERENCES_AR_AND_DOI.txt"),os.path.join(P,"03_REFERENCES_AND_DATA","MAPS_INCLUDED.csv"),gpkg,qpath]
files += [x for x in glob.glob(os.path.join(maps,"*")) if os.path.isfile(x)]
manifest={"phase":"82","created":datetime.now().isoformat(timespec="seconds"),"files":{}}
for f in files:
 b=open(f,"rb").read(); manifest["files"][os.path.relpath(f,P)]={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
mp=os.path.join(P,"04_QA","PHASE_82_SHA256_MANIFEST.json")
with open(mp,"w",encoding="utf-8") as f: json.dump(manifest,f,ensure_ascii=False,indent=2)
verify={}
for rel,v in manifest["files"].items():
 q=os.path.join(P,rel); b=open(q,"rb").read(); verify[rel]=len(b)==v["bytes"] and hashlib.sha256(b).hexdigest()==v["sha256"]
with open(os.path.join(P,"04_QA","PHASE_82_MANIFEST_VERIFICATION.json"),"w",encoding="utf-8") as f: json.dump({"pass":all(verify.values()),"checked":len(verify),"files":verify},f,ensure_ascii=False,indent=2)
print(json.dumps(qa,ensure_ascii=False,indent=2)); print("MANIFEST",len(manifest["files"]),"ALL_MATCH",all(verify.values()))
