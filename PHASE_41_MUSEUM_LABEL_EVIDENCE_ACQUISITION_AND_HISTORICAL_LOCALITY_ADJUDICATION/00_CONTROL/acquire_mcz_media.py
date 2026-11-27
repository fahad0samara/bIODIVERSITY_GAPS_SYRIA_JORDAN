import csv,requests,json,time,hashlib
from pathlib import Path
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
O=R/"PHASE_41_MUSEUM_LABEL_EVIDENCE_ACQUISITION_AND_HISTORICAL_LOCALITY_ADJUDICATION"
src=R/"PHASE_39_MUSEUM_RECORD_AND_HISTORICAL_LOCALITY_EVIDENCE_INTEGRATION/01_MUSEUM_RECORD_RECONCILIATION/PHASE39_MCZ_27_RECORD_EVIDENCE.csv"
rows=list(csv.DictReader(open(src,encoding="utf-8-sig")))
sess=requests.Session();sess.headers.update({"User-Agent":"Fahad biodiversity research provenance audit/1.0"})
results=[];media_dir=O/"02_PUBLIC_LABEL_IMAGE_SEARCH/MCZ_MEDIA";media_dir.mkdir(parents=True,exist_ok=True)
for i,row in enumerate(rows,1):
 k=row["gbifID"];item={"catalogNumber":row["catalogNumber"],"gbifID":k,"verbatimLocality":row["verbatimLocality"]}
 try:
  resp=sess.get(f"https://api.gbif.org/v1/occurrence/{k}",timeout=30);item["gbif_api_status"]=resp.status_code
  if resp.status_code==200:
   j=resp.json();item.update({"occurrenceID":j.get("occurrenceID"),"recordedBy":j.get("recordedBy"),"eventDate":j.get("eventDate"),"media_count":len(j.get("media",[])),"media":[]})
   for mi,m in enumerate(j.get("media",[]),1):
    u=m.get("identifier");md={"title":m.get("title"),"description":m.get("description"),"identifier":u,"license":m.get("license"),"publisher":m.get("publisher"),"format":m.get("format")}
    if u:
     try:
      ir=sess.get(u,timeout=45);md["image_http_status"]=ir.status_code;md["content_type"]=ir.headers.get("Content-Type","")
      if ir.status_code==200 and ir.headers.get("Content-Type","").startswith("image/"):
       ext=".jpg" if "jpeg" in ir.headers.get("Content-Type","") else ".png"
       fn=f"MCZ_{row['catalogNumber']}_{mi}{ext}";fp=media_dir/fn;fp.write_bytes(ir.content)
       md.update({"local_file":fn,"bytes":len(ir.content),"sha256":hashlib.sha256(ir.content).hexdigest()})
     except Exception as e:md["download_error"]=str(e)
    item["media"].append(md)
 except Exception as e:item["error"]=str(e)
 results.append(item)
 print(f"{i}/{len(rows)} {row['catalogNumber']} media={item.get('media_count','?')} status={item.get('gbif_api_status','ERR')}")
time.sleep(.1)
p=O/"01_MCZ_CATALOGUE_RECHECK/PHASE41_ALL_27_GBIF_MEDIA_CROSSWALK.json";p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
summary={"records_checked":len(results),"api_success":sum(x.get("gbif_api_status")==200 for x in results),"records_with_media":sum(x.get("media_count",0)>0 for x in results),"media_items":sum(x.get("media_count",0) for x in results),"images_downloaded":sum(bool(m.get("local_file")) for x in results for m in x.get("media",[])),"download_failures":sum(bool(m.get("identifier")) and not m.get("local_file") for x in results for m in x.get("media",[])),"label_named_media":[{"catalogNumber":x["catalogNumber"],"title":m.get("title"),"description":m.get("description"),"local_file":m.get("local_file")} for x in results for m in x.get("media",[]) if "label" in ((m.get("title") or "")+" "+(m.get("description") or "")).lower()]}
(O/"01_MCZ_CATALOGUE_RECHECK/PHASE41_MEDIA_ACQUISITION_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=True,indent=2))
