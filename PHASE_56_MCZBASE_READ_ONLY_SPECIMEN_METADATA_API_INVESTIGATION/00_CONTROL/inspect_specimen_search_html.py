from pathlib import Path
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION\02_READ_ONLY_ENDPOINT_TESTS")
files=["EVENT_SPECIMEN_SEARCH.html","LOCALITY_SPECIMEN_SEARCH.html","KEITH_CHRISTIANSON_FORMICIDAE.html","KENNETH_CHRISTIANSEN_FORMICIDAE.html"]
terms=["result_id","executeFixedSearch","search.cfc","collector_agent_id","Formicidae","specimenSearchResults","searchId1"]
for fn in files:
 p=root/fn
 if not p.exists():continue
 t=p.read_text(encoding="utf-8",errors="replace")
 print("\nFILE",fn,"length",len(t))
 for term in terms:
  pos=t.casefold().find(term.casefold())
  if pos>=0:print("TERM",term,"CTX",t[max(0,pos-400):min(len(t),pos+1000)].replace("\n"," ")[:1400])
