import csv,pathlib
R=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
p=R/"PHASE_23_SPECIES_LITERATURE_EVIDENCE_REVIEW"/"03_REGIONAL_SCREENING"/"PHASE23_REGIONAL_REVIEW_QUEUE.csv"
with p.open(encoding="utf-8-sig",newline="") as f:rows=list(csv.DictReader(f))
terms=["Longhorn Beetles","Recent observations on the herpetofauna of Syria","Zoogeography of the amphibians and reptiles of Syria","Amphibians and reptiles of the Badia region","Diversity, Threats, and Conservation","Distribution and ecology of lizards in Jordan","The Jordanian herpetofauna as a zoogeographic indicator","On a collection of amphibians and reptiles made by J. Klapperich"]
for t in terms:
 hits=[r for r in rows if t.lower() in (r.get("citation","")+" "+r.get("title","")).lower()]
 print("\n",t,len(hits))
 for x in hits[:4]:print(x["dedup_key"],x["citation"][:220])
