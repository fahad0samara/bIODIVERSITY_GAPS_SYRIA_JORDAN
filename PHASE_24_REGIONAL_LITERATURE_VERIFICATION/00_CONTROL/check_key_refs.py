import csv,pathlib,collections,json
R=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_23_SPECIES_LITERATURE_EVIDENCE_REVIEW"/"03_REGIONAL_SCREENING"/"PHASE23_REGIONAL_REVIEW_QUEUE.csv"
with P.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
terms=["Disi","Bohme","Böhme","Badia","Dibbeen","herpetofauna","lizard fauna","gastropods of Jordan","Lacon","Syria"]
for t in terms:
 hits=[r for r in rows if t.lower() in (r.get("citation","")+" "+r.get("title","")).lower()]
 print("\nTERM",t,"COUNT",len(hits))
 for x in hits[:6]:print(x["dedup_key"],x["citation"][:240])
