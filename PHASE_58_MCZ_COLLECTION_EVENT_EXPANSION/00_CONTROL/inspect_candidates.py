import json,pathlib
p=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_58_MCZ_COLLECTION_EVENT_EXPANSION\01_ANALYSIS\regional_context_candidates.json")
c=json.loads(p.read_text())
print("candidates",len(c))
for x in c[:25]:print(x.get("CAT_NUM"),x.get("VERBATIMLOCALITY"),x.get("COLLECTORS"),x.get("VERBATIM_DATE"))
