from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK\02_TEXT_EXTRACTION\PSYCHE_63_64_1956_1957_FULL_TEXT.txt")
t=p.read_text(encoding="utf-8",errors="replace")
pos=t.casefold().find("bahr atibe")
Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK\04_CROSSWALKS\PHASE55_BAHR_ATIBE_CONTEXT.txt").write_text(t[max(0,pos-5000):min(len(t),pos+2000)],encoding="utf-8")
print("position",pos)
