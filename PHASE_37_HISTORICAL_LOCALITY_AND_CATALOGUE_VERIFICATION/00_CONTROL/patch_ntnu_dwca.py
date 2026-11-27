from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION\00_CONTROL\download_match_ntnu_dwca.py")
s=p.read_text(encoding="utf-8")
s=s.replace('core=root.find("core")','core=root.find("{http://rs.tdwg.org/dwc/text/}core")')
s=s.replace('core.find("files/location")','core.find("{http://rs.tdwg.org/dwc/text/}files/{http://rs.tdwg.org/dwc/text/}location")')
s=s.replace('core.findall("fields/field")','core.findall("{http://rs.tdwg.org/dwc/text/}field")')
p.write_text(s,encoding="utf-8")
print("Patched Darwin Core Archive namespace parsing")
