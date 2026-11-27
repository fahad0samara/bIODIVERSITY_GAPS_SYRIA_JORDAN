from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION\00_CONTROL\extract_ntnu_dwca.py")
s=p.read_text(encoding="utf-8")
s=s.replace('delim=core.attrib.get("fieldsTerminatedBy","\\t");enc=core.attrib.get("encoding","UTF-8")','delim=core.attrib.get("fieldsTerminatedBy","\\t");delim="\\t" if delim=="\\\\t" else delim;enc=core.attrib.get("encoding","UTF-8")')
s=s.replace(',low_memory=False)',',engine="python")')
p.write_text(s,encoding="utf-8")
print("Patched delimiter and parser engine")
