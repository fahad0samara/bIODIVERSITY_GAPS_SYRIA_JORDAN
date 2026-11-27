from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT\02_FORM_SCHEMA\shared_scripts.js")
lines=p.read_text(encoding="utf-8",errors="replace").splitlines()
out="\n".join(f"{i+1}: {lines[i]}" for i in range(1414,1445))
Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT\02_FORM_SCHEMA\catalog_autocomplete_code.txt").write_text(out,encoding="utf-8")
print(out.encode("ascii","backslashreplace").decode("ascii"))
