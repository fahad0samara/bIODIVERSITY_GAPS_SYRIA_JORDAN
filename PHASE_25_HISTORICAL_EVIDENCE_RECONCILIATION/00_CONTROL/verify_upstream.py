import os,json,hashlib
R=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"
ph=[r"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE\PHASE_20_SHA256_MANIFEST.json",r"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE\PHASE_21_SHA256_MANIFEST.json",r"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE\PHASE_22_SHA256_MANIFEST.json",r"PHASE_24_REGIONAL_LITERATURE_VERIFICATION\PHASE_24_SHA256_MANIFEST.json"]
for p in ph:
 f=os.path.normpath(R+"/"+p.replace(chr(92),"/"));d=os.path.dirname(f);m=json.load(open(f,encoding='utf-8-sig'));items=m.get('files',m.get('entries',[]));bad=[]
 for x in items:
  path=x.get('path') or x.get('file'); h=x.get('sha256')
  if path:
   fp=os.path.normpath(d+"/"+path.replace(chr(92),"/"))
   if not os.path.exists(fp) or hashlib.sha256(open(fp,'rb').read()).hexdigest()!=h:bad.append(path)
 print(os.path.basename(os.path.dirname(f)),len(items),"failures",len(bad),bad[:3])
