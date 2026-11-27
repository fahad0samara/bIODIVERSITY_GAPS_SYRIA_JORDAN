from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION\00_CONTROL\verify_phase36.py")
s=p.read_text(encoding="utf-8")
old='s += pd.DataFrame(top).to_markdown(index=False)+"\\n\\nThis is a high-priority source investigation signal, not proof that every occurrence is incorrectly georeferenced. Records remain unchanged until verified against collection catalogues or publisher-held locality evidence.\\n"'
new='s += "| Dataset | Records | 35/38 coordinate | Uncertainty >=999999 m |\\n|---|---:|---:|---:|\\n"\nfor row in top:s += f"| {row[\"title\"]} | {row[\"records\"]} | {row[\"coord_35_38\"]} | {row[\"uncertainty_ge_999999\"]} |\\n"\ns += "\\nThis is a high-priority source investigation signal, not proof that every occurrence is incorrectly georeferenced. Records remain unchanged until verified against collection catalogues or publisher-held locality evidence.\\n"'
if old not in s: raise SystemExit("target not found")
p.write_text(s.replace(old,new),encoding="utf-8")
print("Final QA script patched")
