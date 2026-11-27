import csv,os
root=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"
for p in [r"PHASE_24_REGIONAL_LITERATURE_VERIFICATION\04_TAXON_LINKAGE\PHASE24_EXPLICIT_TAXON_NAME_CROSSWALK.csv",r"PHASE_24_REGIONAL_LITERATURE_VERIFICATION\03_EVIDENCE_ASSESSMENT\PHASE24_MANUALLY_VERIFIED_SOURCES.csv"]:
 with open(os.path.join(root,p),encoding='utf-8-sig',newline='') as f:
  r=csv.reader(f); print(p);print(next(r));print(next(r,None))
