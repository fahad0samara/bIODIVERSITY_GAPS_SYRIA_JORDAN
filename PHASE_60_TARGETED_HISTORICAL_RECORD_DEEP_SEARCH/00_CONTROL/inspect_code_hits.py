import json,pathlib
p=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_60_TARGETED_HISTORICAL_RECORD_DEEP_SEARCH\01_ANALYSIS\text_match_hits.json");h=json.loads(p.read_text(encoding="utf-8"))
seen=set();n=0
for x in h:
 if x["term"].lower() in ["135-c","135 c","135c"]:
  k=(x["file"],x["context"][:120])
  if k in seen:continue
  seen.add(k);print(x["file"],"\n",x["context"][:300],"\n---");n+=1
  if n>=18:break
