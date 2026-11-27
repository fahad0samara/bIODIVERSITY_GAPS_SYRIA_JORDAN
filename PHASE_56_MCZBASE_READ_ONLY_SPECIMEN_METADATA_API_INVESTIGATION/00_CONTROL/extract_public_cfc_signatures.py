from pathlib import Path
import re
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION\01_PUBLIC_SOURCE_CODE")
for fn,names in [("specimens__component__public.cfc",["getSummaryHeaderHTML","getLocalityHTML","getMetaHTML","getCollectorsDetailHTML","getHistoryHTML","getMediaCounts","getIdentifiersHTML","getTransactionsHTML"]),("specimens__component__search.cfc",["getCatalogedItemAutocompleteMeta","getCollectingEventAutocompleteMeta","getLocalityAutocompleteMeta"]),("specimens__Specimen.cfm",[]),("guid__handler.cfm",[])]:
 p=root/fn;t=p.read_text(encoding="utf-8",errors="replace")
 out=[]
 if fn.endswith(".cfc"):
  for name in names:
   m=re.search(r'<cffunction\b(?=[^>]*\bname\s*=\s*["\']'+re.escape(name)+r'["\'])[^>]*>',t,re.I)
   if m:
    end=t.find("</cffunction>",m.end());body=t[m.start():end+13 if end>=0 else m.end()+2000]
    args=re.findall(r'<cfargument\b[^>]*>',body,re.I)
    out.append("FUNCTION "+name+"\n"+m.group(0)+"\n"+"\n".join(args)+"\nBODY:\n"+body[:2500]+"\n"+"="*40)
 else:out.append(t[:15000])
 dest=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION\01_PUBLIC_SOURCE_CODE")/(fn+"_SIGNATURES.txt")
 dest.write_text("\n".join(out),encoding="utf-8")
 print(fn,"extracts",len(out))
