import os,csv,json,hashlib,re,collections
R=r"C:\\Users\\fahad\\Documents\\BIODIVERSITY_GAPS_SYRIA_JORDAN";P=os.path.join(R,"PHASE_27_UNRESOLVED_TAXON_EVIDENCE_INVESTIGATION")
for d in ["00_CONTROL","01_NAME_DIAGNOSTICS","02_EVIDENCE_TRIAGE","03_REPORTS"]:os.makedirs(os.path.join(P,d),exist_ok=True)
def read(p):
 with open(os.path.join(R,p),encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def norm(s):return " ".join(re.sub(r"[^a-z0-9 ]"," ",(s or "").lower()).split())
queue=read(r"PHASE_26_TAXONOMIC_SYNONYM_RECONCILIATION\02_REVIEW_QUEUE\PHASE26_REVIEW_QUEUE.csv")
phase21=read(r"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE\01_TAXONOMY\PHASE21_UNIQUE_TAXON_COLXR_REGISTER.csv")
syn=read(r"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE\01_TAXON_ECOLOGY\PHASE22_TAXON_SYNONYMS.csv")
taxmeta=read(r"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE\01_TAXON_ECOLOGY\PHASE22_TAXON_ECOLOGICAL_METADATA.csv")
dist=read(r"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE\02_DISTRIBUTION_EVIDENCE\PHASE22_SYRIA_JORDAN_REGIONAL_DISTRIBUTION_EVIDENCE.csv")
cross24=read(r"PHASE_24_REGIONAL_LITERATURE_VERIFICATION\04_TAXON_LINKAGE\PHASE24_EXPLICIT_TAXON_NAME_CROSSWALK.csv")
namecols=["source_taxon_name","colxr_match_name","colxr_canonical_name","colxr_species","colxr_genus"]
def indices(rows,cols):
 ix=collections.defaultdict(list)
 for r in rows:
  for c in cols:
   if r.get(c):ix[norm(r[c])].append(r)
 return ix
tix=indices(phase21,namecols);six=indices(syn,["synonym_name","taxon_name"]);mix=indices(taxmeta,["scientific_name","taxon_name"]);dix=indices(dist,["scientific_name","taxon_name","accepted_name"])
out=[]
for q in queue:
 n=q.get("scientific_name_in_source") or q.get("source_taxon_name") or "";k=norm(n)
 hits21=tix.get(k,[]);hits_syn=six.get(k,[]);hits_meta=mix.get(k,[]);hits_dist=dix.get(k,[])
 namevar=[]
 for ix in [tix,six,mix,dix]:
  # retain conservative diagnostic candidate similarity; never accept automatically
  namevar.extend((key,rows) for key,rows in ix.items() if key and (key in k or k in key) and key!=k and len(key)>4)
 candidates=[]
 for key,rs in namevar[:30]:
  candidates.append({"candidate_name":key,"source":"register_or_phase22_index","rows":len(rs),"match_rule":"substring diagnostic only; not accepted"})
 status="UNRESOLVED"
 if hits21:status="PHASE21_NAME_HIT_REVIEW"
 elif hits_syn:status="PHASE22_SYNONYM_NAME_HIT_REVIEW"
 elif hits_meta or hits_dist:status="PHASE22_METADATA_OR_DISTRIBUTION_HIT_REVIEW"
 r=dict(q);r.update({"phase21_name_hit_count":len(hits21),"phase22_synonym_hit_count":len(hits_syn),"phase22_ecological_metadata_hit_count":len(hits_meta),"phase22_distribution_hit_count":len(hits_dist),"diagnostic_candidate_names":";".join(sorted(set(c["candidate_name"] for c in candidates))),"diagnostic_candidates_json":json.dumps(candidates,ensure_ascii=False),"phase27_triage_status":status,"decision":"REVIEW_ONLY_NO_AUTOMATIC_ACCEPTANCE"})
 out.append(r)
fields=list(dict.fromkeys(k for r in out for k in r))
with open(os.path.join(P,"01_NAME_DIAGNOSTICS","PHASE27_UNRESOLVED_NAME_DIAGNOSTICS.csv"),"w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(out)
summary={"phase":27,"unresolved_input_rows":len(queue),"status":"PASS_WITH_SCOPE_LIMITATIONS","triage_counts":{},"scope":"Local data diagnostic triage; no externally verified taxonomic determinations.","limitations":["Substring candidates are diagnostics only, not accepted matches.","No external expert verification or online taxonomic authority adjudication performed.","No georeferencing or current occupancy inference.","Source records remain separate from candidate site occupancy."]}
for r in out:summary["triage_counts"][r["phase27_triage_status"]]=summary["triage_counts"].get(r["phase27_triage_status"],0)+1
json.dump(summary,open(os.path.join(P,"03_REPORTS","PHASE27_SUMMARY.json"),"w"),indent=2);open(os.path.join(P,"03_REPORTS","PHASE_27_REPORT.md"),"w",encoding="utf-8").write("# Phase 27 — Unresolved Taxon Evidence Investigation\n\nStatus: PASS_WITH_SCOPE_LIMITATIONS\n\n"+json.dumps(summary,indent=2))
manifest=[]
for b,ds,fs in os.walk(P):
 for f in fs:
  if f.endswith("MANIFEST.json"):continue
  fp=os.path.join(b,f);manifest.append({"path":os.path.relpath(fp,P),"sha256":hashlib.sha256(open(fp,"rb").read()).hexdigest(),"bytes":os.path.getsize(fp)})
json.dump({"entries":manifest,"count":len(manifest)},open(os.path.join(P,"PHASE_27_SHA256_MANIFEST.json"),"w"),indent=2)
print(json.dumps(summary,indent=2));print("manifest entries",len(manifest))
