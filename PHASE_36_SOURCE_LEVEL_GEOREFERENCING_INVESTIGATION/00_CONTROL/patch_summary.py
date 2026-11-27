from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION\00_CONTROL\summarise_phase36.py")
s=p.read_text(encoding="utf-8")
s=s.replace('coordinateUncertaintyInMeters_source','coordinateUncertaintyInMeters')
p.write_text(s,encoding="utf-8")
print("Patched actual source field names")
