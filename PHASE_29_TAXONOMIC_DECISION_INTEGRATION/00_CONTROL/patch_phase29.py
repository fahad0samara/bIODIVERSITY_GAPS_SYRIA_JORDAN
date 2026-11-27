from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_29_TAXONOMIC_DECISION_INTEGRATION\00_CONTROL\run_phase29.py")
s=p.read_text(encoding="utf-8")
old='''items=[OUT/"00_CONTROL"/"run_phase29.py",OUT/"01_INTEGRATED_DECISIONS"'''
new='''items=[OUT/"00_CONTROL"/"run_phase29.py",OUT/"00_CONTROL"/"patch_phase29.py",OUT/"01_INTEGRATED_DECISIONS"'''
if old not in s: raise SystemExit("manifest item pattern not found")
p.write_text(s.replace(old,new,1),encoding="utf-8")
print("Manifest updated to include all phase control scripts.")
