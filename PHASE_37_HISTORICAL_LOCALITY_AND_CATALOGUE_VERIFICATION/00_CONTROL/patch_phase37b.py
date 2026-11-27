from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION\00_CONTROL\run_phase37.py")
s=p.read_text(encoding="utf-8")
s=s.replace('"dataset_title":r.title','"dataset_title":r.title_y')
p.write_text(s,encoding="utf-8")
print("Patched dataset title field")
