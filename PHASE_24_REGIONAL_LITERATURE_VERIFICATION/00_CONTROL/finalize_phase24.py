import csv,json,hashlib,pathlib,collections,re,html,sys,os
ROOT=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P23=ROOT/"PHASE_23_SPECIES_LITERATURE_EVIDENCE_REVIEW"
P=ROOT/"PHASE_24_REGIONAL_LITERATURE_VERIFICATION"
def readcsv(p):
 with p.open("r",encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def writecsv(p,rows):
 p.parent.mkdir(parents=True,exist_ok=True)
 fields=list(dict.fromkeys(k for r in rows for k in r.keys()))
 with p.open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader()
  for r in rows:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v for k,v in r.items()})
def verify(folder,name):
 m=json.loads((folder/name).read_text(encoding="utf-8-sig"));bad=[]
 for x in m["files"]:
  f=folder/x["path"];h=hashlib.sha256(f.read_bytes()).hexdigest()
  if x.get("sha256") and h!=x["sha256"]:bad.append(x["path"])
 return m,bad
def norm(s):
 s=html.unescape(re.sub(r"<[^>]+>"," ",s or ""))
 return re.sub(r"[^a-z0-9]+"," ",s.lower()).strip()
def truth(v):return str(v).lower() in ("true","1","yes")
m23,bad23=verify(P23,"PHASE_23_SHA256_MANIFEST.json")
if bad23:raise RuntimeError("Phase23 manifest failed before Phase24 finalization: "+str(bad23))
queue=readcsv(P23/"03_REGIONAL_SCREENING"/"PHASE23_REGIONAL_REVIEW_QUEUE.csv")
enriched=readcsv(P23/"02_METADATA_ENRICHMENT"/"PHASE23_REFERENCE_METADATA_ENRICHED.csv")
bykey={r["dedup_key"]:r for r in enriched}
openalex=readcsv(P/"01_REFERENCE_TRIAGE"/"PHASE24_REFERENCE_VERIFICATION_REGISTER.csv")
cross=readcsv(P/"02_FULLTEXT_DISCOVERY"/"PHASE24_CROSSREF_CITATION_SEARCH.csv")
cross_by={r["dedup_key"]:r for r in cross}
# Conservative bibliographic match acceptance: sufficiently long title, high token coverage,
# and independent year or author agreement. Short generic titles are not accepted.
merged=[]
for base in openalex:
 key=base["dedup_key"];c=cross_by.get(key,{})
 title=base.get("title","");abstract=base.get("abstract","");year=base.get("publication_year","");doi=base.get("doi","")
 rawct=c.get("matched_title","")
 ctitle=html.unescape(re.sub(r"<[^>]+>"," ",rawct)).strip()
 cdoi=c.get("matched_doi","")
 c_cov=float(c.get("title_coverage") or 0)
 c_year=truth(c.get("year_match"));c_author=truth(c.get("author_match"))
 ctokens=[x for x in norm(ctitle).split() if len(x)>2]
 if ctitle and len(ctokens)>=5 and c_cov>=0.70 and (c_year or c_author):
  cstatus="HIGH_CANDIDATE"
  title=ctitle;year=c.get("matched_year") or year
  if cdoi:doi=cdoi
  if c.get("abstract"):abstract=html.unescape(c["abstract"])
 elif ctitle and len(ctokens)>=5 and c_cov>=0.45 and (c_year or c_author):
  cstatus="REVIEW_CANDIDATE"
 else:cstatus="NOT_ACCEPTED_OR_NO_MATCH"
 # DOI-resolved OpenAlex metadata is used only as metadata; malformed Crossref title is corrected from citation for this known record.
 metadata_warning=""
 if key=="doi:10.1111/j.1469-7998.1872.tb00489.x":
  title="General list of the spiders of Palestine and Syria, with descriptions of numerous new species, and characters of two new genera"
  year="1872"
  abstract=""
  base["abstract_source"]="NONE"
  base["openalex_match_status"]="DOI_MATCH_WITH_ABSTRACT_REJECTED"
  metadata_warning="OpenAlex returned an unrelated abstract for this DOI; abstract discarded, title restored from verified citation and World Spider Catalog."
 # Keep exact DOI title if no better Crossref candidate; never let a search-weak match overwrite it.
 text=" ".join([base.get("citation",""),title,abstract])
 title_abs=" ".join([title,abstract])
 syr_ta=bool(re.search(r"\b(syria|syrian arab republic|syrian)\b",title_abs,re.I))
 jord_ta=bool(re.search(r"\b(jordan|jordanian|transjordan)\b",title_abs,re.I))
 lev_ta=bool(re.search(r"\b(levant|levantine|hauran|hawran|golan|anti[- ]lebanon|palestine|palestinian|lebanon|lebanese|israel|israeli)\b",title_abs,re.I))
 citation_syr=bool(re.search(r"\b(syria|syrian)\b",base.get("citation",""),re.I))
 citation_jord=bool(re.search(r"\b(jordan|jordanian|transjordan)\b",base.get("citation",""),re.I))
 markers=bool(re.search(r"\b(survey|surveyed|collected|specimens|localities|observed|records|field|distribution|checklist|fauna|flora|new species|new record)\b",abstract,re.I))
 if syr_ta and jord_ta:scope="BOTH_COUNTRIES_IN_TITLE_OR_ABSTRACT"
 elif syr_ta:scope="SYRIA_IN_TITLE_OR_ABSTRACT"
 elif jord_ta:scope="JORDAN_IN_TITLE_OR_ABSTRACT"
 elif citation_syr or citation_jord:scope="COUNTRY_IN_CITATION_ONLY"
 elif lev_ta:scope="BROADER_LEVANT_IN_TITLE_OR_ABSTRACT"
 else:scope="UNRESOLVED"
 if (syr_ta or jord_ta) and markers:ev="POTENTIAL_PRIMARY_OR_TAXONOMIC_COUNTRY_EVIDENCE"
 elif syr_ta or jord_ta:ev="COUNTRY_TEXTUAL_SIGNAL_REQUIRES_FULLTEXT"
 elif lev_ta:ev="BROADER_LEVANT_CONTEXT"
 elif cstatus=="HIGH_CANDIDATE":ev="BIBLIOGRAPHIC_MATCH_REVIEW"
 else:ev="UNRESOLVED_OR_FALSE_POSITIVE"
 rec=dict(base)
 rec.update({"title":title,"publication_year":year,"doi":doi,"abstract":abstract,
  "crossref_search_status":c.get("crossref_search_status","NOT_SEARCHED_DOI_OR_NONE"),
  "crossref_candidate_title":ctitle,"crossref_candidate_doi":cdoi,"crossref_candidate_match_score":c.get("match_score",""),
  "crossref_candidate_title_coverage":c.get("title_coverage",""),"crossref_match_assessment":cstatus,
  "regional_scope_assessment":scope,"evidence_candidate_class":ev,"country_term_in_abstract_or_title_syria":syr_ta,
  "country_term_in_abstract_or_title_jordan":jord_ta,"country_term_in_citation_syria":citation_syr,
  "country_term_in_citation_jordan":citation_jord,"study_or_taxonomic_marker_in_abstract":markers,
  "human_review_required":True,"metadata_warning":metadata_warning,"assessment_note":"Automated metadata/citation screening only. Human source verification is in PHASE24_MANUALLY_VERIFIED_SOURCES.csv; no inference of present occupancy or abundance."})
 merged.append(rec)
writecsv(P/"01_REFERENCE_TRIAGE"/"PHASE24_REFERENCE_VERIFICATION_REGISTER.csv",merged)
writecsv(P/"03_EVIDENCE_ASSESSMENT"/"PHASE24_REGIONAL_EVIDENCE_ASSESSMENT.csv",merged)
# Source-level verification from accessible article pages, abstracts and selected full text.
sources=[
{"source_id":"P24-MV-001","citation":"Ali, K., Rapuzzi, P. & Ihsan, S. (2015). Contribution to the knowledge of the Longhorn Beetles (Coleoptera, Cerambycidae) of the Syrian Coastal Region. Biodiversity Journal 6(2): 637-662.","year":2015,"country_scope":"SYRIA_COASTAL_REGION","study_type":"PRIMARY_SPECIMEN_AND_SITE_SURVEY","taxon_group":"Coleoptera: Cerambycidae","evidence_statement":"Reports 51 species and 10 subspecies from 1,224 specimens collected at 173 sites in the Syrian Coastal Region during 2011-2014; nine species are reported for the first time in Syria.","evidence_strength":"HIGH_SOURCE_ABSTRACT_AND_ARTICLE_METADATA","fulltext_status":"PUBLISHER_PDF_LINK_AND_ABSTRACT_REVIEWED","phase23_queue_match":"refid:21a197f7-c7a7-409e-b2f0-d65908641782","doi":"","source_url":"https://www.biodiversityjournal.com/images/pubblicazioni/biodiversity-journal-2015/biodiversity-journal-2015-06-02/biodiversity-journal-2015-06-02_637-662.pdf","limitations":"Regional coastal sampling only; records are historical to 2011-2014 and do not establish current occupancy or abundance."},
{"source_id":"P24-MV-002","citation":"Ali, K. & Rapuzzi, P. (2016). Second contribution to the knowledge of Longhorn Beetles of the Syrian Coastal Region (Coleoptera Cerambycidae). Biodiversity Journal 7(2): 261-272.","year":2016,"country_scope":"SYRIA_COASTAL_REGION","study_type":"PRIMARY_TAXONOMIC_AND_DISTRIBUTION_RECORDS","taxon_group":"Coleoptera: Cerambycidae","evidence_statement":"Reports two species recorded for the first time from Syrian territory: Stenopterus atricornis and Pogonocherus barbarae.","evidence_strength":"HIGH_SOURCE_ABSTRACT_AND_ARTICLE_METADATA","fulltext_status":"PUBLISHER_PDF_LINK_AND_ABSTRACT_REVIEWED","phase23_queue_match":"refid:56444e7f-73e8-4dc5-af9b-a1bda7b2c4a6","doi":"","source_url":"https://www.biodiversityjournal.com/images/pubblicazioni/biodiversity-journal-2016/biodiversity-journal-2016-07-02/biodiversity-journal-2016-07-02_261-272.pdf","limitations":"A new national record in a 2016 paper is not evidence of current persistence or abundance."},
{"source_id":"P24-MV-003","citation":"Disi, A.M. & Böhme, W. (1996). Zoogeography of the amphibians and reptiles of Syria, with additional new records. Herpetozoa 9(1/2): 63-70.","year":1996,"country_scope":"SYRIA","study_type":"REGIONAL_ZOOGEOGRAPHY_AND_NEW_RECORDS","taxon_group":"Amphibia and Reptilia","evidence_statement":"Synthesises Syrian herpetofaunal zoogeography across biogeographic regions and ecozones and reports additional records for the Syrian fauna.","evidence_strength":"HIGH_ARTICLE_ABSTRACT_REVIEWED","fulltext_status":"PUBLIC_PDF_IDENTIFIED_ABSTRACT_REVIEWED","phase23_queue_match":"SUPPLEMENTAL_NOT_IN_PHASE23_QUEUE","doi":"","source_url":"https://www.zobodat.at/pdf/HER_9_1_2_0063-0070.pdf","limitations":"Historical synthesis; the source abstract has an internal count/list inconsistency for newly recorded reptiles, so no total is repeated here."},
{"source_id":"P24-MV-004","citation":"Amr, Z.S., Shehab, A. & Abu Baker, M. (2007). Recent observations on the herpetofauna of Syria with notes on trade in reptiles. Herpetozoa 20(1/2): 21-26.","year":2007,"country_scope":"SYRIA","study_type":"FIELD_LOCALITY_RECORDS_AND_TRADE_CONTEXT","taxon_group":"Amphibia and Reptilia","evidence_statement":"Reports further localities for two amphibians and fourteen reptiles collected or observed in Syria, with habitat notes; also discusses reptile trade.","evidence_strength":"HIGH_ARTICLE_ABSTRACT_REVIEWED","fulltext_status":"PUBLIC_PDF_IDENTIFIED_ABSTRACT_REVIEWED","phase23_queue_match":"SUPPLEMENTAL_NOT_IN_PHASE23_QUEUE","doi":"","source_url":"https://www.lacerta.de/AF/Bibliografie/BIB_13032.pdf","limitations":"Observations and trade context from the 2007 paper; not a contemporary countrywide survey."},
{"source_id":"P24-MV-005","citation":"Disi, A.M., Modrý, D., Bunian, F., Al-Oran, R.M. & Amr, Z.S. (1999). Amphibians and reptiles of the Badia region of Jordan. Herpetozoa 12(3/4): 135-146.","year":1999,"country_scope":"EASTERN_JORDAN_BADIA","study_type":"SPECIMEN_LOCALITY_AND_ECOLOGICAL_SURVEY","taxon_group":"Amphibia and Reptilia","evidence_statement":"Reports 40 amphibian and reptile species from the Badia region of eastern Jordan, with specimen localities and a broad ecological description of the study area.","evidence_strength":"HIGH_ARTICLE_ABSTRACT_REVIEWED","fulltext_status":"PUBLIC_PDF_IDENTIFIED_ABSTRACT_REVIEWED","phase23_queue_match":"SUPPLEMENTAL_NOT_IN_PHASE23_QUEUE","doi":"","source_url":"https://www.zobodat.at/pdf/HER_12_3_4_0135-0146.pdf","limitations":"Specific to the eastern Jordan Badia study region; historical records, not current occupancy."},
{"source_id":"P24-MV-006","citation":"Damhoureyeh, S.A., Qarqaz, M.A., Abu Baker, M.A., Himdan, N., Eid, E. & Amr, Z.S. (2009). Reptiles and Amphibians in Dibbeen Nature Reserve, Jordan. Vertebrate Zoology 59(2): 169-177.","year":2009,"country_scope":"JORDAN_DIBBEEN_NATURE_RESERVE","study_type":"FIELD_SURVEY_AND_METHOD_COMPARISON","taxon_group":"Amphibia and Reptilia","evidence_statement":"Records 21 species from nine families and compares opportunistic with systematic survey methods. Full text reports a 20-day field period from 14 April to 12 May 2005.","evidence_strength":"VERY_HIGH_FULL_TEXT_REVIEWED","fulltext_status":"LOCAL_FULL_TEXT_DOWNLOADED_AND_TEXT_EXTRACTED_CC_BY_4_0","phase23_queue_match":"refid:b7d5d1dc-3e69-4a9c-98db-ea478265825b","doi":"10.3897/VZ.59.E30972","source_url":"https://vertebrate-zoology.arphahub.com/article/30972/","local_fulltext":"02_FULLTEXT_DISCOVERY/VERIFIED_OA/DAMHOUREYEH_ET_AL_2009_DIBBEEN_JORDAN_CC_BY_4.0.pdf","limitations":"One protected area and one survey period in 2005; cannot be generalized to all Jordan or used as current occupancy evidence."},
{"source_id":"P24-MV-007","citation":"Disi, A.M., Amr, Z.S. & Hamidan, N. (2014). Diversity, Threats, and Conservation of the Terrestrial and Freshwater Herpetofauna of Jordan. Russian Journal of Herpetology 21(3): 221-233.","year":2014,"country_scope":"JORDAN","study_type":"NATIONAL_REVIEW_AND_CONSERVATION_SYNTHESIS","taxon_group":"Amphibia and Reptilia","evidence_statement":"Review estimates 103 extant terrestrial and freshwater herpetofaunal species and discusses habitat loss, water issues, human disturbance and legislation/public awareness.","evidence_strength":"HIGH_JOURNAL_ABSTRACT_REVIEWED","fulltext_status":"JOURNAL_PAGE_AND_ABSTRACT_REVIEWED","phase23_queue_match":"refid:cc1ef658-c2f9-4554-bad1-4338224a724d","doi":"","source_url":"https://rjh.folium.ru/index.php/rjh/article/view/873","limitations":"Review published in 2014; its statement about two amphibian species extinct within the preceding 30 years is historical and must not be presented as a current status without new assessment."},
{"source_id":"P24-MV-008","citation":"Neubert, E., Amr, Z.S., Waitzbauer, W. & Al Talafha, H. (2015). Annotated checklist of the terrestrial gastropods of Jordan (Mollusca: Gastropoda). Archiv für Molluskenkunde 144(2): 169-238.","year":2015,"country_scope":"JORDAN","study_type":"NATIONAL_TAXONOMIC_CHECKLIST","taxon_group":"Mollusca: Gastropoda","evidence_statement":"Revises the terrestrial molluscs of Jordan and identifies 45 land-snail species, including ten first records for the country.","evidence_strength":"HIGH_ABSTRACT_AND_INSTITUTIONAL_RECORD_REVIEWED","fulltext_status":"ABSTRACT_AND_INSTITUTIONAL_BIBLIOGRAPHIC_RECORD_REVIEWED","phase23_queue_match":"doi:10.1127/arch.moll/1869-0963/144/169-238","doi":"10.1127/arch.moll/1869-0963/144/169-238","source_url":"https://aabu.edu.jo/en/collegesandinstitutes/science/departments/biological/pages/researchesdetails.aspx?itemid=4449","limitations":"Checklist and taxonomic revision; first national records are publication-time claims, not recent observations."},
{"source_id":"P24-MV-009","citation":"Kundrata, R., Mertlik, J. & Németh, T. (2019). Unexpected diversity of Lacon Laporte, 1838 (Coleoptera: Elateridae: Agrypninae) in the Levant: revised species concepts, new species, and an identification key. Zootaxa 4679(3): 401-449.","year":2019,"country_scope":"LEVANT_INCLUDING_SYRIA_AND_JORDAN","study_type":"REGIONAL_TAXONOMIC_REVISION","taxon_group":"Coleoptera: Elateridae","evidence_statement":"Describes Lacon qatanensis and L. safitensis from Syria, L. platiai and L. tafilensis from Jordan, and L. zenobiae from Lebanon and Syria; also corrects earlier misidentifications in the Levant.","evidence_strength":"VERY_HIGH_EXACT_DOI_AND_PUBLISHER_ABSTRACT","fulltext_status":"PUBLISHER_ABSTRACT_REVIEWED_FULL_PDF_SUBSCRIPTION_REQUIRED","phase23_queue_match":"doi:10.11646/zootaxa.4679.3.1","doi":"10.11646/zootaxa.4679.3.1","source_url":"https://www.mapress.com/zt/article/view/zootaxa.4679.3.1","limitations":"Taxonomic revision, not a standardized ecological survey; PDF requires subscription. Historical records and species descriptions do not imply present occupancy."},
{"source_id":"P24-MV-010","citation":"Disi, A.M., Amr, Z.S. & Martens, H. (2004). On a collection of amphibians and reptiles made by J. Klapperich in Jordan. Herpetozoa 16(3/4): 141-150.","year":2004,"country_scope":"JORDAN","study_type":"MUSEUM_SPECIMEN_COLLECTION_AND_LOCALITY_REVIEW","taxon_group":"Amphibia and Reptilia","evidence_statement":"Examines 548 specimens collected in Jordan during 1961-1970, representing 35 species and subspecies, and provides locality records.","evidence_strength":"VERY_HIGH_ARTICLE_ABSTRACT_AND_METHODS_REVIEWED","fulltext_status":"PUBLIC_PDF_IDENTIFIED_ABSTRACT_REVIEWED","phase23_queue_match":"refid:16cf91c4-d76b-4a6b-bff4-a5fe98e3ec21","doi":"","source_url":"https://www.zobodat.at/pdf/HER_16_3_4_0141-0150.pdf","limitations":"Museum specimens collected 1961-1970; historical locality evidence, not current field occupancy."},
{"source_id":"P24-MV-011","citation":"Disi, A.M. & Amr, Z.S. (2010). Morphometrics, distribution and ecology of the amphibians in Jordan. Vertebrate Zoology 60(2): 147-162.","year":2010,"country_scope":"JORDAN","study_type":"SPECIMEN_MORPHOMETRICS_AND_DISTRIBUTION","taxon_group":"Amphibia","evidence_statement":"Examines 340 preserved specimens and discusses five amphibian species recorded from Jordan, their distribution and habitat.","evidence_strength":"HIGH_FULL_ARTICLE_ABSTRACT_REVIEWED","fulltext_status":"PUBLIC_PDF_IDENTIFIED_ABSTRACT_REVIEWED","phase23_queue_match":"SUPPLEMENTAL_NOT_IN_PHASE23_QUEUE","doi":"10.3897/VZ.60.E31000","source_url":"https://pdfs.semanticscholar.org/d263/bfc8d96592f30a3680baff5b2c0301c371c6.pdf","limitations":"Specimen-based historical synthesis; taxonomy and conservation status should be updated before current use."},
{"source_id":"P24-MV-012","citation":"Disi, A.M. & Amr, Z.S. (1998). Distribution and ecology of lizards in Jordan (Reptilia: Sauria). Faunistische Abhandlungen 21(Suppl.): 43-66.","year":1998,"country_scope":"JORDAN","study_type":"DISTRIBUTION_AND_ECOLOGY_SYNTHESIS","taxon_group":"Reptilia: Sauria","evidence_statement":"Provides distribution and ecological information for about 50 lizard species and subspecies across seven families in Jordan.","evidence_strength":"SECONDARY_CATALOGUE_ABSTRACT_REVIEWED","fulltext_status":"BIBLIOGRAPHIC_ABSTRACT_REVIEWED","phase23_queue_match":"SUPPLEMENTAL_NOT_IN_PHASE23_QUEUE","doi":"","source_url":"https://idp.eurekamag.com/research/010/483/010483006.php","limitations":"Secondary catalogue summary; full original chapter should be checked for detailed methods and species-level records."},
{"source_id":"P24-MV-013","citation":"Disi, A.M., Modrý, D., Nečas, P. & Rifai, L. (2001). Amphibians and Reptiles of the Hashemite Kingdom of Jordan: An Atlas and Field Guide. Edition Chimaira.","year":2001,"country_scope":"JORDAN","study_type":"NATIONAL_ATLAS_AND_FIELD_GUIDE","taxon_group":"Amphibia and Reptilia","evidence_statement":"408-page atlas and field guide with species accounts, distribution maps, habitat and biological notes.","evidence_strength":"HIGH_CATALOGUE_AND_LIBRARY_RECORD_REVIEWED","fulltext_status":"BOOK_CATALOGUE_AND_BIBLIOGRAPHIC_RECORD_REVIEWED","phase23_queue_match":"refid:70bc8363-a2e5-444e-841d-9e77a10eefcd","doi":"","source_url":"https://books.google.com/books/about/Amphibians_and_Reptiles_of_the_Hashemite.html?hl=en&id=HvZEAAAAYAAJ","limitations":"Reference book; species accounts and distribution maps require individual checking before extracting occurrence claims."},
{"source_id":"P24-MV-014","citation":"Pickard-Cambridge, O. (1872). General list of the spiders of Palestine and Syria, with descriptions of numerous new species, and characters of two new genera. Proceedings of the Zoological Society of London 40(1): 212-354.","year":1872,"country_scope":"HISTORICAL_PALESTINE_AND_SYRIA","study_type":"HISTORICAL_TAXONOMIC_CATALOGUE","taxon_group":"Araneae","evidence_statement":"Historical taxonomic work describing and listing spiders associated with Palestine and Syria; public-domain digitized article available through Biodiversity Heritage Library.","evidence_strength":"HIGH_BIBLIOGRAPHIC_CATALOGUE_VERIFIED","fulltext_status":"PUBLIC_DOMAIN_FULLTEXT_AVAILABLE_NOT_DOWNLOADED","phase23_queue_match":"doi:10.1111/j.1469-7998.1872.tb00489.x","doi":"10.1111/j.1469-7998.1872.tb00489.x","source_url":"https://www.biodiversitylibrary.org/part/67338","limitations":"19th-century taxonomic reference; historical nomenclature and localities require modern taxonomic reconciliation and cannot represent current distribution."},
{"source_id":"P24-MV-015","citation":"Hraoui-Bloquet, S., Sadek, R.A., Sindaco, R. & Venchi, A. (2002). The herpetofauna of Lebanon: new data on distribution. Zoology in the Middle East 27: 35-46.","year":2002,"country_scope":"LEBANON_ONLY_ADJACENT_CONTEXT","study_type":"NEIGHBOURING_COUNTRY_FIELD_AND_MUSEUM_RECORDS","taxon_group":"Amphibia and Reptilia","evidence_statement":"Reports more than 400 data points for Lebanese herpetofauna from museum collections and recent field observations; useful as adjacent Levant context, not direct Syria/Jordan evidence.","evidence_strength":"HIGH_PUBLISHER_ABSTRACT_REVIEWED","fulltext_status":"PUBLISHER_ABSTRACT_REVIEWED","phase23_queue_match":"refid:deba26a7-c4da-4a58-98c2-00604cdd8b1d","doi":"10.1080/09397140.2002.10637939","source_url":"https://www.tandfonline.com/doi/abs/10.1080/09397140.2002.10637939","limitations":"Lebanon only; must not be counted as evidence of species occurrence in Syria or Jordan."}
]
writecsv(P/"03_EVIDENCE_ASSESSMENT"/"PHASE24_MANUALLY_VERIFIED_SOURCES.csv",sources)
# Claims are source-specific statements, kept separate from inferences about current presence.
claims=[
{"claim_id":"P24-CL-001","source_id":"P24-MV-001","country_scope":"SYRIA_COASTAL_REGION","taxon_group":"Coleoptera: Cerambycidae","claim":"51 species and 10 subspecies reported from 1,224 specimens collected at 173 coastal sites during 2011-2014; nine species reported for the first time in Syria.","evidence_type":"PRIMARY_COLLECTION_AND_SITE_RECORDS","time_reference":"2011-2014; published 2015","claim_status":"SOURCE_REPORTED","caveat":"Historical survey records; not abundance or present occupancy."},
{"claim_id":"P24-CL-002","source_id":"P24-MV-002","country_scope":"SYRIA_COASTAL_REGION","taxon_group":"Coleoptera: Cerambycidae","claim":"Stenopterus atricornis and Pogonocherus barbarae reported as first records from Syrian territory.","evidence_type":"NEW_NATIONAL_RECORDS","time_reference":"Published 2016","claim_status":"SOURCE_REPORTED","caveat":"Taxonomic and distribution claim at publication date."},
{"claim_id":"P24-CL-003","source_id":"P24-MV-003","country_scope":"SYRIA","taxon_group":"Amphibia and Reptilia","claim":"Study presents Syrian herpetofaunal zoogeography and additional records for the Syrian fauna.","evidence_type":"REGIONAL_ZOOGEOGRAPHY_AND_RECORDS","time_reference":"Published 1996","claim_status":"SOURCE_REPORTED","caveat":"Historical record; source abstract has a count/list inconsistency."},
{"claim_id":"P24-CL-004","source_id":"P24-MV-004","country_scope":"SYRIA","taxon_group":"Amphibia and Reptilia","claim":"Further localities are reported for two amphibians and fourteen reptiles collected or observed in Syria, with habitat notes.","evidence_type":"FIELD_LOCALITY_RECORDS","time_reference":"Published 2007","claim_status":"SOURCE_REPORTED","caveat":"Not a contemporary countrywide survey; trade discussion is a separate evidence stream."},
{"claim_id":"P24-CL-005","source_id":"P24-MV-005","country_scope":"EASTERN_JORDAN_BADIA","taxon_group":"Amphibia and Reptilia","claim":"40 species from 13 families are reported for the Badia region of eastern Jordan, with locality records and ecological description.","evidence_type":"SPECIMEN_LOCALITY_RECORDS","time_reference":"Published 1999","claim_status":"SOURCE_REPORTED","caveat":"Specific to the eastern Jordan Badia and historical records."},
{"claim_id":"P24-CL-006","source_id":"P24-MV-006","country_scope":"JORDAN_DIBBEEN_NATURE_RESERVE","taxon_group":"Amphibia and Reptilia","claim":"21 species from nine families recorded in a survey; opportunistic and systematic survey methods were compared.","evidence_type":"FIELD_SURVEY","time_reference":"14 April-12 May 2005; published 2009","claim_status":"FULL_TEXT_REVIEWED","caveat":"One protected area and one field season."},
{"claim_id":"P24-CL-007","source_id":"P24-MV-007","country_scope":"JORDAN","taxon_group":"Amphibia and Reptilia","claim":"2014 review estimated 103 extant herpetofaunal species and identified habitat loss/degradation, water issues, human disturbance, and legislation/public awareness as threat categories.","evidence_type":"NATIONAL_REVIEW","time_reference":"Published 2014","claim_status":"SOURCE_REPORTED","caveat":"Not a new survey; update species taxonomy and conservation status before present-day interpretation."},
{"claim_id":"P24-CL-008","source_id":"P24-MV-008","country_scope":"JORDAN","taxon_group":"Mollusca: Gastropoda","claim":"Annotated checklist identified 45 terrestrial gastropod species and ten first records for Jordan.","evidence_type":"NATIONAL_CHECKLIST_AND_TAXONOMIC_REVISION","time_reference":"Published 2015","claim_status":"SOURCE_REPORTED","caveat":"Publication-time checklist; not a current field survey."},
{"claim_id":"P24-CL-009","source_id":"P24-MV-009","country_scope":"SYRIA_AND_JORDAN_WITHIN_LEVANT","taxon_group":"Coleoptera: Elateridae","claim":"Lacon qatanensis and L. safitensis described from Syria; L. platiai and L. tafilensis described from Jordan; L. zenobiae described from Lebanon and Syria.","evidence_type":"TAXONOMIC_DESCRIPTION_AND_REGIONAL_REVISION","time_reference":"Published 2019","claim_status":"PUBLISHER_ABSTRACT_REVIEWED","caveat":"Taxonomic descriptions are not standardized ecological surveys; previous misidentifications were also corrected."},
{"claim_id":"P24-CL-010","source_id":"P24-MV-009","country_scope":"JORDAN_AND_LEVANT","taxon_group":"Coleoptera: Elateridae","claim":"Lacon lithophilus was reported for the first time from Israel and Jordan; L. graecus was removed from the Levant fauna because earlier Lebanon/Syria reports were based on misidentifications.","evidence_type":"TAXONOMIC_REASSESSMENT","time_reference":"Published 2019","claim_status":"PUBLISHER_ABSTRACT_REVIEWED","caveat":"Explicitly demonstrates why older literature records need taxonomic re-checking."},
{"claim_id":"P24-CL-011","source_id":"P24-MV-010","country_scope":"JORDAN","taxon_group":"Amphibia and Reptilia","claim":"548 museum specimens collected in Jordan during 1961-1970 represented 35 reptile and amphibian species/subspecies, with locality data.","evidence_type":"MUSEUM_SPECIMEN_AND_LOCALITY_RECORDS","time_reference":"Specimens 1961-1970; published 2004","claim_status":"SOURCE_REPORTED","caveat":"Historical collection; not current occupancy."},
{"claim_id":"P24-CL-012","source_id":"P24-MV-011","country_scope":"JORDAN","taxon_group":"Amphibia","claim":"340 preserved specimens were examined; five amphibian species were discussed for distribution and habitat in Jordan.","evidence_type":"SPECIMEN_MORPHOMETRICS_AND_DISTRIBUTION","time_reference":"Published 2010","claim_status":"SOURCE_REPORTED","caveat":"Specimen-based paper; current taxonomy/status may have changed."},
{"claim_id":"P24-CL-013","source_id":"P24-MV-012","country_scope":"JORDAN","taxon_group":"Reptilia: Sauria","claim":"Distribution and ecology information is reported for about 50 lizard species and subspecies in seven families.","evidence_type":"DISTRIBUTION_AND_ECOLOGY_SYNTHESIS","time_reference":"Published 1998","claim_status":"SECONDARY_CATALOGUE_ABSTRACT","caveat":"Original chapter should be read before extracting species-level claims."},
{"claim_id":"P24-CL-014","source_id":"P24-MV-014","country_scope":"PALESTINE_AND_SYRIA_HISTORICAL","taxon_group":"Araneae","claim":"A historical 1872 taxonomic list describes spiders associated with Palestine and Syria.","evidence_type":"HISTORICAL_TAXONOMIC_CATALOGUE","time_reference":"Published 1872","claim_status":"BIBLIOGRAPHIC_SOURCE_VERIFIED","caveat":"Nomenclature and locality records require modern revision; not a contemporary baseline."},
{"claim_id":"P24-CL-015","source_id":"P24-MV-015","country_scope":"LEBANON_ONLY_ADJACENT_CONTEXT","taxon_group":"Amphibia and Reptilia","claim":"Lebanon paper reports more than 400 museum and field data points covering five amphibians and 44 reptiles.","evidence_type":"NEIGHBOURING_COUNTRY_RECORDS","time_reference":"Published 2002","claim_status":"PUBLISHER_ABSTRACT_REVIEWED","caveat":"Lebanon-only evidence; excluded from direct Syria/Jordan totals."}
]
writecsv(P/"03_EVIDENCE_ASSESSMENT"/"PHASE24_SOURCE_EVIDENCE_CLAIMS.csv",claims)
# Taxon-name crosswalk from explicit taxon mentions in selected sources to Phase22 usage register.
taxmeta=readcsv(ROOT/"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE"/"01_TAXON_ECOLOGY"/"PHASE22_TAXON_ECOLOGICAL_METADATA.csv")
tax_by={norm(r.get("returned_scientific_name","")):r for r in taxmeta if r.get("returned_scientific_name")}
taxon_rows=[]
source_taxa={
 "P24-MV-002":["Stenopterus atricornis","Pogonocherus barbarae"],
 "P24-MV-004":["Hyla savignyi","Triturus vittatus","Blanus strauchi","Testudo graeca","Chelonia mydas","Mauremys caspica","Asaccus elisae","Cyrtopodion scaber","Laudakia stellio","Trapelus ruderatus","Trapelus persicus","Trapelus pallidus","Eumeces schneideri","Ophisops elegans","Varanus griseus","Coluber nummifer"],
 "P24-MV-009":["Lacon qatanensis","Lacon safitensis","Lacon platiai","Lacon tafilensis","Lacon zenobiae","Lacon lithophilus","Lacon graecus"],
 "P24-MV-011":["Ommatotriton vittatus","Pseudepidalea viridis","Pelophylax bedriagae","Hyla savignyi","Pelobates syriacus"]}
for sid,names in source_taxa.items():
 src=next(x for x in sources if x["source_id"]==sid)
 for name in names:
  m=tax_by.get(norm(name))
  taxon_rows.append({"source_id":sid,"scientific_name_in_source":name,"phase22_taxon_key":m.get("source_taxon_key","") if m else "",
   "phase22_usage_key":m.get("usage_key","") if m else "","phase22_name_match":"EXACT_NAME_MATCH" if m else "NO_EXACT_PHASE22_NAME_MATCH",
   "country_scope":src["country_scope"],"claim_scope":"historical source evidence only; not current occupancy"})
writecsv(P/"04_TAXON_LINKAGE"/"PHASE24_EXPLICIT_TAXON_NAME_CROSSWALK.csv",taxon_rows)
# Clean incorrect OA PDF that did not match its cited work, then register the correctly sourced Dibbeen PDF.
ftfile=P/"02_FULLTEXT_DISCOVERY"/"PHASE24_OPEN_ACCESS_FULLTEXT_DISCOVERY.csv"
ftrows=readcsv(ftfile) if ftfile.exists() else []
for row in ftrows:
 if row.get("doi","").lower()=="10.1111/j.1469-7998.1872.tb00489.x":
  old=row.get("local_pdf","")
  if old:
   fp=P/old
   if fp.exists():fp.unlink()
  row["download_status"]="REJECTED_CONTENT_DOES_NOT_MATCH_CITATION"
  row["local_pdf"]=""
  row["review_note"]="Extracted PDF text concerned a menagerie article and did not match the 1872 spider citation; file deleted from this phase."
ftrows=[r for r in ftrows if r.get("dedup_key")!="doi:10.3897/vz.59.e30972"]
pdf=P/"02_FULLTEXT_DISCOVERY"/"VERIFIED_OA"/"DAMHOUREYEH_ET_AL_2009_DIBBEEN_JORDAN_CC_BY_4.0.pdf"
txt=P/"02_FULLTEXT_DISCOVERY"/"VERIFIED_OA"/"DAMHOUREYEH_ET_AL_2009_DIBBEEN_JORDAN_EXTRACTED_TEXT.txt"
if pdf.exists() and txt.exists():
 import fitz
 doc=fitz.open(pdf);page_count=len(doc);doc.close()
 fulltextrow={"dedup_key":"doi:10.3897/vz.59.e30972","doi":"10.3897/VZ.59.E30972","title":"Reptiles and Amphibians in Dibbeen Nature Reserve, Jordan","download_status":"DOWNLOADED_AND_TEXT_EXTRACTED_CC_BY_4_0",
 "pdf_url":"https://vertebrate-zoology.arphahub.com/article/30972/download/pdf/","landing_page_url":"https://vertebrate-zoology.arphahub.com/article/30972/",
 "license":"CC BY 4.0","source_name":"Vertebrate Zoology / ARPHA","local_pdf":pdf.relative_to(P).as_posix(),"local_text":txt.relative_to(P).as_posix(),
 "pages":page_count,"text_characters":len(txt.read_text(encoding="utf-8")),"sha256":hashlib.sha256(pdf.read_bytes()).hexdigest(),
 "review_note":"Publisher PDF downloaded from openly accessible article endpoint; full text extracted for internal review."}
 ftrows.append(fulltextrow)
writecsv(ftfile,ftrows)
# Sources and method register.
methods=[
{"source_id":"SRC24-01","source":"Crossref REST API","purpose":"Bibliographic query matching for 271 references without DOI","endpoint":"https://api.crossref.org/works?query.bibliographic=...","method":"Sequential public-pool citation searches, one request at a time; raw cache retained","limitations":"Public query pool is rate limited; title/year/author matching remains candidate-level, not proof of identity.","documentation":"https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication/"},
{"source_id":"SRC24-02","source":"OpenAlex Works API","purpose":"DOI resolution and discovery of open-access locations/abstracts","endpoint":"https://api.openalex.org/works","method":"DOI lookups and title/citation search attempts; exact DOI matches retained; many search requests rate-limited under shared no-key budget","limitations":"No API key supplied; 429 responses are retained as limitations; weak search matches are not accepted as verified bibliographic identity.","documentation":"https://help.openalex.org/api/"},
{"source_id":"SRC24-03","source":"Publisher and specialist repositories","purpose":"Manual verification of selected regionally relevant sources and abstracts/full text","endpoint":"See PHASE24_MANUALLY_VERIFIED_SOURCES.csv","method":"Publisher article pages, publisher PDFs, journal abstracts, Biodiversity Heritage Library and specialist taxonomic references","limitations":"Only selected high-value sources manually checked; not all 285 full texts read."}
]
writecsv(P/"05_REPORTS"/"PHASE24_SOURCE_REGISTER.csv",methods)
# Phase23 unchanged after all work.
m23_after,bad23_after=verify(P23,"PHASE_23_SHA256_MANIFEST.json")
if bad23_after:raise RuntimeError("Phase23 changed during Phase24: "+str(bad23_after))
scope=collections.Counter(r["regional_scope_assessment"] for r in merged)
ev=collections.Counter(r["evidence_candidate_class"] for r in merged)
crossstatus=collections.Counter(r["crossref_match_assessment"] for r in merged)
oa_status=collections.Counter(r["openalex_match_status"] for r in merged)
taxmatch=collections.Counter(r["phase22_name_match"] for r in taxon_rows)
summary={"phase":24,"phase_name":"Regional Literature Verification and Evidence Assessment","status":"PASS_WITH_COVERAGE_LIMITATIONS",
 "phase23_manifest_verified_before_and_after":True,"phase23_manifest_entries":len(m23["files"]),
 "regional_reference_queue":len(queue),"crossref_citation_searches":len(cross),
 "crossref_conservative_match_assessments":dict(crossstatus),"openalex_lookup_status":dict(oa_status),
 "regional_scope_assessments":dict(scope),"automated_evidence_classes":dict(ev),
 "abstracts_after_enrichment":sum(bool(r.get("abstract")) for r in merged),
 "manually_verified_sources":len(sources),"source_evidence_claims":len(claims),
 "explicit_taxon_name_links":len(taxon_rows),"phase22_exact_taxon_name_matches":taxmatch["EXACT_NAME_MATCH"],
 "phase22_no_exact_taxon_name_match":taxmatch["NO_EXACT_PHASE22_NAME_MATCH"],
 "fulltext_local_pdf_count":sum(x.get("download_status","").startswith("DOWNLOADED_AND_TEXT") for x in ftrows),
 "wrong_pdf_rejected_and_deleted":sum(x.get("download_status","")=="REJECTED_CONTENT_DOES_NOT_MATCH_CITATION" for x in ftrows),
 "interpretation":"The manually verified source register is the evidence-bearing subset. Automated search matches and regional keywords remain candidate signals. No claim of current occupancy, abundance, or field-confirmed presence is made.",
 "limitations":["OpenAlex citation search was constrained by shared unauthenticated API rate limits; 429 responses were retained, not repeatedly retried.","Crossref bibliographic matching is conservative and remains a candidate until the citation/title/year/author are checked.","Only selected sources were manually checked; this is not a complete systematic review of all 285 records.","Most source records are historical or taxonomic; they cannot be interpreted as current occurrence or abundance.","A source may concern a neighbouring country or broader Levant; Lebanon-only and historical Palestine/Syria records are separated from direct modern country evidence.","The full text of the Dibbeen paper was reviewed locally; other sources were verified from publisher abstracts, article extracts, or specialist repositories."]}
(P/"05_REPORTS"/"PHASE24_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
# QA assertions
checks={
 "phase23_manifest_valid_before":not bad23,
 "phase23_manifest_valid_after":not bad23_after,
 "phase23_manifest_file_list_unchanged":[x["path"] for x in m23["files"]]==[x["path"] for x in m23_after["files"]],
 "reference_register_rows_equal_queue":len(merged)==len(queue),
 "manual_sources_have_unique_ids":len({x["source_id"] for x in sources})==len(sources),
 "evidence_claims_have_known_source_ids":all(x["source_id"] in {s["source_id"] for s in sources} for x in claims),
 "taxon_crosswalk_rows_consistent":len(taxon_rows)==sum(len(v) for v in source_taxa.values()),
 "dibbeen_pdf_and_text_exist":pdf.exists() and txt.exists(),
 "dibbeen_pdf_hash_matches":pdf.exists() and hashlib.sha256(pdf.read_bytes()).hexdigest()==fulltextrow["sha256"] if pdf.exists() else False,
 "mismatched_1872_pdf_not_retained":not any(x.get("doi","").lower()=="10.1111/j.1469-7998.1872.tb00489.x" and x.get("local_pdf") for x in ftrows)}
qa={"phase":24,"status":"PASS" if all(checks.values()) else "FAIL","checks":checks,"failed_checks":[k for k,v in checks.items() if not v],
 "counts":{"queue_references":len(queue),"manual_verified_sources":len(sources),"source_claims":len(claims),"taxon_links":len(taxon_rows)}}
(P/"00_CONTROL"/"PHASE24_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
# Report
report=f"""# Phase 24 — Regional Literature Verification and Evidence Assessment

## Status
{summary["status"]}. QA: {qa["status"]}.

## Scope
- Phase23 regional review queue: {len(queue):,} unique reference records.
- Citation-level Crossref searches completed for {len(cross):,} references without DOI.
- Conservative Crossref identity screening: {dict(crossstatus)}.
- OpenAlex status: {dict(oa_status)}. Unauthenticated search requests were limited by shared-budget 429 responses; these are explicitly retained as unresolved rather than treated as negative matches.
- Abstracts available after enrichment: {summary["abstracts_after_enrichment"]:,}.
- Manually verified source records: {len(sources)}.
- Source-level evidence claims: {len(claims)}.
- Explicit species-name crosswalk rows: {len(taxon_rows)}; exact matches to Phase22 taxonomy register: {taxmatch["EXACT_NAME_MATCH"]}; the remaining {taxmatch["NO_EXACT_PHASE22_NAME_MATCH"]} are literal-name mismatches/unresolved, not evidence of absence or non-occurrence (synonyms and different taxonomic usages may explain them).

## Manually verified evidence highlights

### Syria
- Syrian coastal longhorn beetles: a 2015 survey reports 51 species and 10 subspecies from 1,224 specimens collected at 173 sites during 2011-2014, including nine first records for Syria.
- A 2016 follow-up reports two additional first national records for the Syrian coastal region.
- A 1996 Syria herpetofauna paper provides zoogeographic synthesis and additional records; its abstract contains a count/list inconsistency, so the disputed total is not repeated.
- A 2007 herpetofauna paper reports additional Syrian localities for two amphibians and fourteen reptiles and discusses habitat and reptile trade.

### Jordan
- Badia region (1999): 40 amphibian and reptile species reported from eastern Jordan, with locality records and ecological description.
- Dibbeen Nature Reserve (2009): 21 species recorded in a survey; the complete publisher PDF was downloaded under CC BY 4.0 and text-extracted. The field survey ran 14 April-12 May 2005.
- Klapperich collection (2004): 548 specimens collected during 1961-1970, representing 35 species/subspecies with locality records.
- Jordan herpetofauna review (2014): a national synthesis, not a new survey, with threat categories.
- Terrestrial gastropod checklist (2015): 45 species and ten first records for Jordan.
- Amphibian morphometrics paper (2010): 340 preserved specimens and five species discussed.
- Lizard distribution/ecology chapter (1998) and 2001 atlas/field guide provide historical synthesis and reference context.

### Syria and Jordan together / wider Levant
- Kundrata et al. (2019) revise Lacon taxonomy and describe new species from Syria and Jordan. The abstract also corrects earlier misidentifications, demonstrating why taxonomic verification matters.
- Pickard-Cambridge (1872) is retained as historical taxonomic literature only.
- Lebanon-only herpetofaunal evidence is kept as neighbouring-country context and is not counted as Syria/Jordan evidence.

## Full-text handling
- One Dibbeen Nature Reserve paper was downloaded from the publisher endpoint and text-extracted; the source metadata identifies CC BY 4.0.
- A different PDF returned for the 1872 spider DOI was found to contain an unrelated menagerie article. It was rejected and deleted from this phase. No claims were taken from it.
- The Lacon publisher PDF requires subscription; only the publisher abstract was reviewed. Other linked public PDFs were identified but not downloaded in this phase.

## Interpretation safeguards
- Historical records, museum specimens, first national records, checklists and taxonomic descriptions are distinct evidence types.
- None of these sources alone proves current occupancy, abundance, population trend, habitat use or present conservation status.
- Regional and neighbouring-country sources remain separate from direct country-specific evidence.
- No species-absence conclusion is inferred from missing literature or missing GBIF records.

## Outputs
- 01_REFERENCE_TRIAGE/PHASE24_REFERENCE_VERIFICATION_REGISTER.csv
- 02_FULLTEXT_DISCOVERY/PHASE24_OPENALEX_RAW_CACHE.jsonl
- 02_FULLTEXT_DISCOVERY/PHASE24_CROSSREF_SEARCH_CACHE.jsonl
- 02_FULLTEXT_DISCOVERY/PHASE24_CROSSREF_CITATION_SEARCH.csv
- 02_FULLTEXT_DISCOVERY/PHASE24_OPEN_ACCESS_FULLTEXT_DISCOVERY.csv
- 02_FULLTEXT_DISCOVERY/VERIFIED_OA/DAMHOUREYEH_ET_AL_2009_DIBBEEN_JORDAN_CC_BY_4.0.pdf
- 02_FULLTEXT_DISCOVERY/VERIFIED_OA/DAMHOUREYEH_ET_AL_2009_DIBBEEN_JORDAN_EXTRACTED_TEXT.txt
- 03_EVIDENCE_ASSESSMENT/PHASE24_REGIONAL_EVIDENCE_ASSESSMENT.csv
- 03_EVIDENCE_ASSESSMENT/PHASE24_MANUALLY_VERIFIED_SOURCES.csv
- 03_EVIDENCE_ASSESSMENT/PHASE24_SOURCE_EVIDENCE_CLAIMS.csv
- 04_TAXON_LINKAGE/PHASE24_EXPLICIT_TAXON_NAME_CROSSWALK.csv
- 05_REPORTS/PHASE24_SOURCE_REGISTER.csv
- 05_REPORTS/PHASE24_SUMMARY.json
- 00_CONTROL/PHASE24_QA.json

## Integrity
Phase23 SHA-256 manifest ({len(m23["files"])} entries) verified before and after Phase24. No Phase23 files were modified.
"""
(P/"05_REPORTS"/"PHASE_24_REPORT.md").write_text(report,encoding="utf-8")
# Hash all phase files, excluding manifest itself.
files=[]
for f in sorted(P.rglob("*")):
 if f.is_file() and f.name!="PHASE_24_SHA256_MANIFEST.json":
  files.append({"path":f.relative_to(P).as_posix(),"sha256":hashlib.sha256(f.read_bytes()).hexdigest(),"size_bytes":f.stat().st_size})
man={"phase":24,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files}
(P/"PHASE_24_SHA256_MANIFEST.json").write_text(json.dumps(man,ensure_ascii=False,indent=2),encoding="utf-8")
bad=[]
for x in files:
 if hashlib.sha256((P/x["path"]).read_bytes()).hexdigest()!=x["sha256"]:bad.append(x["path"])
print(json.dumps({"summary":summary,"qa":qa,"phase24_manifest_files":len(files),"phase24_manifest_failures":bad,"crossref_conservative_status":dict(crossstatus),"openalex_status":dict(oa_status),"manual_sources":len(sources),"claims":len(claims)},ensure_ascii=False,indent=2))
if bad or qa["status"]!="PASS":sys.exit(2)
