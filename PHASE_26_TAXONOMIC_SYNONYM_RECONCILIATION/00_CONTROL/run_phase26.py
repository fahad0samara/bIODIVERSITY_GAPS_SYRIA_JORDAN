import os,csv,json,hashlib,re
R=r"C:\\Users\\fahad\\Documents\\BIODIVERSITY_GAPS_SYRIA_JORDAN";P=os.path.join(R,"PHASE_26_TAXONOMIC_SYNONYM_RECONCILIATION")
for x in ["00_CONTROL","01_RECONCILIATION","02_REVIEW_QUEUE","03_REPORTS"]:os.makedirs(os.path.join(P,x),exist_ok=True)
def read(rel):
 with open(os.path.join(R,rel),encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def clean(s):return " ".join(re.sub(r"[^a-z0-9 ]"," ",(s or "").lower()).split())
cross=read(r"PHASE_24_REGIONAL_LITERATURE_VERIFICATION\04_TAXON_LINKAGE\PHASE24_EXPLICIT_TAXON_NAME_CROSSWALK.csv")
site=read(r"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE\02_SITE_TAXA\PHASE20_SPECIES_EVIDENCE_BY_CANDIDATE.csv")
syn=read(r"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE\01_TAXON_ECOLOGY\PHASE22_TAXON_SYNONYMS.csv")
tax=read(r"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE\01_TAXONOMY\PHASE21_UNIQUE_TAXON_COLXR_REGISTER.csv")
sb={}
for r in site:sb.setdefault(clean(r.get("species_name_field") or r.get("taxon_name")),[]).append(r)
sy={}
for r in syn:sy.setdefault(clean(r.get("synonym_name")),[]).append(r)
tb={}
for r in tax:
 for c in ["source_taxon_name","colxr_match_name","colxr_canonical_name"]:
  if r.get(c):tb.setdefault(clean(r[c]),[]).append(r)
rows=[];queue=[]
for x in cross:
 n=x.get("scientific_name_in_source","");k=clean(n);exact=sb.get(k,[]);synrows=sy.get(k,[])
 accepted=set(clean(a.get("taxon_name")) for a in synrows if a.get("taxon_name"))
 synsites=[s for an in accepted for s in sb.get(an,[])];hits=tb.get(k,[])
 status="EXACT_NAME_SITE_MATCH" if exact else ("DOCUMENTED_SYNONYM_AND_SITE_MATCH" if synrows and synsites else ("DOCUMENTED_SYNONYM_NO_SITE_LINK" if synrows else ("TAXON_REGISTER_NAME_VARIANT_REVIEW" if hits else "UNRESOLVED")))
 r=dict(x);r.update({"phase20_exact_site_match_rows":len(exact),"phase22_synonym_rows":len(synrows),"synonym_accepted_names":";".join(sorted(accepted),"") if False else ";".join(sorted(accepted)),"synonym_site_match_rows":len(synsites),"synonym_site_candidate_ids":";".join(sorted(set(s.get("candidate_id","") for s in synsites))),"phase21_register_hits":len(hits),"reconciliation_status":status,"match_basis":"EXACT" if exact else ("PHASE22_EXPLICIT_SYNONYM" if synrows else ("PHASE21_REGISTER_NAME_REVIEW" if hits else "NONE")),"interpretation":"taxonomic linkage only; no current occupancy inference"})
 rows.append(r)
 if status not in ("EXACT_NAME_SITE_MATCH","DOCUMENTED_SYNONYM_AND_SITE_MATCH"):queue.append(r)
def wc(path,rs):
 fields=list(dict.fromkeys(k for r in rs for k in r))
 with open(path,"w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rs)
wc(os.path.join(P,"01_RECONCILIATION","PHASE26_ALL_TAXON_RECONCILIATION.csv"),rows);wc(os.path.join(P,"02_REVIEW_QUEUE","PHASE26_REVIEW_QUEUE.csv"),queue)
summary={"phase":26,"input_crosswalk_rows":len(cross),"synonym_records_scanned":len(syn),"site_taxon_rows":len(site),"status_counts":{},"status":"PASS_WITH_SCOPE_LIMITATIONS","limitations":["Normalized literal name comparisons only; no fuzzy matching.","Synonym links use Phase22 recorded synonym data.","No georeferencing or inference of current occupancy.","No field approvals or ecological ranking."]}
for r in rows:summary["status_counts"][r["reconciliation_status"]]=summary["status_counts"].get(r["reconciliation_status"],0)+1
json.dump(summary,open(os.path.join(P,"03_REPORTS","PHASE26_SUMMARY.json"),"w"),indent=2);open(os.path.join(P,"03_REPORTS","PHASE_26_REPORT.md"),"w",encoding="utf-8").write("# Phase 26\n\nStatus: PASS_WITH_SCOPE_LIMITATIONS\n\n"+json.dumps(summary,indent=2))
manifest=[]
for b,ds,fs in os.walk(P):
 for f in fs:
  if f.endswith("MANIFEST.json"):continue
  fp=os.path.join(b,f);manifest.append({"path":os.path.relpath(fp,P),"sha256":hashlib.sha256(open(fp,"rb").read()).hexdigest(),"bytes":os.path.getsize(fp)})
json.dump({"entries":manifest,"count":len(manifest)},open(os.path.join(P,"PHASE_26_SHA256_MANIFEST.json"),"w"),indent=2)
print(json.dumps(summary,indent=2));print("manifest",len(manifest))
