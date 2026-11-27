from pathlib import Path
import pandas as pd,requests,time,json,hashlib
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");O=R/"PHASE_22_ECOLOGICAL_EVIDENCE_DISCOVERY"
f=pd.read_csv(O/"02_SPECIES_PRIORITIZATION"/"PHASE22_FOCAL_SPECIES_40.csv",low_memory=False)
s=requests.Session();s.headers["User-Agent"]="SyriaJordanBiodiversityResearch/Phase22"
rows=[];logs=[]
for i,x in enumerate(f.to_dict("records"),1):
 name=str(x.get("colxr_canonical_name") or x.get("source_taxon_name") or "").strip()
 params={"filter":"title.search:"+name,"per-page":5,"select":"id,doi,title,publication_year,authorships,primary_location,type"}
 try:
  r=s.get("https://api.openalex.org/works",params=params,timeout=30)
  if r.status_code==429:
   time.sleep(float(r.headers.get("Retry-After","2")));r=s.get("https://api.openalex.org/works",params=params,timeout=30)
  r.raise_for_status();j=r.json();res=j.get("results",[])
  logs.append({"source_taxon_key":x["source_taxon_key"],"scientific_name":name,"query_type":"TITLE_FIELD_SEARCH","status":"QUERIED","http_status":r.status_code,"reported_hits":(j.get("meta") or {}).get("count",0),"returned":len(res),"cost_usd":(j.get("meta") or {}).get("cost_usd")})
  for w in res:
   title=w.get("title") or "";auth=[a.get("author",{}).get("display_name","") for a in (w.get("authorships") or [])[:5]]
   loc=w.get("primary_location") or {};src0=loc.get("source") or {}
   rows.append({"source_taxon_key":x["source_taxon_key"],"focal_scientific_name":name,"openalex_work_id":w.get("id"),"title":title,"publication_year":w.get("publication_year"),"doi":w.get("doi"),"authors_first5":"; ".join(a for a in auth if a),"journal_or_source":src0.get("display_name"),"landing_page_url":loc.get("landing_page_url"),"canonical_name_literal_in_title":name.casefold() in title.casefold(),"evidence_status":"TITLE_SEARCH_CANDIDATE_NOT_SCREENED","review_note":"Title-field match only; verify taxonomic identity, full text, regional applicability, methods and primary source before extracting traits."})
 except Exception as e:logs.append({"source_taxon_key":x["source_taxon_key"],"scientific_name":name,"query_type":"TITLE_FIELD_SEARCH","status":"ERROR","error":type(e).__name__+":"+str(e)[:160]})
 time.sleep(.15)
 if i%10==0:print(f"TITLE_SEARCH {i}/40",flush=True)
pd.DataFrame(rows).to_csv(O/"03_LITERATURE_DISCOVERY"/"PHASE22_OPENALEX_TITLE_SEARCH_CANDIDATES.csv",index=False,encoding="utf-8-sig")
pd.DataFrame(logs).to_csv(O/"03_LITERATURE_DISCOVERY"/"PHASE22_OPENALEX_TITLE_SEARCH_LOG.csv",index=False,encoding="utf-8-sig")
print("TITLE_SEARCH_COMPLETE",json.dumps({"queries":len(logs),"success":sum(x["status"]=="QUERIED" for x in logs),"errors":sum(x["status"]!="QUERIED" for x in logs),"rows":len(rows),"literal_title_hits":sum(x["canonical_name_literal_in_title"] for x in rows)},ensure_ascii=False),flush=True)
