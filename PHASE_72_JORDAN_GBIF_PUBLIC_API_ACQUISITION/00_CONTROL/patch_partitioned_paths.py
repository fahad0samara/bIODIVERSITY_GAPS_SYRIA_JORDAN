from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION\00_CONTROL\acquire_jordan_partitioned.py")
s=p.read_text(encoding="utf-8")
s=s.replace('"GBIF_JORDAN_API_PAGES.jsonl.gz"','"GBIF_JORDAN_API_PAGES_PARTITIONED.jsonl.gz"')
s=s.replace('"GBIF_JORDAN_COORDINATE_RECORDS.csv.gz"','"GBIF_JORDAN_COORDINATE_RECORDS_PARTITIONED.csv.gz"')
s=s.replace('for z in [raw,rawtmp,csvout,csvtmp]:\n if z.exists():z.unlink()','for z in [rawtmp,csvtmp]:\n if z.exists():z.unlink()')
p.write_text(s,encoding="utf-8")
print("patched partitioned filenames")
