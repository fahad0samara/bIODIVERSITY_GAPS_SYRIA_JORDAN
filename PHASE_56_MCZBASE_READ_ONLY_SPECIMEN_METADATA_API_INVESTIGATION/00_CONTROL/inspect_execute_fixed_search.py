from pathlib import Path
import re,json
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
p=root/"01_PUBLIC_SOURCE_CODE"/"specimens__component__search.cfc";t=p.read_text(encoding="utf-8",errors="replace")
m=re.search(r'<cffunction\b(?=[^>]*\bname\s*=\s*["\']executeFixedSearch["\'])[^>]*>',t,re.I)
end=t.find("</cffunction>",m.end());body=t[m.start():end+13]
args=re.findall(r'<cfargument\b[^>]*>',body,re.I)
form=(root/"03_RECORD_RESPONSES"/"KEITH_CHRISTIANSON_FORMICIDAE.html").read_text(encoding="utf-8",errors="replace")
names=sorted(set(re.findall(r'<input[^>]+name=["\']([^"\']+)["\']',form,re.I)))
selects=sorted(set(re.findall(r'<select[^>]+name=["\']([^"\']+)["\']',form,re.I)))
result={"function_tag":m.group(0),"arguments":args,"form_input_names":names,"form_select_names":selects,"function_excerpt":body[:12000]}
(root/"01_PUBLIC_SOURCE_CODE"/"PHASE56_EXECUTE_FIXED_SEARCH_SIGNATURE.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print("ARGS",len(args),[re.search(r'name=["\']([^"\']+)',x,re.I).group(1) for x in args])
print("INPUTS",names)
print("SELECTS",selects)
