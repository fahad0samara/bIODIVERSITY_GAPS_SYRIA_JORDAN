from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_70_SCIENTIFIC_ATLAS\00_CONTROL\build_phase70_atlas.py")
s=p.read_text(encoding="utf-8")
s=s.replace("for fn,title,cap in [","for fn,title,cap,group in [",1)
p.write_text(s,encoding="utf-8")
print("patched", "for fn,title,cap,group in [" in s)
