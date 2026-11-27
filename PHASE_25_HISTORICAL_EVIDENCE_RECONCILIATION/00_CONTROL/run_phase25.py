import os,csv,json,hashlib,re,collections
R=r"C:/Users/fahad/Documents/BIODIVERSITY_GAPS_SYRIA_JORDAN"; P=R+"/PHASE_25_HISTORICAL_EVIDENCE_RECONCILIATION"
for d in ["00_CONTROL","01_TAXON_CROSSWALK","02_SITE_RECONCILIATION","03_COUNTRY_EVIDENCE","04_REPORTS"]:os.makedirs(os.path.join(P,d),exist_ok=True)
def read(p):
 with open(os.path.normpath(R+"/"+p.replace(chr(92),"/")),encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def write(p,rows):
 if rows:
  target=os.path.join(P,p.replace(chr(92)*2,chr(92))); os.makedirs(os.path.dirname(target),exist_ok=True);
  target=os.path.normpath(P+"/"+p.replace(chr(92),"/")); os.makedirs(os.path.dirname(target),exist_ok=True);
p24=r"PHASE_24_REGIONAL_LITERATURE_VERIFICATION"
cross=read(p24+r"\04_TAXON_LINKAGE\PHASE24_EXPLICIT_TAXON_NAME_CROSSWALK.csv"); claims=read(p24+r"\03_EVIDENCE_ASSESSMENT\PHASE24_SOURCE_EVIDENCE_CLAIMS.csv")
site=read(r"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE\02_SITE_TAXA\PHASE20_SPECIES_EVIDENCE_BY_CANDIDATE.csv");summ=read(r"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE\01_SPATIAL_LINKAGE\PHASE20_CANDIDATE_LINKAGE_SUMMARY.csv")
def norm(s):return re.sub(r"[^a-z0-9 ]","",re.sub(r"\\s+"," ",(s or "").lower().strip()))
by=collections.defaultdict(list)
for s in site:by[norm(s.get("species_name_field") or s.get("taxon_name"))].append(s)
out=[]
for x in cross:
 m=by.get(norm(x.get('scientific_name_in_source')),[])
 out.append({**x,'phase20_exact_name_site_matches':len(m),'matched_candidate_ids':';'.join(sorted(set(a['candidate_id'] for a in m))),'matched_phase20_taxon_keys':';'.join(sorted(set(a['taxon_key'] for a in m))),'reconciliation_status':'EXACT_LITERAL_NAME_MATCH_TO_PHASE20' if m else 'NO_EXACT_MATCH_REVIEW_SYNONYM_OR_NAME_VARIANT','interpretation':'historical cross-link only; no current occupancy inference'})
write(r"01_TAXON_CROSSWALK\PHASE25_SOURCE_NAME_TO_PHASE20_EXACT_CROSSWALK.csv",out)
links=[]
for x in out:
 for m in by.get(norm(x.get('scientific_name_in_source')),[]):
  links.append({'source_id':x['source_id'],'source_taxon_name':x['scientific_name_in_source'],'candidate_id':m['candidate_id'],'phase20_taxon_key':m['taxon_key'],'phase20_taxon_name':m['taxon_name'],'records':m['occurrence_records_in_polygon'],'first_year':m['first_record_year'],'last_year':m['last_record_year'],'country_scope':x['country_scope'],'claim_scope':x['claim_scope'],'match_basis':'EXACT_LITERAL_NAME','caveat':'historical literature and GBIF evidence do not establish current occupancy'})
write(r"02_SITE_RECONCILIATION\PHASE25_EXACT_MATCH_SOURCE_TAXON_SITE_LINKS.csv",links)
sites=[]
for s in summ:
 cid=s['candidate_id']; l=[a for a in links if a['candidate_id']==cid]
 sites.append({'candidate_id':cid,'candidate_role':s['candidate_role'],'phase20_records':s['matched_occurrence_records'],'phase20_taxa':s['unique_taxon_keys'],'exact_historical_link_rows':len(l),'source_ids':';'.join(sorted(set(a['source_id'] for a in l))),'taxa':';'.join(sorted(set(a['source_taxon_name'] for a in l))),'assessment':'exact name only; no match does not indicate historical absence'})
write(r"02_SITE_RECONCILIATION\PHASE25_SITE_SUMMARY.csv",sites);write(r"03_COUNTRY_EVIDENCE\PHASE25_SOURCE_CLAIMS_CONTEXT.csv",claims)
summary={'phase':25,'name':'Historical Evidence Reconciliation and Candidate-Site Taxon Validation','status':'PASS_WITH_SCOPE_LIMITATIONS','crosswalk_rows':len(out),'exact_name_match_rows':sum(bool(x['phase20_exact_name_site_matches']) for x in out),'unmatched_rows':sum(not bool(x['phase20_exact_name_site_matches']) for x in out),'site_taxon_source_links':len(links),'candidate_sites':len(sites),'sites_with_historical_exact_links':sum(bool(x['exact_historical_link_rows']) for x in sites),'source_claims_preserved':len(claims),'limitations':['Only literal normalized scientific name matching; no fuzzy matching.','Source-level evidence claims kept distinct from site-level evidence.','No locality georeferencing or inference of current occupancy.','Unmatched taxa may require synonym or expert review.','No field sites approved.']}
json.dump(summary,open(os.path.join(P,'04_REPORTS','PHASE25_SUMMARY.json'),'w'),indent=2)
open(os.path.join(P,'04_REPORTS','PHASE_25_REPORT.md'),'w',encoding='utf-8').write('# Phase 25\n\nStatus: PASS_WITH_SCOPE_LIMITATIONS\n\nExact literal-name reconciliation only between the Phase 24 name crosswalk and Phase 20 site taxa. No fuzzy matching, site georeferencing, or current occupancy inference. Source-level claims preserved separately. Unmatched names require synonym/expert review; candidates remain unapproved.\n\n'+json.dumps(summary,indent=2))
manifest=[]
for b,ds,fs in os.walk(P):
 for f in fs:
  if f.endswith('MANIFEST.json'):continue
  fp=os.path.join(b,f);manifest.append({'path':os.path.relpath(fp,P),'sha256':hashlib.sha256(open(fp,'rb').read()).hexdigest(),'bytes':os.path.getsize(fp)})
json.dump({'entries':manifest,'count':len(manifest)},open(os.path.join(P,'PHASE_25_SHA256_MANIFEST.json'),'w'),indent=2)
print(json.dumps(summary,indent=2));print('manifest entries',len(manifest))


