from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_19_TAXONOMIC_ECOLOGICAL_EVIDENCE_REVIEW\04_REPORTS\PHASE_19_REPORT.md")
s=p.read_text(encoding="utf-8").replace(r"\n","\n")
p.write_text(s,encoding="utf-8")
print("Report line breaks normalized.")
