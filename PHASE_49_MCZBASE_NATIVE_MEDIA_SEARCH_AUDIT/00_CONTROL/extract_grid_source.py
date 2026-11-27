from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT\03_TARGETED_SEARCH_TESTS\relation_843621_with_id.html")
l=p.read_text(encoding="utf-8",errors="replace").splitlines()
out="\n".join(f"{i+1}: {l[i]}" for i in range(1155,1188))
Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT\02_FORM_SCHEMA\media_grid_source.txt").write_text(out,encoding="utf-8")
print(out.encode("ascii","backslashreplace").decode("ascii"))
