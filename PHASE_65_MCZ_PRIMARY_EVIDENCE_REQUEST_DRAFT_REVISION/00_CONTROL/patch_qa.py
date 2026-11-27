from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_65_MCZ_PRIMARY_EVIDENCE_REQUEST_DRAFT_REVISION\00_CONTROL\run_phase65.py")
s=p.read_text(encoding="utf-8").replace('"no coordinate estimate"','"new coordinate estimate"')
p.write_text(s,encoding="utf-8")
print("QA term corrected")
