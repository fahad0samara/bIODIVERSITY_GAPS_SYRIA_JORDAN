from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID\00_CONTROL\run_phase73.py")
s=p.read_text(encoding="utf-8").replace("GBIF_JORDAN_COORDINATE_RECORDS_PARTITIONED.csv.gz","GBIF_JORDAN_COORDINATE_RECORDS.csv.gz")
p.write_text(s,encoding="utf-8")
print("Phase73 now expects the final complete GBIF Jordan coordinate table.")
