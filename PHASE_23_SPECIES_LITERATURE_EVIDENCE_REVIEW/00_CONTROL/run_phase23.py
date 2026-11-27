import csv,json,hashlib,re,time,sys,html,pathlib,collections,urllib.parse
import requests
ROOT=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P22=ROOT/"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE"
OUT=ROOT/"PHASE_23_SPECIES_LITERATURE_EVIDENCE_REVIEW"
def readcsv(p):
    with p.open("r",encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
def writecsv(p,rows,fields=None):
    p.parent.mkdir(parents=True,exist_ok=True)
    if fields is None:
        fields=list(dict.fromkeys(k for r in rows for k in r.keys()))
    with p.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore"); w.writeheader()
        for r in rows: w.writerow({k: scalar(r.get(k,"")) for k in fields})
def scalar(v):
    if isinstance(v,(list,dict)): return json.dumps(v,ensure_ascii=False)
    return v
def norm(s): return re.sub(r"\s+"," ",(s or "").strip().lower())
def clean_doi(s):
    s=(s or "").strip()
    s=re.sub(r"^(https?://(dx\.)?doi\.org/)", "", s, flags=re.I)
    s=re.sub(r"^doi:\s*","",s,flags=re.I).strip().rstrip(" .;,)")
    return s.lower()
def uniq(xs): return sorted(set(x for x in xs if x))
def plain(s):
    s=html.unescape(re.sub(r"<[^>]+>"," ",s or ""))
    return re.sub(r"\s+"," ",s).strip()
def year_from(item):
    for k in ("published-print","published-online","published","created","issued"):
        dp=item.get(k,{}).get("date-parts",[])
        if dp and dp[0] and dp[0][0]: return str(dp[0][0])
    return ""
def api_fetch(doi,session):
    url="https://api.crossref.org/works/"+urllib.parse.quote(doi,safe="")
    for attempt in range(5):
        try:
            r=session.get(url,timeout=35)
            if r.status_code==200:
                j=r.json().get("message",{})
                return {"doi":doi,"api_status":"OK","http_status":200,"metadata":j}
            if r.status_code==404: return {"doi":doi,"api_status":"NOT_FOUND","http_status":404,"metadata":{}}
            if r.status_code==429 or r.status_code>=500:
                time.sleep(min(2**attempt,20)); continue
            return {"doi":doi,"api_status":"HTTP_ERROR","http_status":r.status_code,"metadata":{}}
        except Exception as e:
            if attempt==4: return {"doi":doi,"api_status":"REQUEST_ERROR","http_status":"","error":str(e),"metadata":{}}
            time.sleep(min(2**attempt,20))
    return {"doi":doi,"api_status":"RETRY_EXHAUSTED","http_status":"","metadata":{}}
# Verify Phase 22 manifest before processing.
manifest=json.loads((P22/"PHASE_22_SHA256_MANIFEST.json").read_text(encoding="utf-8-sig"))
manifest_bad=[]
for item in manifest["files"]:
    fp=P22/item["path"]; actual=hashlib.sha256(fp.read_bytes()).hexdigest()
    expected=item.get("sha256") or item.get("sha256_hash") or item.get("hash")
    if expected and actual.lower()!=expected.lower(): manifest_bad.append(item["path"])
if manifest_bad: raise RuntimeError("Phase22 manifest verification failed: "+str(manifest_bad))
bib=readcsv(P22/"03_REFERENCE_EVIDENCE"/"PHASE22_TAXON_BIBLIOGRAPHY.csv")
taxmeta=readcsv(P22/"01_TAXON_ECOLOGY"/"PHASE22_TAXON_ECOLOGICAL_METADATA.csv")
# Deduplicate reference entities while retaining all taxon-reference links.
groups=collections.OrderedDict()
for i,r in enumerate(bib):
    doi=clean_doi(r.get("doi","")); rid=norm(r.get("reference_id","")); cit=norm(r.get("citation",""))
    if doi: key="doi:"+doi
    elif rid: key="refid:"+rid
    else: key="citation:"+hashlib.sha256(cit.encode("utf-8")).hexdigest()
    if key not in groups: groups[key]={"dedup_key":key,"doi":doi,"reference_ids":[],"citations":[],"taxon_keys":[],"taxon_names":[],"usage_keys":[],"source_rows":[]}
    g=groups[key]
    g["reference_ids"].append(rid); g["citations"].append((r.get("citation") or "").strip())
    g["taxon_keys"].append((r.get("source_taxon_key") or "").strip())
    g["taxon_names"].append((r.get("taxon_name") or "").strip())
    g["usage_keys"].append((r.get("usage_key") or "").strip())
    g["source_rows"].append(str(i+2))
unique=list(groups.values())
# Fetch Crossref metadata for unique DOI records only, using a sequential public-pool request cadence.
cache=OUT/"02_METADATA_ENRICHMENT"/"PHASE23_CROSSREF_RAW_CACHE.jsonl"
cache.parent.mkdir(parents=True,exist_ok=True)
cached={}
if cache.exists():
    for line in cache.read_text(encoding="utf-8").splitlines():
        try:
            x=json.loads(line); cached[x["doi"]]=x
        except Exception: pass
dois=uniq([g["doi"] for g in unique if g["doi"]])
session=requests.Session()
session.headers.update({"User-Agent":"SyriaJordanBiodiversityLiteratureReview/1.0 (bibliographic metadata screening; mailto not supplied)"})
new=[]
for n,doi in enumerate(dois,1):
    if doi not in cached:
        x=api_fetch(doi,session); cached[doi]=x
        with cache.open("a",encoding="utf-8") as f: f.write(json.dumps(x,ensure_ascii=False)+"\n")
        time.sleep(0.24)
    if n%50==0: print("Crossref DOI metadata:",n,"/",len(dois),flush=True)
# Regional terms are screening flags, not proof of study location or taxon presence.
patterns={
 "SYRIA":r"\b(syria|syrian arab republic|syrian)\b",
 "JORDAN":r"\b(jordan|jordanian|transjordan)\b",
 "LEVANT":r"\b(levant|levantine|hauran|hawran|golan|anti[- ]lebanon|palestine|palestinian|lebanon|lebanese|israel|israeli)\b"
}
enriched=[]; regional=[]; taxon_links=[]
for g in unique:
    md=cached.get(g["doi"],{}) if g["doi"] else {}
    m=md.get("metadata",{}) if md else {}
    title="; ".join(m.get("title",[]) or [])
    abstract=plain(m.get("abstract",""))
    journal="; ".join(m.get("container-title",[]) or [])
    subjects="; ".join(m.get("subject",[]) or [])
    authors=[]
    for a in m.get("author",[]) or []:
        nm=" ".join(x for x in [a.get("given",""),a.get("family","")] if x)
        if nm: authors.append(nm)
    citation=next((x for x in g["citations"] if x),"")
    text_fields={"citation":citation,"title":title,"abstract":abstract,"subjects":subjects}
    matches={}
    for code,pat in patterns.items():
        matches[code]=[field for field,val in text_fields.items() if re.search(pat,val or "",re.I)]
    syr=bool(matches["SYRIA"]); jord=bool(matches["JORDAN"]); levant=bool(matches["LEVANT"])
    if syr and jord: scope="SYRIA_AND_JORDAN_EXPLICIT"
    elif syr: scope="SYRIA_EXPLICIT"
    elif jord: scope="JORDAN_EXPLICIT"
    elif levant: scope="BROADER_LEVANT_OR_NEIGHBOUR_SIGNAL"
    else: scope="NO_EXPLICIT_REGIONAL_SIGNAL"
    api_status=md.get("api_status","NO_DOI")
    rec={"dedup_key":g["dedup_key"],"doi":g["doi"],"reference_ids":uniq(g["reference_ids"]),"citation":citation,
         "title":title,"authors":authors,"publication_year":year_from(m),"journal":journal,"publisher":m.get("publisher",""),
         "work_type":m.get("type",""),"abstract":abstract,"subjects":m.get("subject",[]),"crossref_url":m.get("URL",""),
         "is_referenced_by_count":m.get("is-referenced-by-count",""),"crossref_status":api_status,
         "source_taxon_keys":uniq(g["taxon_keys"]),"taxon_names":uniq(g["taxon_names"]),
         "taxon_link_count":len(set(g["taxon_keys"])),"source_bibliography_rows":len(g["source_rows"])}
    enriched.append(rec)
    reg={"dedup_key":g["dedup_key"],"doi":g["doi"],"citation":citation,"title":title,"publication_year":year_from(m),
         "journal":journal,"regional_scope_screen":scope,"syria_signal":syr,"jordan_signal":jord,"broader_levant_signal":levant,
         "syria_matched_fields":matches["SYRIA"],"jordan_matched_fields":matches["JORDAN"],"levant_matched_fields":matches["LEVANT"],
         "screening_text_sources":[k for k,v in text_fields.items() if v],"abstract_available":bool(abstract),
         "crossref_status":api_status,"source_taxon_keys":uniq(g["taxon_keys"]),"taxon_names":uniq(g["taxon_names"])}
    regional.append(reg)
    for tk,tn,uk in zip(g["taxon_keys"],g["taxon_names"],g["usage_keys"]):
        taxon_links.append({"source_taxon_key":tk,"taxon_name":tn,"usage_key":uk,"dedup_key":g["dedup_key"],"doi":g["doi"],
            "citation":citation,"title":title,"publication_year":year_from(m),"journal":journal,
            "regional_scope_screen":scope,"syria_signal":syr,"jordan_signal":jord,"broader_levant_signal":levant,
            "crossref_status":api_status})
# outputs
writecsv(OUT/"01_BIBLIOGRAPHY"/"PHASE23_DEDUPLICATED_BIBLIOGRAPHY.csv",enriched)
writecsv(OUT/"01_BIBLIOGRAPHY"/"PHASE23_SOURCE_ROW_TO_REFERENCE_CROSSWALK.csv",
 [{"source_row":sr,"source_taxon_key":tk,"taxon_name":tn,"usage_key":uk,"dedup_key":g["dedup_key"],"doi":g["doi"],"reference_id":rid,"citation":cit}
  for g in unique for sr,tk,tn,uk,rid,cit in zip(g["source_rows"],g["taxon_keys"],g["taxon_names"],g["usage_keys"],g["reference_ids"],g["citations"])])
writecsv(OUT/"02_METADATA_ENRICHMENT"/"PHASE23_REFERENCE_METADATA_ENRICHED.csv",enriched)
writecsv(OUT/"03_REGIONAL_SCREENING"/"PHASE23_REGIONAL_KEYWORD_SCREENING.csv",regional)
review=[r for r in regional if r["regional_scope_screen"]!="NO_EXPLICIT_REGIONAL_SIGNAL"]
writecsv(OUT/"03_REGIONAL_SCREENING"/"PHASE23_REGIONAL_REVIEW_QUEUE.csv",review)
writecsv(OUT/"04_TAXON_EVIDENCE"/"PHASE23_TAXON_REFERENCE_REGIONAL_EVIDENCE.csv",taxon_links)
# API and screening summaries
counts=collections.Counter(r["regional_scope_screen"] for r in regional)
api_counts=collections.Counter(r["crossref_status"] for r in enriched)
abstract_n=sum(bool(r["abstract"]) for r in enriched)
summary={"phase":23,"phase_name":"Species Literature Evidence Review","created_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
 "phase22_manifest_verified_before":True,"phase22_manifest_entries":len(manifest["files"]),
 "source_bibliography_rows":len(bib),"unique_reference_entities":len(unique),"unique_doi":len(dois),
 "doi_lookup_status_counts":dict(api_counts),"regional_screening_counts":dict(counts),
 "references_with_abstract":abstract_n,"references_without_abstract":len(enriched)-abstract_n,
 "regional_review_queue_references":len(review),"taxon_reference_link_rows":len(taxon_links),
 "unique_taxa_in_bibliography":len(set(r.get("source_taxon_key","") for r in bib)),
 "methods_note":"Deduplication key priority: normalized DOI, then reference_id, then SHA-256 of normalized citation. Regional terms screened only in available citation, Crossref title, abstract and subject metadata; journal names excluded to avoid country-name false positives. Flags are bibliographic signals, not confirmation of study location, taxon occurrence, occupancy, abundance or habitat use. No full-text review was performed.",
 "limitations":["Crossref coverage is incomplete; no DOI does not mean a work is invalid or unavailable.","Crossref abstracts are not consistently deposited and may be absent.","Citation strings can be incomplete, historic, taxonomic or nomenclatural rather than ecological studies.","Keyword hits require human review; a country mention may occur in background or references rather than study area.","This is metadata screening, not a full-text systematic review or taxonomic expert validation."]}
(OUT/"05_REPORTS"/"PHASE23_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print("PHASE23_PIPELINE_COMPLETE")
print(json.dumps(summary,ensure_ascii=False,indent=2))
