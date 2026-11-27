from pathlib import Path
import pandas as pd,requests,re,json,hashlib,time
from html.parser import HTMLParser
from datetime import datetime,timezone
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");O=R/"PHASE_24_CONSERVATION_AND_PRIMARY_SOURCE_VERIFICATION"
class P(HTMLParser):
 def __init__(self):super().__init__();self.on=False;self.buf=[];self.blocks=[]
 def handle_starttag(self,t,a):
  if t in ("p","li","h1","h2","h3","h4"):self.on=True;self.buf=[]
 def handle_endtag(self,t):
  if t in ("p","li","h1","h2","h3","h4") and self.on:
   z=" ".join(" ".join(self.buf).split())
   if z:self.blocks.append(z)
   self.on=False;self.buf=[]
 def handle_data(self,d):
  if self.on and d.strip():self.buf.append(d.strip())
p=O/"01_IUCN_VERIFICATION"/"PHASE24_IUCN_OFFICIAL_ASSESSMENT_VERIFICATION.csv"
d=pd.read_csv(p,low_memory=False)
s=requests.Session();s.headers["User-Agent"]="SyriaJordanBiodiversityResearch/Phase24"
for i,x in d.iterrows():
 try:
  r=s.get(x.iucn_species_page,timeout=25);r.raise_for_status();q=P();q.feed(r.text);txt=" ".join(q.blocks)
  m=re.search(r"is listed as\s+(Critically Endangered|Endangered|Vulnerable|Near Threatened|Least Concern|Data Deficient|Extinct in the Wild|Extinct)\b",txt,re.I)
  c=re.search(r"is listed as\s+(?:Critically Endangered|Endangered|Vulnerable|Near Threatened|Least Concern|Data Deficient|Extinct in the Wild|Extinct)\s+under criteria\s+([A-Za-z0-9().,]+)",txt,re.I)
  a=re.search(r"has most recently been assessed.*?in\s+(\d{4})",txt,re.I)
  d.at[i,"verified_category"]=m.group(1) if m else "PARSE_REVIEW"
  d.at[i,"assessment_criteria"]=c.group(1).rstrip(".,") if c else ""
  d.at[i,"most_recent_assessment_year_text"]=a.group(1) if a else ""
 except Exception as e:
  d.at[i,"verification_status"]="RECHECK_ERROR:"+type(e).__name__
 time.sleep(.12)
d["access_date_utc"]=datetime.now(timezone.utc).date().isoformat()
tax=pd.read_csv(R/"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE"/"01_TAXONOMY"/"PHASE21_UNIQUE_TAXON_COLXR_REGISTER.csv",low_memory=False)
tax["source_taxon_key"]=tax.source_taxon_key.astype(str);d["source_taxon_key"]=d.source_taxon_key.astype(str)
d=d.merge(tax[["source_taxon_key","gbif_iucn_field_values_unverified"]],on="source_taxon_key",how="left",suffixes=("","_from_phase21"))
def code(cat):
 return {"Critically Endangered":"CR","Endangered":"EN","Vulnerable":"VU","Near Threatened":"NT","Least Concern":"LC","Data Deficient":"DD","Extinct in the Wild":"EW","Extinct":"EX"}.get(cat,"")
d["verified_category_code"]=d.verified_category.map(code)
d["gbif_iucn_field_values_unverified"]=d.gbif_iucn_field_values_unverified.fillna("").astype(str)
def concord(r):
 vals={v.strip() for v in r["gbif_iucn_field_values_unverified"].split(";") if v.strip()}
 if not vals:return "NO_GBIF_CATEGORY_FIELD"
 return "MATCH" if r["verified_category_code"] in vals else "MISMATCH_OR_DIFFERENT_ASSESSMENT_VERSION"
d["gbif_field_comparison"]=d.apply(concord,axis=1)
d.to_csv(p,index=False,encoding="utf-8-sig")
d[["source_taxon_key","scientific_name","verified_category","verified_category_code","iucn_release_version","most_recent_assessment_year_text","gbif_iucn_field_values_unverified","gbif_field_comparison","iucn_doi","iucn_species_page"]].to_csv(O/"01_IUCN_VERIFICATION"/"PHASE24_GBIF_IUCN_FIELD_COMPARISON.csv",index=False,encoding="utf-8-sig")
cat=d.groupby(["verified_category","iucn_release_version"],dropna=False).agg(assessments=("source_taxon_key","nunique"),assessment_years=("most_recent_assessment_year_text",lambda z:";".join(sorted(set(str(v) for v in z.dropna()))))).reset_index()
cat.to_csv(O/"01_IUCN_VERIFICATION"/"PHASE24_IUCN_CATEGORY_COUNTS.csv",index=False,encoding="utf-8-sig")
sfile=O/"04_REPORTS"/"PHASE24_SUMMARY.json";sm=json.loads(sfile.read_text(encoding="utf-8"))
sm["gbif_iucn_field_comparison"]={str(k):int(v) for k,v in d.gbif_field_comparison.value_counts().to_dict().items()}
sm["iucn_criteria_regex_refined"]=True
sfile.write_text(json.dumps(sm,ensure_ascii=False,indent=2),encoding="utf-8")
rp=O/"04_REPORTS"/"PHASE_24_REPORT.md";txt=rp.read_text(encoding="utf-8")
txt += "\n\n## Comparison with GBIF embedded IUCN fields\nThe official IUCN assessment category is compared with the category strings carried in GBIF. These GBIF fields remain unverified metadata; a match is not an independent GBIF assessment, and a mismatch may reflect assessment-version differences or stale source fields. Counts: "+json.dumps(sm["gbif_iucn_field_comparison"],ensure_ascii=False)+".\n"
rp.write_text(txt,encoding="utf-8")
qa_file=O/"00_CONTROL"/"PHASE24_QA.json";qa=json.loads(qa_file.read_text(encoding="utf-8"))
qa["iucn_criteria_reparsed_with_lowercase_and_parentheses"]=True
qa["gbif_field_comparison_counts"]=sm["gbif_iucn_field_comparison"]
qa_file.write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
def sha(f):
 h=hashlib.sha256()
 with open(f,"rb") as z:
  for b in iter(lambda:z.read(1048576),b""):h.update(b)
 return h.hexdigest()
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_24_SHA256_MANIFEST.json":files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":sha(f)})
(O/"PHASE_24_SHA256_MANIFEST.json").write_text(json.dumps({"phase":24,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},ensure_ascii=False,indent=2),encoding="utf-8")
ok=all(sha(O/x["path"])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in files)
print(json.dumps({"iucn_taxa":len(d),"categories":d.verified_category.value_counts().to_dict(),"criteria_populated":int(d.assessment_criteria.ne("").sum()),"gbif_comparison":sm["gbif_iucn_field_comparison"],"manifest_entries":len(files),"manifest_valid":ok},ensure_ascii=False))
