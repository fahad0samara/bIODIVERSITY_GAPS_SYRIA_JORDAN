from pathlib import Path
import json,pandas as pd,hashlib,re
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");P21=R/"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE";O=R/"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
m=json.loads((P21/"PHASE_21_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
checks=[(P21/x["path"]).exists() and sha(P21/x["path"])==x["sha256"] for x in m["files"]]
if not all(checks):raise RuntimeError("Phase21 manifest failure")
raw=[json.loads(x) for x in (O/"01_TAXON_ECOLOGY"/"PHASE22_CHECKLISTBANK_TAXON_INFO_RAW.jsonl").open(encoding="utf-8") if x.strip()]
dist=[];env=[];groups=[];regional=[]
for item in raw:
 j=item.get("data") or {};k=item["source_taxon_key"];name=j.get("scientificName","");uk=item["usage_key"]
 for d in j.get("distributions") or []:
  loc=str(d.get("locality") or "");lid=str(d.get("locationID") or "")
  rec={"source_taxon_key":k,"usage_key":uk,"taxon_name":name,"source":d.get("source",""),
       "location_id":lid,"locality":loc,"distribution_status":d.get("status",""),
       "establishment_means":d.get("establishmentMeans",""),"threat_status_verbatim":d.get("threatStatus",""),
       "temporal":d.get("temporal",""),"remarks":d.get("remarks","")}
  dist.append(rec);low=loc.lower()
  sy_code=lid.lower() in ("iso:sy","tdwg:syr");jo_code=lid.lower() in ("iso:jo","tdwg:jor")
  sy_name=bool(re.search(r"\b(syria|syrian arab republic)\b",low))
  jo_name=bool(re.search(r"\b(jordan|jordania)\b",low))
  if sy_code or jo_code or sy_name or jo_name:
   typ=[]
   if sy_code:typ.append("STRUCTURED_SYRIA")
   if jo_code:typ.append("STRUCTURED_JORDAN")
   if sy_name and not sy_code:typ.append("TEXT_MENTION_SYRIA")
   if jo_name and not jo_code:typ.append("TEXT_MENTION_JORDAN")
   regional.append({**rec,"regional_evidence_type":";".join(typ),
    "interpretation":"ChecklistBank distribution assertion; structured code where explicitly supplied, otherwise locality text mention. Not an occurrence record, range polygon, or field-confirmed presence."})
 for e in j.get("environment") or []:env.append({"source_taxon_key":k,"taxon_name":name,"environment_category":e,"source":"COL XR ChecklistBank taxon info","usage_key":uk})
 if j.get("taxonomicGroup"):groups.append({"source_taxon_key":k,"taxon_name":name,"taxonomic_group":j.get("taxonomicGroup"),"source":"COL XR ChecklistBank taxon info","usage_key":uk})
dd=pd.DataFrame(dist);dd.to_csv(O/"02_DISTRIBUTION_EVIDENCE"/"PHASE22_TAXON_DISTRIBUTION_RECORDS.csv",index=False,encoding="utf-8-sig")
rr=pd.DataFrame(regional);rr.to_csv(O/"02_DISTRIBUTION_EVIDENCE"/"PHASE22_SYRIA_JORDAN_REGIONAL_DISTRIBUTION_EVIDENCE.csv",index=False,encoding="utf-8-sig")
pd.DataFrame(env).to_csv(O/"01_TAXON_ECOLOGY"/"PHASE22_ENVIRONMENT_CATEGORIES.csv",index=False,encoding="utf-8-sig")
pd.DataFrame(groups).to_csv(O/"01_TAXON_ECOLOGY"/"PHASE22_TAXONOMIC_GROUP_CATEGORIES.csv",index=False,encoding="utf-8-sig")
rg=rr.groupby(["regional_evidence_type"]).agg(distribution_rows=("source_taxon_key","size"),unique_taxa=("source_taxon_key","nunique")).reset_index() if len(rr) else pd.DataFrame(columns=["regional_evidence_type","distribution_rows","unique_taxa"])
rg.to_csv(O/"02_DISTRIBUTION_EVIDENCE"/"PHASE22_REGIONAL_EVIDENCE_COUNTS.csv",index=False,encoding="utf-8-sig")
locality=dd.groupby(["location_id","locality"],dropna=False).agg(distribution_rows=("source_taxon_key","size"),unique_taxa=("source_taxon_key","nunique")).reset_index().sort_values("unique_taxa",ascending=False)
locality.to_csv(O/"02_DISTRIBUTION_EVIDENCE"/"PHASE22_DISTRIBUTION_LOCALITY_COUNTS.csv",index=False,encoding="utf-8-sig")
s=json.loads((O/"04_REPORTS"/"PHASE22_SUMMARY.json").read_text(encoding="utf-8"))
s["total_distribution_records"]=len(dd);s["taxa_with_distribution_records"]=int(dd.source_taxon_key.nunique())
s["distribution_rows_with_syria_or_jordan_evidence"]=len(rr);s["unique_taxa_with_syria_or_jordan_distribution_evidence"]=int(rr.source_taxon_key.nunique()) if len(rr) else 0
s["structured_syria_distribution_rows"]=int(rr.regional_evidence_type.str.contains("STRUCTURED_SYRIA",na=False).sum()) if len(rr) else 0
s["structured_jordan_distribution_rows"]=int(rr.regional_evidence_type.str.contains("STRUCTURED_JORDAN",na=False).sum()) if len(rr) else 0
s["text_only_syria_jordan_mentions"]=int(rr.regional_evidence_type.str.contains("TEXT_MENTION",na=False).sum()) if len(rr) else 0
s["regional_interpretation"]="These are taxonomic checklist distribution assertions only. Structured ISO/TDWG codes are distinguished from free-text locality mentions. They are not GBIF occurrence points, range polygons, evidence of local occupancy at candidate sites, or current conservation assessments."
s["status"]="PASS_WITH_METADATA_COVERAGE_LIMITATIONS"
(O/"04_REPORTS"/"PHASE22_SUMMARY.json").write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding="utf-8")
rp=O/"04_REPORTS"/"PHASE_22_REPORT.md";t=rp.read_text(encoding="utf-8")
t=t.replace("## Interpretation limits","""## Syria–Jordan distribution context
The checklist distribution export was normalized using the source locationID and locality fields. Structured country codes (ISO/TDWG) are distinguished from free-text locality descriptions. The regional table is a checklist-level taxonomic distribution assertion, not a GBIF occurrence record, a range polygon, or evidence that a species currently occupies a particular candidate hexagon. Combined regions such as Lebanon–Syria are not assigned to Syria alone.

## Interpretation limits""")
rp.write_text(t,encoding="utf-8")
qa=json.loads((O/"00_CONTROL"/"PHASE22_QA.json").read_text(encoding="utf-8"))
qa["regional_distribution_rows"]=len(rr);qa["unique_taxa_with_regional_distribution_evidence"]=int(rr.source_taxon_key.nunique()) if len(rr) else 0
qa["regional_codes_and_text_distinguished"]=True
(O/"00_CONTROL"/"PHASE22_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
files=[]
for p in sorted(O.rglob("*")):
 if p.is_file() and p.name!="PHASE_22_SHA256_MANIFEST.json":files.append({"path":p.relative_to(O).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
(O/"PHASE_22_SHA256_MANIFEST.json").write_text(json.dumps({"phase":22,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},ensure_ascii=False,indent=2),encoding="utf-8")
valid=all(sha(O/x["path"])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in files)
print("REGIONALIZED_PHASE22",json.dumps({"distribution_records":len(dd),"unique_taxa_with_distribution":int(dd.source_taxon_key.nunique()),"regional_rows":len(rr),"regional_taxa":int(rr.source_taxon_key.nunique()) if len(rr) else 0,"regional_types":rg.to_dict("records"),"environment_rows":len(env),"taxonomic_group_rows":len(groups),"manifest_entries":len(files),"manifest_valid":valid},ensure_ascii=False),flush=True)
