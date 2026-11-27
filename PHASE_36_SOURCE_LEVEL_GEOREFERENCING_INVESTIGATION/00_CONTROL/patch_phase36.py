from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION\00_CONTROL\run_phase36.py")
s=p.read_text(encoding="utf-8")
old='  rel=e.get("path",e.get("file","")).replace("\\\\","/");p=base/rel'
new='  rel=e.get("path",e.get("file","")).replace("\\\\","/"); rel=rel[len(base.name)+1:] if rel.startswith(base.name+"/") else rel; p=base/rel'
print("old found",old in s)
if old not in s: raise SystemExit("Patch target not found")
p.write_text(s.replace(old,new),encoding="utf-8")
