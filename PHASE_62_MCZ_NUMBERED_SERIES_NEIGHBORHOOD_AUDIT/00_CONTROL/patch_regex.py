from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_62_MCZ_NUMBERED_SERIES_NEIGHBORHOOD_AUDIT\00_CONTROL\run_phase62.py")
lines=p.read_text(encoding="utf-8").splitlines()
new="series_re=re.compile(r'(?<![A-Za-z0-9])(?:\\d{2,3}\\s*-\\s*[a-z]|\\d{2,3}\\.\\s*[a-z]|#\\s*\\d{2,3}(?!\\s*-))(?![A-Za-z0-9])',re.I)"
lines=[new if x.startswith("series_re=") else x for x in lines]
p.write_text("\n".join(lines)+"\n",encoding="utf-8")
print("patched")
