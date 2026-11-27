from PIL import Image
from pathlib import Path
src=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_41_MUSEUM_LABEL_EVIDENCE_ACQUISITION_AND_HISTORICAL_LOCALITY_ADJUDICATION\02_PUBLIC_LABEL_IMAGE_SEARCH\MCZ_MEDIA")
out=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_42_EXHAUSTIVE_MCZ_IMAGE_REVIEW_AND_CATALOGUE_RETRY")/"01_IMAGE_CONTACT_SHEETS"
for name in ["MCZ_543840_1.jpg","MCZ_543984_1.jpg"]:
 im=Image.open(src/name); w,h=im.size
 print(name,im.size)
 # save right-hand and lower areas at native resolution for legibility
 im.crop((int(w*.45),0,w,h)).save(out/(name.replace(".jpg","_RIGHT.jpg")),quality=95)
 im.crop((0,int(h*.45),w,h)).save(out/(name.replace(".jpg","_LOWER.jpg")),quality=95)
