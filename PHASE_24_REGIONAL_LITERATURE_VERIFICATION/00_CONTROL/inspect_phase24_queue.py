import csv,json,pathlib,collections,hashlib
R=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P23=R/"PHASE_23_SPECIES_LITERATURE_EVIDENCE_REVIEW"
P=P23/"03_REGIONAL_SCREENING"/"PHASE23_REGIONAL_REVIEW_QUEUE.csv"
with P.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
print(json.dumps({"queue_rows":len(rows),"with_doi":sum(bool(x["doi"].strip()) for x in rows),"without_doi":sum(not x["doi"].strip() for x in rows),"with_title":sum(bool(x["title"].strip()) for x in rows),"with_abstract":sum(x["abstract_available"].lower()=="true" for x in rows),"scope":dict(collections.Counter(x["regional_scope_screen"] for x in rows)),"examples":[{"doi":x["doi"],"title":x["title"],"scope":x["regional_scope_screen"],"taxa":x["taxon_names"][:180]} for x in rows[:15]]},ensure_ascii=False,indent=2))
