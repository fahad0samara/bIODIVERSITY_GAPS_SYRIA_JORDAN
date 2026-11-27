import csv,os
R=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"
for p in [r"PHASE_24_REGIONAL_LITERATURE_VERIFICATION\04_TAXON_LINKAGE\PHASE24_EXPLICIT_TAXON_NAME_CROSSWALK.csv",r"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE\02_SITE_TAXA\PHASE20_SPECIES_EVIDENCE_BY_CANDIDATE.csv"]:
 with open(os.path.normpath(R+"/"+p.replace(chr(92),"/")),encoding="utf-8-sig",newline="") as f:
  r=csv.DictReader(f);print(p); 
  for i,x in enumerate(r):
   if i<8: print(x.get("scientific_name_in_source"),x.get("taxon_name"),x.get("species_name_field"))
