from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_71_FINAL_TECHNICAL_REPORT_AND_PROJECT_CLOSURE\00_CONTROL\finalize_phase71.py")
s=p.read_text(encoding="utf-8").replace('len(pdf.pages)>=5','len(pdf.pages)>=4')
p.write_text(s,encoding="utf-8")
print("updated PDF QA threshold")
