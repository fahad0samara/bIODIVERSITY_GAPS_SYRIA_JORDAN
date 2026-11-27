from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,requests,time
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_42_EXHAUSTIVE_MCZ_IMAGE_REVIEW_AND_CATALOGUE_RETRY")
src=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_41_MUSEUM_LABEL_EVIDENCE_ACQUISITION_AND_HISTORICAL_LOCALITY_ADJUDICATION\02_PUBLIC_LABEL_IMAGE_SEARCH\MCZ_MEDIA")
imgs=sorted(src.glob("*.jpg")); thumbs=[]
for p in imgs:
 im=Image.open(p).convert("RGB"); im.thumbnail((420,300))
 tile=Image.new("RGB",(450,350),"white"); tile.paste(im,((450-im.width)//2,30))
 ImageDraw.Draw(tile).text((8,8),p.name,fill="black"); thumbs.append(tile)
for n in range(0,len(thumbs),6):
 batch=thumbs[n:n+6]; sheet=Image.new("RGB",(900,350*((len(batch)+1)//2)),"#dddddd")
 for j,t in enumerate(batch): sheet.paste(t,((j%2)*450,(j//2)*350))
 sheet.save(ROOT/"01_IMAGE_CONTACT_SHEETS"/f"CONTACT_{n//6+1:02d}.jpg",quality=88)
inv=[]
for p in imgs:
 b=p.read_bytes();inv.append({"file":p.name,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
(ROOT/"01_IMAGE_CONTACT_SHEETS"/"PHASE42_IMAGE_INVENTORY.json").write_text(json.dumps(inv,indent=2),encoding="utf-8")
attempts=[]; payload=None
for i in range(1,5):
 try:
  r=requests.get("https://api.gbif.org/v1/occurrence/1065318026",timeout=35,headers={"User-Agent":"Biodiversity research evidence audit"})
  attempts.append({"attempt":i,"http_status":r.status_code})
  if r.status_code==200: payload=r.json(); break
 except Exception as e: attempts.append({"attempt":i,"error":repr(e)})
 time.sleep(3*i)
(ROOT/"02_CATALOGUE_RETRY"/"PHASE42_GBIF_RETRY_543980.json").write_text(json.dumps({"catalogNumber":"543980","gbifID":"1065318026","attempts":attempts,"payload":payload},indent=2),encoding="utf-8")
print(json.dumps({"images":len(imgs),"contact_sheets":len(list((ROOT/"01_IMAGE_CONTACT_SHEETS").glob("CONTACT_*.jpg"))),"retry_attempts":attempts,"retry_success":payload is not None},indent=2))
