from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION\00_CONTROL\run_phase37.py")
s=p.read_text(encoding="utf-8")
s=s.replace('focus[["title","records","coord_35_38","uncertainty_ge_999999"]]','focus[["title_y","records","coord_35_38","uncertainty_ge_999999"]].rename(columns={"title_y":"title"})')
s=s.replace('r.get("homepage")','r.get("homepage_y")')
s=s.replace('r.get("doi")','r.get("doi_y")')
p.write_text(s,encoding="utf-8")
print("Patched focus metadata column references")
