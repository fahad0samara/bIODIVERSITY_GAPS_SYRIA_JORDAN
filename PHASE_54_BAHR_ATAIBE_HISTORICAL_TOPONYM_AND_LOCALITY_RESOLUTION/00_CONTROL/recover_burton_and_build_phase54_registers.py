import requests,json,hashlib,math,csv,os
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_54_BAHR_ATAIBE_HISTORICAL_TOPONYM_AND_LOCALITY_RESOLUTION")
PDF=ROOT/"01_PRIMARY_SOURCE_PDFS"; TXT=ROOT/"03_TEXT_EXTRACTION"; WEB=ROOT/"02_GAZETTEER_RECORDS"
def sha(b):return hashlib.sha256(b).hexdigest()
# Correct LOC path includes the nested volume directory.
url="https://tile.loc.gov/storage-services/service/gdc/gdclccn/05/00/35/18/v1/05003518v1/05003518v1.pdf"
rec={"name":"BURTON_DRAKE_1872","url":url}
try:
 r=requests.get(url,headers={"User-Agent":"Mozilla/5.0"},timeout=(15,90))
 rec.update(status=r.status_code,bytes=len(r.content),content_type=r.headers.get("content-type"),final_url=r.url,sha256=sha(r.content))
 if r.status_code==200 and r.content[:4]==b"%PDF":
  fp=PDF/"BURTON_DRAKE_1872.pdf";fp.write_bytes(r.content);rec["saved_file"]=str(fp.relative_to(ROOT))
  text="";engine=""
  try:
   import fitz
   doc=fitz.open(stream=r.content,filetype="pdf");text="\n".join(p.get_text("text") for p in doc);engine="PyMuPDF";rec["pdf_pages"]=len(doc)
  except Exception as e:
   rec["extract_error"]=repr(e)
  if text:
   tp=TXT/"BURTON_DRAKE_1872_FULL_TEXT.txt";tp.write_text(text,encoding="utf-8");rec["text_file"]=str(tp.relative_to(ROOT));rec["extract_engine"]=engine
  print("BURTON",r.status_code,len(r.content),"PDF",r.content[:4])
 else:
  print("BURTON",r.status_code,len(r.content),"not pdf")
except Exception as e:rec["error"]=repr(e);print("BURTON ERROR",repr(e))
(ROOT/"00_CONTROL"/"PHASE54_BURTON_RECOVERY.json").write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
# Correctly classify the Kumerloeve response, which was HTTP 200 HTML rather than a PDF.
kp=PDF/"KUMERLOEVE_1975.pdf"
if kp.exists():
 raw=kp.read_bytes()
 if not raw.startswith(b"%PDF"):
  new=WEB/"KUMERLOEVE_1975_NONPDF_HTML_RESPONSE.html"
  new.write_bytes(raw);kp.unlink()
  acq=ROOT/"00_CONTROL"/"PHASE54_SOURCE_ACQUISITION.json"
  data=json.loads(acq.read_text(encoding="utf-8"))
  for x in data:
   if x.get("name")=="KUMERLOEVE_1975":
    x["status_note"]="HTTP 200 response was HTML, not a PDF; original response preserved under 02_GAZETTEER_RECORDS; full text assessed from public web PDF extraction only."
    x["saved_file"]=str(new.relative_to(ROOT));x["text_file"]=None;x["pdf_pages"]=None;x["extract_engine"]=None;x["term_hits"]=[]
  acq.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
# Generate locality points from the captured GeoNames pages.
lake={"id":"162763","name":"Buḩayrat al ‘Utaybah","feature":"intermittent lake","lat":33.52516,"lon":36.63128,"role":"gazetteer feature point / lake reference only"}
village={"id":"162764","name":"‘Utaybah","feature":"populated place","lat":33.485064,"lon":36.608595,"role":"gazetteer settlement point / distinct from lake"}
R=6371.0088
p1,p2=math.radians(lake["lat"]),math.radians(village["lat"])
dl=math.radians(village["lat"]-lake["lat"]);do=math.radians(village["lon"]-lake["lon"])
a=math.sin(dl/2)**2+math.cos(p1)*math.cos(p2)*math.sin(do/2)**2
dist=2*R*math.asin(math.sqrt(a))
spatial={"crs":"EPSG:4326","distance_lake_to_village_km":round(dist,3),"features":[lake,village],"warning":"Neither point is a specimen coordinate. The lake point is a gazetteer point, not a surveyed shoreline centroid; the village point is a separate populated-place feature. Do not assign either point to MCZ 135-c records."}
(ROOT/"05_SPATIAL_REFERENCE"/"PHASE54_HISTORICAL_LOCALITY_REFERENCE.json").write_text(json.dumps(spatial,ensure_ascii=False,indent=2),encoding="utf-8")
geo={"type":"FeatureCollection","name":"Phase54_Bahr_Ataibe_reference_features","crs":{"type":"name","properties":{"name":"EPSG:4326"}},"features":[
{"type":"Feature","properties":{"name":lake["name"],"geonames_id":lake["id"],"feature_type":lake["feature"],"coordinate_role":lake["role"],"specimen_coordinate":False},"geometry":{"type":"Point","coordinates":[lake["lon"],lake["lat"]]}},
{"type":"Feature","properties":{"name":village["name"],"geonames_id":village["id"],"feature_type":village["feature"],"coordinate_role":village["role"],"specimen_coordinate":False},"geometry":{"type":"Point","coordinates":[village["lon"],village["lat"]]}}
]}
(ROOT/"05_SPATIAL_REFERENCE"/"PHASE54_LAKE_AND_VILLAGE_REFERENCE_POINTS.geojson").write_text(json.dumps(geo,ensure_ascii=False,indent=2),encoding="utf-8")
# Events and evidence classes.
events=[
["EV-1952-NMPC-CORANUS","1952-04-07/1952-04-10","Coranus aegyptius","1 male","K. Christiansen","Bahr Ataibe environs; paper suggests (?= Bahrat-el-Atēbe near Dimashk)","American University Beirut collection; specimen deposited NMPC","Kment & Jindra 2005 p.11","SEPARATE_TRUE_BUG_SPECIMEN_NOT_MCz_135c","near-lake unquantified"],
["EV-1953-PATAPIUS-235C","1953-04-07/1953-04-10","Patapius spinosus","18 males, 27 females","K. Christiansen","Bahr Ataibe","Published locality series no. 235-c","Hoberlandt 1983 p.103","SEPARATE_TRUE_BUG_SERIES_NOT_MCz_135c","locality name only; no coordinate"],
["EV-MCZ-235B","date not stated in inspected label","Tetramorium caespitum","1 imaged specimen","label/GBIF collector context","Bahr Ataibe; label series 235-b","MCZ Ent 543980; Phase42 label image","Phase42/43 evidence","DISTINCT_MCz_235B_NOT_235C_OR_135C","label text only; no precise coordinate"],
["EV-MCZ-135C","date not stated","Monomorium sp. (genus-level in GBIF)","6 MCZ records","Christiansen (GBIF locality string)","Bahr Ataibe; label series 135-c","MCZ Ent 843621–843626; original label image not recovered","Phases43–54","TARGET_UNRESOLVED","near-lake context only; no specimen georeference"],
["EV-CHRISTIANSEN-REGIONAL-1952-53","1952–1953","Collembola assemblage; multiple taxa","multiple specimens","K. Christiansen / Kenneth Allen Christiansen","Lebanon localities; Latakia oak grove and north Latakia pine forest, Syria","Psyche 65 (1958), pp.59–80","Christiansen 1958","REGIONAL_COLLECTING_CONTEXT_ONLY","published localities; no Bahr Ataibe record in inspected Part III"],
["EV-KUMERLOEVE-ATAIBE","historical, dates unspecified","Hemiechinus auritus","regional locality mentions","not specified","Ataibe among scattered Syrian records","Kumerloeve 1975 p.189","Kumerloeve 1975","MAMMAL_LOCALITY_CONTEXT_ONLY","not a specimen coordinate"]
]
with (ROOT/"04_EVIDENCE_REGISTERS"/"PHASE54_COLLECTING_EVENT_REGISTER.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["event_id","date","taxon","quantity","collector","verbatim_or_published_locality","collection_or_catalogue_context","source","relationship_to_135c","spatial_precision"]);w.writerows(events)
aliases=[
["Bahr Ataibe","entomological literature 1952/1953","lake environs","Bahrat-el-Atēbe near Dimashk suggested by Kment & Jindra","LIKELY_HISTORICAL_LAKE_MATCH","not precise specimen point"],
["Bahrat-el-Atēbe","Kment & Jindra 2005","historical lake name","explicit parenthetical interpretation of Bahr Ataibe","HIGH_NAME_MATCH_FOR_1952_PAPER","the paper itself retains question mark and 'env.'"],
["bahrat el-âtebe","Stübel/Guthe 1889","intermittent lake basin","historical cartographic spelling; outline based on Porter","HIGH_HISTORICAL_FEATURE_MATCH","seasonal basin; map outline provisional"],
["Bahr el Aateïbé","GeoNames alternate name","modern lake feature","GeoNames lake ID 162763","MODERN_GAZETTEER_ALIAS","point only"],
["Bahret el ‘Ateibe","GeoNames alternate name","modern lake feature","GeoNames lake ID 162763","MODERN_GAZETTEER_ALIAS","point only"],
["Buḩayrat al ‘Utaybah","GeoNames preferred feature name","modern intermittent lake","GeoNames ID 162763","MODERN_GAZETTEER_FEATURE","33.52516,36.63128 gazetteer point"],
["‘Utaybah / El Ateibe / Ateibeh","GeoNames alternate names","populated place","GeoNames ID 162764","DISTINCT_VILLAGE_FEATURE","33.485064,36.608595 gazetteer point; not the lake"],
["'Atêbe / Atabeh / 'Utaybah","Burton & Drake 1872","historical name debate","northern basin named Atêbe by Wetzstein and Atabeh by Beke; Burton prefers Utaybah, also name of village on western plain","HISTORICAL_DISTINCTION","lake basin and village must not be conflated"]
]
with (ROOT/"04_EVIDENCE_REGISTERS"/"PHASE54_TOPONYM_CROSSWALK.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["variant","source","entity_type","interpretation","decision","precision_note"]);w.writerows(aliases)
print(json.dumps({"burton_status":rec.get("status"),"burton_pdf_saved":bool(rec.get("saved_file")),"lake_village_distance_km":round(dist,3),"events":len(events),"aliases":len(aliases),"kumerloeve_response_reclassified":True},ensure_ascii=False,indent=2))
