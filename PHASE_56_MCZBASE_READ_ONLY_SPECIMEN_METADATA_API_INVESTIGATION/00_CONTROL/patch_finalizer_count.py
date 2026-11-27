from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION\00_CONTROL\finalize_phase56.py")
s=p.read_text(encoding="utf-8")
s=s.replace('pre_count=len(pre_files)','pre_count=len(pre_files)+sum(1 for q in [REPORTS/"PHASE56_FINAL_QA.json",REPORTS/"PHASE56_SUMMARY.json"] if not q.exists())')
p.write_text(s,encoding="utf-8")
print("patched expected manifest count")
