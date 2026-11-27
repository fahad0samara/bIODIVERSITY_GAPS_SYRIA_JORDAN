from pathlib import Path
f=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_12_MONITORING_DESIGN_FRAMEWORK\00_CONTROL\run_phase12.py")
s=f.read_text(encoding="utf-8")
s=s.replace(r"\n  score=weighted.sum", "\n  score=weighted.sum")
f.write_text(s,encoding="utf-8")
print("FIXED_LINEBREAK", "weighted=ranks.mul(pd.Series(weights),axis=1)\n  score=weighted.sum" in s)
