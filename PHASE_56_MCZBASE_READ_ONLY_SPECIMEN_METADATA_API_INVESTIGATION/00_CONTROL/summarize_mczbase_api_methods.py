from pathlib import Path
import re,json
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION\01_PUBLIC_SOURCE_CODE")
for fn in ["specimens__component__search.cfc","agents__component__search.cfc","localities__component__search.cfc"]:
 t=(root/fn).read_text(encoding="utf-8",errors="replace")
 print("\nFILE",fn)
 for m in re.finditer(r'<cffunction\b[^>]*>',t,re.I):
  tag=m.group(0);nm=re.search(r'name\s*=\s*["\']([^"\']+)',tag,re.I);ac=re.search(r'access\s*=\s*["\']([^"\']+)',tag,re.I)
  if ac and ac.group(1).lower()=="remote":
   name=nm.group(1) if nm else ""
   end=t.find("</cffunction>",m.end());body=t[m.start():end+13 if end>=0 else m.end()+1000]
   args=re.findall(r'<cfargument\b[^>]*>',body,re.I)
   print(name,"ARGS", " ; ".join(args[:10]))
