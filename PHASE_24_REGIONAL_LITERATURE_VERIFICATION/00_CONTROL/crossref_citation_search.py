import csv,json,pathlib,hashlib,collections,re,time,requests,urllib.parse,sys
ROOT=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P23=ROOT/"PHASE_23_SPECIES_LITERATURE_EVIDENCE_REVIEW"
P=ROOT/"PHASE_24_REGIONAL_LITERATURE_VERIFICATION"
def readcsv(p):
 with p.open("r",encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def norm(s):return re.sub(r"[^a-z0-9]+"," ",(s or "").lower()).strip()
def coverage(title,citation):
 a=set(x for x in norm(title).split() if len(x)>2);b=set(x for x in norm(citation).split() if len(x)>2)
 return len(a&b)/max(1,len(a))
def plain(s):return re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",s or "")).strip()
q=readcsv(P23/"03_REGIONAL_SCREENING"/"PHASE23_REGIONAL_REVIEW_QUEUE.csv")
cachefile=P/"02_FULLTEXT_DISCOVERY"/"PHASE24_CROSSREF_SEARCH_CACHE.jsonl"
cache={}
if cachefile.exists():
 for line in cachefile.read_text(encoding="utf-8").splitlines():
  try:
   x=json.loads(line);cache[x["dedup_key"]]=x
  except Exception:pass
sess=requests.Session()
sess.headers.update({"User-Agent":"SyriaJordanBiodiversityPhase24/1.0"})
todo=[r for r in q if not r.get("doi","").strip()]
for i,r in enumerate(todo,1):
 key=r["dedup_key"]
 if key in cache and cache[key].get("status") not in ("HTTP_429","HTTP_5XX","REQUEST_ERROR"):continue
 citation=r.get("citation","").strip()
 if not citation:
  cache[key]={"dedup_key":key,"status":"NO_CITATION","citation":""};continue
 params={"query.bibliographic":citation[:800],"rows":3,"select":"DOI,title,author,published,issued,container-title,abstract,type,URL,link,license,score"}
 try:
  resp=sess.get("https://api.crossref.org/works",params=params,timeout=35)
  if resp.status_code==200:
   items=resp.json().get("message",{}).get("items",[])
   ranked=[]
   year=re.search(r"\b(1[5-9]\d{2}|20\d{2})\b",citation)
   for m in items:
    title="; ".join(m.get("title",[]) or [])
    cov=coverage(title,citation)
    yr=""
    for k in ("published","issued"):
     dp=m.get(k,{}).get("date-parts",[])
     if dp and dp[0]:yr=str(dp[0][0]);break
    ymatch=bool(year and yr==year.group(1))
    # surname clue from first author if present
    author=m.get("author",[]) or []
    surnames=[a.get("family","").lower() for a in author if a.get("family")]
    author_match=bool(surnames and any(re.search(r"\b"+re.escape(s)+"\b",citation,re.I) for s in surnames[:2]))
    score=0.75*cov+0.15*ymatch+0.10*author_match
    ranked.append((score,cov,ymatch,author_match,m))
   ranked.sort(key=lambda z:z[0],reverse=True)
   if ranked:
    score,cov,ym,am,best=ranked[0]
    status="MATCH_HIGH_CANDIDATE" if cov>=0.55 and (ym or am) else ("MATCH_REVIEW" if cov>=0.3 else "WEAK_MATCH")
    cache[key]={"dedup_key":key,"status":status,"match_score":round(score,4),"title_coverage":round(cov,4),"year_match":ym,"author_match":am,"metadata":best,"candidate_count":len(items),"citation":citation}
   else:cache[key]={"dedup_key":key,"status":"NO_RESULTS","candidate_count":0,"citation":citation}
  elif resp.status_code==429:
   cache[key]={"dedup_key":key,"status":"HTTP_429","http_status":429,"citation":citation}
   time.sleep(5)
  elif resp.status_code>=500:
   cache[key]={"dedup_key":key,"status":"HTTP_5XX","http_status":resp.status_code,"citation":citation}
   time.sleep(3)
  else:cache[key]={"dedup_key":key,"status":"HTTP_"+str(resp.status_code),"http_status":resp.status_code,"citation":citation}
 except Exception as e:
  cache[key]={"dedup_key":key,"status":"REQUEST_ERROR","error":str(e)[:300],"citation":citation}
 with cachefile.open("w",encoding="utf-8") as f:
  for v in cache.values():f.write(json.dumps(v,ensure_ascii=False)+"\n")
 if i%20==0:print("Crossref citation search:",i,"/",len(todo),"cache:",len(cache),flush=True)
 time.sleep(1.12)
# Export results for all non-DOI citations
out=[]
for r in todo:
 x=cache.get(r["dedup_key"],{"status":"NOT_QUERIED"})
 m=x.get("metadata",{})
 out.append({"dedup_key":r["dedup_key"],"citation":r.get("citation",""),"crossref_search_status":x.get("status",""),
 "matched_doi":m.get("DOI",""),"matched_title":"; ".join(m.get("title",[]) or []),
 "matched_year":(m.get("published",{}).get("date-parts") or m.get("issued",{}).get("date-parts") or [[""]])[0][0],
 "match_score":x.get("match_score",""),"title_coverage":x.get("title_coverage",""),"year_match":x.get("year_match",""),
 "author_match":x.get("author_match",""),"abstract":plain(m.get("abstract","")),
 "journal":"; ".join(m.get("container-title",[]) or []),"work_type":m.get("type",""),"url":m.get("URL",""),
 "license":m.get("license",[]),"link":m.get("link",[]),"candidate_count":x.get("candidate_count","")})
with (P/"02_FULLTEXT_DISCOVERY"/"PHASE24_CROSSREF_CITATION_SEARCH.csv").open("w",encoding="utf-8-sig",newline="") as f:
 fields=list(out[0].keys()) if out else ["dedup_key"]
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for x in out:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in x.items()})
print(json.dumps({"searched":len(todo),"status_counts":dict(collections.Counter(x["crossref_search_status"] for x in out)),
 "high_candidates":sum(x["crossref_search_status"]=="MATCH_HIGH_CANDIDATE" for x in out),
 "review_candidates":sum(x["crossref_search_status"]=="MATCH_REVIEW" for x in out),
 "with_abstract":sum(bool(x["abstract"]) for x in out)},ensure_ascii=False,indent=2))
