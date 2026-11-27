from pathlib import Path
import requests,hashlib,json
from PIL import Image,ImageDraw
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_42_EXHAUSTIVE_MCZ_IMAGE_REVIEW_AND_CATALOGUE_RETRY")
url="https://iiif.mcz.harvard.edu/iiif/3/256642/full/max/0/default.jpg"
r=requests.get(url,timeout=60); r.raise_for_status()
p=ROOT/"02_CATALOGUE_RETRY"/"MCZ_543980_1.jpg";p.write_bytes(r.content)
im=Image.open(p);w,h=im.size
# create enhanced enlarged crop containing specimen labels in lower/right image region
for name,box in [("RIGHT",(int(w*.45),0,w,h)),("LOWER",(0,int(h*.45),w,h)),("RIGHT_LOWER",(int(w*.45),int(h*.35),w,h))]:
 crop=im.crop(box)
 crop=crop.resize((crop.width*2,crop.height*2))
 crop.save(ROOT/"02_CATALOGUE_RETRY"/f"MCZ_543980_{name}.jpg",quality=95)
print(json.dumps({"status":r.status_code,"bytes":len(r.content),"sha256":hashlib.sha256(r.content).hexdigest(),"dimensions":im.size},indent=2))
