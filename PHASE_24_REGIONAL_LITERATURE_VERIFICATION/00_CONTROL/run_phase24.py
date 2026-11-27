import csv,json,hashlib,pathlib,collections,re,time,urllib.parse,requests,sys,os,html,difflib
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
def norm(s):return re.sub(r"[^a-z0-9]+"," ",(s or "").lower()).strip()
def token_coverage(a,b):
 aa=set(norm(a).split());bb=set(norm(b).split())
 aa={x for x in aa if len(x)>2};bb={x for x in bb if len(x)>2}
 return len(aa&bb)/max(1,len(aa))
def plain(s):
 s=html.unescape(re.sub(r"<[^>]+>"," ",s or ""))
 return re.sub(r"\s+"," ",s).strip()
def unpack_abstract(idx):
 if not idx:return ""
 words={}
 for w,positions in idx.items():
  for pos in positions:words[pos]=w
 return " ".join(words[k] for k in sorted(words))
def verify(folder,manifest_name):
 m=json.loads((folder/manifest_name).read_text(encoding="utf-8-sig"));bad=[]
 for x in m["files"]:
  f=folder/x["path"];h=hashlib.sha256(f.read_bytes()).hexdigest()
  if x.get("sha256") and h!=x["sha256"]:bad.append(x["path"])
 return m,bad
m23,bad23=verify(P23,"PHASE_23_SHA256_MANIFEST.json")
if bad23:raise RuntimeError("Phase23 manifest invalid: "+str(bad23))
queue=readcsv(P23/"03_REGIONAL_SCREENING"/"PHASE23_REGIONAL_REVIEW_QUEUE.csv")
enriched=readcsv(P23/"02_METADATA_ENRICHMENT"/"PHASE23_REFERENCE_METADATA_ENRICHED.csv")
en_by_key={r["dedup_key"]:r for r in enriched}
# Cache OpenAlex work lookups to permit safe resume and reproducibility.
cache_path=P/"02_FULLTEXT_DISCOVERY"/"PHASE24_OPENALEX_RAW_CACHE.jsonl"
cache_path.parent.mkdir(parents=True,exist_ok=True)
cache={}
if cache_path.exists():
 for line in cache_path.read_text(encoding="utf-8").splitlines():
  try:
   x=json.loads(line);cache[x["cache_key"]]=x
  except Exception:pass
sess=requests.Session()
sess.headers.update({"User-Agent":"SyriaJordanBiodiversityPhase24/1.0 (bibliographic verification)"})
select="id,doi,title,publication_year,authorships,primary_location,locations,best_oa_location,open_access,abstract_inverted_index,type,ids,biblio"
def openalex_lookup(key,doi,citation,title):
 ck=key
 if ck in cache and not str(cache[ck].get("status","")).startswith("SEARCH_HTTP_400"):return cache[ck]
 data=None;status="NOT_FOUND";url=""
 try:
  if doi:
   url="https://api.openalex.org/works/https://doi.org/"+urllib.parse.quote(doi,safe="/")
   resp=sess.get(url,params={"select":select},timeout=30)
   if resp.status_code==200:data=resp.json();status="DOI_MATCH"
   elif resp.status_code==404:status="DOI_NOT_FOUND"
   else:status="HTTP_"+str(resp.status_code)
  if data is None:
   query=(title if title and not re.fullmatch(r"[A-Za-z]+\s+\d{1,2},?\s+\d{4}",title) else "") or citation
   if query:
    url="https://api.openalex.org/works"
    resp=sess.get(url,params={"search":query[:450],"per-page":3,"select":select},timeout=35)
    if resp.status_code==200:
     results=resp.json().get("results",[])
     if results:
      # score candidates by exact DOI, title token coverage in citation/title, and year.
      year=re.search(r"\b(1[5-9]\d{2}|20\d{2})\b",citation or "")
      ranked=[]
      for w in results:
       wt=w.get("title","")
       cov=max(token_coverage(wt,citation),token_coverage(wt,title))
       yrmatch=bool(year and str(w.get("publication_year",""))==year.group(1))
       doi_match=bool(doi and (w.get("doi") or "").lower().endswith(doi.lower()))
       score=(0.80*cov)+(0.15*yrmatch)+(0.05*doi_match)
       ranked.append((score,w,cov,yrmatch))
      ranked.sort(key=lambda x:x[0],reverse=True)
      score,data,cov,yrmatch=ranked[0]
      status="SEARCH_MATCH_CANDIDATE" if cov>=0.45 else "SEARCH_WEAK_MATCH"
      data["_phase24_match_score"]=round(score,4);data["_phase24_title_coverage"]=round(cov,4);data["_phase24_year_match"]=yrmatch
    else:status="SEARCH_HTTP_"+str(resp.status_code)
 except Exception as e:status="REQUEST_ERROR";data={"error":str(e)}
 result={"cache_key":ck,"dedup_key":key,"doi":doi,"query_title":title,"status":status,"request_url":url,"work":data or {}}
 cache[ck]=result
 with cache_path.open("a",encoding="utf-8") as f:f.write(json.dumps(result,ensure_ascii=False)+"\n")
 return result
# Lookup 285 references; gentle sequential request pacing, cached on disk.
lookups=[]
for i,r in enumerate(queue,1):
 key=r["dedup_key"];meta=en_by_key.get(key,{})
 title=meta.get("title","") or r.get("title","")
 # A Crossref title can be a date or a placeholder; never use that as the only search text.
 if re.fullmatch(r"[A-Za-z]+\s+\d{1,2},?\s+\d{4}",title.strip()):title=""
 x=openalex_lookup(key,r.get("doi",""),r.get("citation",""),title)
 lookups.append(x)
 if i%25==0:print("OpenAlex reference lookups:",i,"/",len(queue),flush=True)
 if x.get("status") not in ("DOI_MATCH",) and i%5==0:time.sleep(0.18)
# Build evidence screening records.
patterns={"SYRIA":r"\b(syria|syrian arab republic|syrian)\b","JORDAN":r"\b(jordan|jordanian|transjordan)\b",
 "LEVANT":r"\b(levant|levantine|hauran|hawran|golan|anti[- ]lebanon|palestine|palestinian|lebanon|lebanese|israel|israeli)\b"}
study_markers=r"\b(study area|study site|field survey|surveyed|collected in|specimens from|localities in|records from|sampling in|field work|fieldwork|observed in|distribution in|fauna of|flora of|checklist of|biodiversity of|national park|nature reserve)\b"
types={"CHECKLIST_OR_INVENTORY":r"\b(checklist|inventory|fauna|flora|species list|annotated list)\b",
 "DISTRIBUTION_OR_OCCURRENCE":r"\b(distribution|occurrence|records from|range extension|new record|first record)\b",
 "TAXONOMY_OR_SYSTEMATICS":r"\b(new species|taxonomy|taxonomic|systematic|revision|identification key|species complex)\b",
 "ECOLOGY_OR_HABITAT":r"\b(ecology|habitat|microhabitat|vegetation|community|assemblage|phenology|reproduction|diet)\b",
 "CONSERVATION":r"\b(conservation|threatened|endangered|red list|protected area|decline|population trend)\b"}
results=[];fulltext_candidates=[]
for r,x in zip(queue,lookups):
 key=r["dedup_key"];meta=en_by_key.get(key,{})
 w=x.get("work",{}) or {}
 title=w.get("title") or meta.get("title") or r.get("title","")
 abstract=unpack_abstract(w.get("abstract_inverted_index")) or plain(meta.get("abstract",""))
 citation=r.get("citation","")
 doi=(w.get("doi") or r.get("doi","")).replace("https://doi.org/","")
 text=" ".join([citation,title,abstract])
 matches={k:bool(re.search(p,text,re.I)) for k,p in patterns.items()}
 # Scope is deliberately conservative: metadata country hits do not equal confirmed study sites.
 title_abstract=" ".join([title,abstract])
 syr_ta=bool(re.search(patterns["SYRIA"],title_abstract,re.I));jor_ta=bool(re.search(patterns["JORDAN"],title_abstract,re.I))
 field_context=bool(re.search(study_markers,abstract,re.I))
 if syr_ta and jor_ta:scope="BOTH_COUNTRIES_MENTIONED_IN_TITLE_OR_ABSTRACT"
 elif syr_ta:scope="SYRIA_MENTIONED_IN_TITLE_OR_ABSTRACT"
 elif jor_ta:scope="JORDAN_MENTIONED_IN_TITLE_OR_ABSTRACT"
 elif matches["SYRIA"] or matches["JORDAN"]:scope="COUNTRY_MENTION_IN_CITATION_ONLY_OR_METADATA"
 elif matches["LEVANT"]:scope="BROADER_LEVANT_MENTION"
 else:scope="REGIONAL_RELEVANCE_NOT_CONFIRMED"
 if field_context and (syr_ta or jor_ta):evidence="POTENTIAL_PRIMARY_REGIONAL_STUDY"
 elif syr_ta or jor_ta:evidence="REGIONAL_TEXTUAL_SIGNAL_REQUIRES_FULLTEXT_CHECK"
 elif matches["LEVANT"]:evidence="BROADER_REGIONAL_REFERENCE"
 else:evidence="UNRESOLVED_OR_FALSE_POSITIVE"
 type_flags=[k for k,p in types.items() if re.search(p," ".join([title,abstract]),re.I)]
 oa=w.get("open_access") or {}
 locations=w.get("locations") or []
 pdfs=[]
 for loc in locations:
  src=loc.get("source") or {}
  pdf=loc.get("pdf_url")
  if pdf:pdfs.append({"pdf_url":pdf,"landing_page_url":loc.get("landing_page_url"),"is_oa":loc.get("is_oa"),"license":loc.get("license"),"version":loc.get("version"),"source_name":src.get("display_name")})
 primary=w.get("primary_location") or {}
 if primary.get("pdf_url"):
  pdfs.append({"pdf_url":primary.get("pdf_url"),"landing_page_url":primary.get("landing_page_url"),"is_oa":primary.get("is_oa"),"license":(primary.get("source") or {}).get("license"),"version":None,"source_name":(primary.get("source") or {}).get("display_name")})
 pdfs=list({z["pdf_url"]:z for z in pdfs if z.get("pdf_url")}.values())
 score=w.get("_phase24_match_score",1.0 if x["status"]=="DOI_MATCH" else 0.0)
 rec={"dedup_key":key,"doi":doi,"citation":citation,"title":title,"publication_year":w.get("publication_year") or meta.get("publication_year",""),
 "openalex_id":w.get("id",""),"openalex_match_status":x["status"],"openalex_match_score":score,
 "title_coverage":w.get("_phase24_title_coverage",""),"abstract":abstract,"abstract_source":"OpenAlex" if w.get("abstract_inverted_index") else ("Crossref" if meta.get("abstract") else "NONE"),
 "regional_scope_assessment":scope,"evidence_candidate_class":evidence,"syria_signal":matches["SYRIA"],"jordan_signal":matches["JORDAN"],
 "levant_signal":matches["LEVANT"],"study_context_marker_in_abstract":field_context,"publication_type":w.get("type") or meta.get("work_type",""),
 "ecological_topic_flags":type_flags,"openalex_is_oa":oa.get("is_oa",""),"oa_status":oa.get("oa_status",""),
 "oa_pdf_candidates":pdfs,"source_taxon_keys":meta.get("source_taxon_keys",""),"taxon_names":meta.get("taxon_names",""),
 "human_review_required":True,"assessment_note":"Automated metadata screen only; no country presence or ecological status is confirmed."}
 results.append(rec)
 if pdfs and (syr_ta or jor_ta or matches["LEVANT"]) and (x["status"]=="DOI_MATCH" or float(score or 0)>=0.6):
  fulltext_candidates.append(rec)
# Discover legally open full texts only: OpenAlex OA location metadata; no bypassing paywalls.
ftdir=P/"02_FULLTEXT_DISCOVERY"/"OA_PDFS";ftdir.mkdir(parents=True,exist_ok=True)
fulltext=[];downloaded=0
try:
 import fitz
except Exception:fitz=None
for rec in fulltext_candidates[:35]:
 candidate=next((z for z in rec["oa_pdf_candidates"] if z.get("is_oa") is True and z.get("pdf_url")),None)
 if not candidate:
  fulltext.append({"dedup_key":rec["dedup_key"],"doi":rec["doi"],"title":rec["title"],"download_status":"NO_CONFIRMED_OA_PDF_URL","pdf_url":"","license":"","extracted_text":""});continue
 item={"dedup_key":rec["dedup_key"],"doi":rec["doi"],"title":rec["title"],"download_status":"PENDING","pdf_url":candidate["pdf_url"],"landing_page_url":candidate.get("landing_page_url",""),"license":candidate.get("license",""),"source_name":candidate.get("source_name",""),"extracted_text":""}
 try:
  rr=sess.get(candidate["pdf_url"],timeout=40,stream=True,headers={"Accept":"application/pdf,*/*"})
  if rr.status_code==200 and ("pdf" in rr.headers.get("content-type","").lower() or candidate["pdf_url"].lower().endswith(".pdf")):
   chunks=[];size=0
   for chunk in rr.iter_content(1024*128):
    if not chunk:continue
    size+=len(chunk)
    if size>18*1024*1024:break
    chunks.append(chunk)
   data=b"".join(chunks)
   if data.startswith(b"%PDF") and size<=18*1024*1024:
    fn=hashlib.sha256(rec["dedup_key"].encode()).hexdigest()[:16]+".pdf"
    fp=ftdir/fn;fp.write_bytes(data);item["local_pdf"]=fp.relative_to(P).as_posix();item["size_bytes"]=len(data)
    if fitz:
     doc=fitz.open(stream=data,filetype="pdf")
     pages=[]
     for page in doc[:min(len(doc),20)]:pages.append(page.get_text())
     item["extracted_text"]=" ".join(pages)[:120000]
     doc.close()
    item["download_status"]="DOWNLOADED_OA_PDF" if item["extracted_text"] else "DOWNLOADED_OA_PDF_TEXT_EXTRACTION_UNAVAILABLE"
    downloaded+=1
   else:item["download_status"]="INVALID_OR_OVERSIZE_PDF"
  else:item["download_status"]="HTTP_"+str(rr.status_code)
 except Exception as e:item["download_status"]="DOWNLOAD_ERROR: "+str(e)[:250]
 fulltext.append(item)
 if len(fulltext)%5==0:print("OA full-text discovery:",len(fulltext),"/",min(35,len(fulltext)),"downloaded",downloaded,flush=True)
# Integrate extracted text as an additional, still provisional signal.
ft_by={x["dedup_key"]:x for x in fulltext}
for rec in results:
 ft=ft_by.get(rec["dedup_key"],{})
 tx=ft.get("extracted_text","")
 if tx:
  syr=bool(re.search(patterns["SYRIA"],tx,re.I));jor=bool(re.search(patterns["JORDAN"],tx,re.I))
  markers=bool(re.search(study_markers,tx,re.I))
  rec["fulltext_download_status"]=ft["download_status"]
  rec["fulltext_syria_mentions"]=syr;rec["fulltext_jordan_mentions"]=jor;rec["fulltext_study_context_markers"]=markers
  if (syr or jor) and markers:rec["evidence_candidate_class"]="FULLTEXT_PRIMARY_STUDY_CANDIDATE_REQUIRES_HUMAN_CONFIRMATION"
 else:rec["fulltext_download_status"]=ft.get("download_status","NOT_ATTEMPTED")
# Write outputs
writecsv(P/"01_REFERENCE_TRIAGE"/"PHASE24_REFERENCE_VERIFICATION_REGISTER.csv",results)
writecsv(P/"02_FULLTEXT_DISCOVERY"/"PHASE24_OPEN_ACCESS_FULLTEXT_DISCOVERY.csv",fulltext)
writecsv(P/"03_EVIDENCE_ASSESSMENT"/"PHASE24_REGIONAL_EVIDENCE_ASSESSMENT.csv",results)
# Taxon links preserve all associations from Phase23
links=readcsv(P23/"04_TAXON_EVIDENCE"/"PHASE23_TAXON_REFERENCE_REGIONAL_EVIDENCE.csv")
bykey={r["dedup_key"]:r for r in results}
taxon=[]
for l in links:
 r=bykey.get(l["dedup_key"],{})
 taxon.append({"source_taxon_key":l["source_taxon_key"],"taxon_name":l["taxon_name"],"dedup_key":l["dedup_key"],"doi":l["doi"],
 "citation":l["citation"],"verified_title":r.get("title",""),"publication_year":r.get("publication_year",""),
 "regional_scope_assessment":r.get("regional_scope_assessment","NOT_SCREENED"),"evidence_candidate_class":r.get("evidence_candidate_class","NOT_SCREENED"),
 "openalex_match_status":r.get("openalex_match_status",""),"openalex_match_score":r.get("openalex_match_score",""),
 "fulltext_download_status":r.get("fulltext_download_status",""),"human_review_required":True})
writecsv(P/"04_TAXON_LINKAGE"/"PHASE24_TAXON_REGIONAL_REFERENCE_EVIDENCE.csv",taxon)
# Counts and preliminary QA
status=collections.Counter(x["openalex_match_status"] for x in results)
scope=collections.Counter(x["regional_scope_assessment"] for x in results)
ev=collections.Counter(x["evidence_candidate_class"] for x in results)
ft=collections.Counter(x["download_status"] for x in fulltext)
summary={"phase":24,"phase_name":"Regional Literature Verification and Evidence Assessment","created_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
 "phase23_manifest_verified_before":True,"phase23_manifest_entries":len(m23["files"]),"phase23_reference_queue":len(queue),
 "openalex_status_counts":dict(status),"regional_scope_counts":dict(scope),"evidence_candidate_counts":dict(ev),
 "abstract_available_count":sum(bool(r["abstract"]) for r in results),"oa_fulltext_candidates":len(fulltext_candidates),
 "oa_fulltext_attempted":len(fulltext),"oa_fulltext_downloaded":downloaded,"fulltext_status_counts":dict(ft),
 "taxon_reference_link_rows":len(taxon),"unique_reference_rows":len(results),"automated_assessments_require_human_review":True,
 "methods_note":"OpenAlex metadata queried by DOI or citation/title search. Candidate matches scored by DOI or title-token coverage plus publication-year agreement. OA PDFs attempted only where OpenAlex marked a location open access and supplied a PDF URL; no paywall bypass. Abstract/full-text terms are screening indicators, not proof of sampling locality or species occurrence.",
 "limitations":["OpenAlex search may return a similar but incorrect work, especially for historic/incomplete citations; match scores and status are retained for manual review.","A country term in a title, abstract or PDF does not establish that field sampling occurred there.","Open-access status and licence fields can be incomplete; downloaded files are retained only for internal review and are not redistributed.","Full-text PDF retrieval is capped at 35 candidates and 18 MB per file; only the first 20 pages are text-extracted.","No automated taxonomic validation, IUCN assessment or local occupancy inference is performed."]}
(P/"05_REPORTS"/"PHASE24_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print("PHASE24_DISCOVERY_COMPLETE")
print(json.dumps(summary,ensure_ascii=False,indent=2))
