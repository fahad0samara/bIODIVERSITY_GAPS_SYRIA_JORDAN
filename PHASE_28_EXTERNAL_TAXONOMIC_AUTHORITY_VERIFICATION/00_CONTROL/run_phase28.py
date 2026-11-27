import csv,json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"); P=R/"PHASE_27_UNRESOLVED_TAXON_EVIDENCE_INVESTIGATION"; O=R/"PHASE_28_EXTERNAL_TAXONOMIC_AUTHORITY_VERIFICATION"
for d in ["01_AUTHORITY_VERIFICATION","02_UNRESOLVED_REVIEW","03_REPORTS"]:(O/d).mkdir(parents=True,exist_ok=True)
def H(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
up=[("PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE","PHASE_20_SHA256_MANIFEST.json"),("PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE","PHASE_21_SHA256_MANIFEST.json"),("PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE","PHASE_22_SHA256_MANIFEST.json"),("PHASE_24_REGIONAL_LITERATURE_VERIFICATION","PHASE_24_SHA256_MANIFEST.json"),("PHASE_25_HISTORICAL_EVIDENCE_RECONCILIATION","PHASE_25_SHA256_MANIFEST.json"),("PHASE_26_TAXONOMIC_SYNONYM_RECONCILIATION","PHASE_26_SHA256_MANIFEST.json"),("PHASE_27_UNRESOLVED_TAXON_EVIDENCE_INVESTIGATION","PHASE_27_SHA256_MANIFEST.json")]
checks=[]
for folder,mn in up:
 m=json.loads((R/folder/mn).read_text(encoding="utf-8-sig")); es=m.get("files",m.get("entries",[])); bad=[]
 for e in es:
  p=R/folder/Path(e["path"].replace("\\","/"))
  if not p.exists() or H(p)!=e["sha256"] or ("bytes" in e and p.stat().st_size!=e["bytes"]) or ("size_bytes" in e and p.stat().st_size!=e["size_bytes"]):bad.append(e["path"])
 checks.append({"phase":folder,"entries":len(es),"failures":bad})
if any(x["failures"] for x in checks):raise SystemExit("UPSTREAM_HASH_FAILURE "+json.dumps(checks))
with open(P/"01_NAME_DIAGNOSTICS"/"PHASE27_UNRESOLVED_NAME_DIAGNOSTICS.csv",encoding="utf-8-sig",newline="") as f: src=list(csv.DictReader(f))
if len(src)!=18:raise SystemExit("Input count mismatch: "+str(len(src)))
# status|authority|finding|source URL(s)|strength|scope note
raw=[
("Stenopterus atricornis","SPECIES_NAME_SUPPORTED","Pic, 1891","Distinct species; Adlbauer 1988 rejects treatment as aberration of S. rufus.","https://www.cerambyx.uochb.cz/stenopterus_atricornis.php; https://cerambyx.uochb.cz/assets/pdf/adlbauer_1988_turkey.pdf","HIGH","Name supported; Syrian locality not independently re-verified."),
("Pogonocherus barbarae","SPECIES_NAME_SUPPORTED","Rapuzzi & Sama, 2012","Original description: P. barbarae n. sp.; type material from Hatay, Türkiye.","https://cerambyx.uochb.cz/assets/pdf/rapuzzi_sama_2012_new_taxa_from_eastern_mediterranean.pdf","HIGH","Type locality does not disprove the separate historical Syrian report; specimen/locality review remains."),
("Mauremys caspica","ACCEPTED_NAME_SUPPORTED","Gmelin, 1774","ITIS current standing valid; Testudo caspica listed synonym; NHM accepts Mauremys caspica.","https://www.itis.gov/servlet/SingleRpt/SingleRpt?search_topic=TSN&search_value=551928; https://www.nhm.ac.uk/our-science/data/uk-species/taxon?tvk=NHMSYS0000080226","HIGH","Do not conflate with M. rivulata."),
("Asaccus elisae","ACCEPTED_NAME_SUPPORTED","Werner, 1896","Reptile Database treats Asaccus elisae as species; lists Phyllodactylus elisae and P. eugeniae in synonymy.","https://reptile-database.reptarium.cz/Asaccus/elisae","HIGH","Name supported; distribution is not site-level evidence."),
("Cyrtopodion scaber","UNRESOLVED_HISTORICAL_COMBINATION","Heyden, 1827; original combination needs confirmation","Middle Eastern Cyrtopodion taxonomy has generic rearrangements; exact source string not adjudicated by available authority pages.","https://www.biotaxa.org/Zootaxa/article/view/zootaxa.1931.1.2; https://repository.naturalis.nl/pub/318778/ZM1985059010.pdf","MEDIUM","No automatic current-name mapping; obtain original source/specimen and explicit nomenclatural link."),
("Laudakia stellio","ACCEPTED_NAME_SUPPORTED_WITH_CONCEPT_CAVEAT","Linnaeus, 1758","Reptile Database lists species; complex subspecies history. NCBI lists current name but disclaims nomenclatural authority.","https://reptile-database.reptarium.cz/Laudakia/stellio; https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id=118213&mode=Info; https://doi.org/10.1093/zoolinnean/zlab107","HIGH","Do not accept substring candidates picea/salehi/vulgaris as synonyms without specific evidence."),
("Trapelus persicus","ACCEPTED_NAME_REVALIDATED","Blanford, 1881","Reptile Database recognizes species in Syria/Lebanon/Jordan; notes previous synonymization with T. ruderatus and subsequent revalidation.","https://reptile-database.reptarium.cz/Trapelus/persicus","HIGH","Historical synonymy explains legacy name variation."),
("Trapelus pallidus","UNRESOLVED_NAME","Authority not confirmed","Reptile Database search returns T. agnetae and T. mutabilis for this query; no explicit synonym link established.","https://reptile-database.reptarium.cz/advanced_search?common_name=Trapelus+pallidus&submit=Search","LOW","Need original author/year and explicit synonym treatment."),
("Eumeces schneideri","SPELLING_OR_COMBINATION_VARIANT","Daudin, 1802","Reptile Database page uses Eumeces schneiderii and records E. schneideri as historical form; multiple generic combinations occur.","https://reptile-database.reptarium.cz/Eumeces/schneiderii","HIGH","Preserve source spelling pending source-level normalization decision."),
("Varanus griseus","ACCEPTED_NAME_SUPPORTED","Daudin, 1803","Reptile Database recognizes V. griseus; ITIS lists V. terrestris and V. arenarius as junior synonyms.","https://reptile-database.reptarium.cz/front.front/species?genus=varanus&species=griseus; https://www.itis.gov/servlet/SingleRpt/SingleRpt?search_topic=TSN&search_value=1204388; https://www.itis.gov/servlet/SingleRpt/SingleRpt?search_topic=TSN&search_value=1204450","HIGH","Name only; no current occupancy inference."),
("Coluber nummifer","DOCUMENTED_SYNONYM","Reuss, 1834","ITIS identifies Hemorrhois nummifer as valid and Coluber nummifer as synonym.","https://www.itis.gov/servlet/SingleRpt/SingleRpt?search_topic=TSN&search_value=1081688","HIGH","Site linkage requires taxon-key reconciliation."),
("Lacon qatanensis","NEW_SPECIES_DESCRIPTION_SUPPORTED","Kundrata, Mertlik & Németh, 2019","2019 Levant revision describes L. qatanensis sp. nov. from Syria.","https://www.biotaxa.org/Zootaxa/article/view/zootaxa.4679.3.1; https://pubmed.ncbi.nlm.nih.gov/31715944/","HIGH","Description supported; not current occupancy."),
("Lacon safitensis","NEW_SPECIES_DESCRIPTION_SUPPORTED","Kundrata, Mertlik & Németh, 2019","2019 revision describes species from Syria; Plazi treatment provides type locality near Safita.","https://taxon-concept.plazi.org/GgServer/html/213F87D6BE4C0157FF353D2EDE6FF8C6; https://www.biotaxa.org/Zootaxa/article/view/zootaxa.4679.3.1","VERY_HIGH","Primary treatment found; no current occupancy inference."),
("Lacon platiai","NEW_SPECIES_DESCRIPTION_SUPPORTED","Kundrata, Mertlik & Németh, 2019","2019 Levant revision describes L. platiai sp. nov. from Jordan.","https://www.biotaxa.org/Zootaxa/article/view/zootaxa.4679.3.1; https://pubmed.ncbi.nlm.nih.gov/31715944/","HIGH","Description supported; not current occupancy."),
("Lacon tafilensis","NEW_SPECIES_DESCRIPTION_SUPPORTED","Kundrata, Mertlik & Németh, 2019","2019 Levant revision describes L. tafilensis sp. nov. from Jordan.","https://www.biotaxa.org/Zootaxa/article/view/zootaxa.4679.3.1; https://pubmed.ncbi.nlm.nih.gov/31715944/","HIGH","Description supported; not current occupancy."),
("Lacon lithophilus","ACCEPTED_NAME_AND_REGIONAL_REVISION_SUPPORTED","Candèze, 1857","2019 revision reports L. lithophilus from Israel/Jordan and synonymizes L. freidbergi with it.","https://www.biotaxa.org/Zootaxa/article/view/zootaxa.4679.3.1; https://pubmed.ncbi.nlm.nih.gov/31715944/","HIGH","Historical regional evidence only."),
("Lacon graecus","TAXON_NAME_VALID_BUT_LEVANT_RECORDS_REJECTED","Candèze, 1857","2019 revision removes it from Levant fauna because previous Lebanon/Syria reports were misidentifications; L. kapleri synonymized with it.","https://www.biotaxa.org/Zootaxa/article/view/zootaxa.4679.3.1; https://pubmed.ncbi.nlm.nih.gov/31715944/","HIGH","Do not count earlier Levant claims as confirmed regional occurrence."),
("Pelobates syriacus","ACCEPTED_NAME_SUPPORTED","Boettger, 1889","Amphibian Species of the World 6.2 accepts species and lists Syria/Jordan among natural resident countries; documents synonymy.","https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Pelobatidae/Pelobates/Pelobates-syriacus; https://www.itis.gov/servlet/SingleRpt/SingleRpt?search_topic=TSN&search_value=664731","VERY_HIGH","Interpret older records in light of the 2019 split of P. balcanicus.")
]
D={x[0].casefold():x for x in raw}; rows=[]
for s in src:
 n=s["scientific_name_in_source"];x=D.get(n.casefold())
 if not x:raise SystemExit("Missing adjudication "+n)
 rows.append({"source_id":s["source_id"],"scientific_name_in_source":n,"external_verification_status":x[1],"authority_or_authorship":x[2],"authority_finding":x[3],"authority_source_urls":x[4],"evidence_strength":x[5],"scope_and_interpretation":x[6],"phase27_triage_status":s.get("phase27_triage_status",""),"phase20_exact_site_match_rows":s.get("phase20_exact_site_match_rows","0"),"site_linkage_decision":"NO_AUTOMATIC_SITE_LINKAGE","verification_date_utc":datetime.now(timezone.utc).date().isoformat()})
fields=list(rows[0]); reg=O/"01_AUTHORITY_VERIFICATION"/"PHASE28_EXTERNAL_AUTHORITY_REGISTER.csv"
with open(reg,"w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
review=[x for x in rows if x["external_verification_status"] in ("UNRESOLVED_HISTORICAL_COMBINATION","UNRESOLVED_NAME","SPELLING_OR_COMBINATION_VARIANT","TAXON_NAME_VALID_BUT_LEVANT_RECORDS_REJECTED")]
rq=O/"02_UNRESOLVED_REVIEW"/"PHASE28_MANUAL_REVIEW_QUEUE.csv"
with open(rq,"w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(review)
counts={}
for x in rows:counts[x["external_verification_status"]]=counts.get(x["external_verification_status"],0)+1
summary={"phase":28,"input_rows":len(src),"authority_register_rows":len(rows),"manual_review_rows":len(review),"status_counts":counts,"upstream_checks":checks,"status":"PASS_WITH_SCOPE_LIMITATIONS","limitations":["Name verification is not specimen re-identification or current occupancy evidence.","No fuzzy matching or automatic site linkage.","Cyrtopodion scaber and Trapelus pallidus remain unresolved; Eumeces schneideri requires spelling/combination review.","Lacon graecus is not accepted as Levant occurrence evidence by the 2019 revision."]}
(O/"03_REPORTS"/"PHASE28_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
report="""# Phase 28 — External Taxonomic Authority Verification

Status: PASS_WITH_SCOPE_LIMITATIONS

All 18 Phase27 review/unresolved names were checked against external taxonomic authority pages and primary taxonomic revisions. Per-name URLs and decision bases are stored in PHASE28_EXTERNAL_AUTHORITY_REGISTER.csv.

Key findings:
- Species names supported externally include Laudakia stellio, Mauremys caspica, Asaccus elisae, Trapelus persicus, Varanus griseus and Pelobates syriacus.
- Coluber nummifer is documented as a synonym of Hemorrhois nummifer.
- Eumeces schneideri remains a spelling/combination review case; the authority page uses Eumeces schneiderii.
- Lacon qatanensis, L. safitensis, L. platiai and L. tafilensis are described in the 2019 Levant revision.
- Lacon lithophilus is supported; L. freidbergi is synonymized with it.
- Lacon graecus is removed from the Levant fauna because previous Lebanon/Syria reports were misidentifications.
- Cyrtopodion scaber and Trapelus pallidus remain unresolved.
- Stenopterus atricornis and Pogonocherus barbarae have taxonomic support. The latter's type material is from Hatay, Türkiye; this neither confirms nor disproves the separate historical Syrian report.

Seven upstream manifests (20, 21, 22, 24, 25, 26, 27) were verified before output creation. No upstream files were modified.

Taxonomic verification is not specimen re-identification, georeferencing, occupancy confirmation, or evidence of current persistence. No candidate-site linkage, field priority, or conservation status was changed.
"""
(O/"03_REPORTS"/"PHASE_28_REPORT.md").write_text(report,encoding="utf-8")
items=[O/"00_CONTROL"/"run_phase28.py",reg,rq,O/"03_REPORTS"/"PHASE28_SUMMARY.json",O/"03_REPORTS"/"PHASE_28_REPORT.md"]
entries=[{"path":p.relative_to(O).as_posix(),"bytes":p.stat().st_size,"sha256":H(p)} for p in items]
(O/"PHASE_28_SHA256_MANIFEST.json").write_text(json.dumps({"phase":28,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},ensure_ascii=False,indent=2),encoding="utf-8")
bad=[e["path"] for e in entries if H(O/e["path"])!=e["sha256"] or (O/e["path"]).stat().st_size!=e["bytes"]]
if bad:raise SystemExit("OUTPUT_HASH_FAILURE "+str(bad))
print(json.dumps({"phase":28,"status":summary["status"],"rows":len(rows),"manual_review_rows":len(review),"status_counts":counts,"upstream_manifests_verified":len(checks),"upstream_entries_verified":sum(x["entries"] for x in checks),"output_manifest_entries":len(entries),"output_hash_failures":bad,"folder":str(O)},ensure_ascii=False,indent=2))
