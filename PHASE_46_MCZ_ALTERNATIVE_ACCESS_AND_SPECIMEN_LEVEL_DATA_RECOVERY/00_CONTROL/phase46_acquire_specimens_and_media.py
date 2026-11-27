import requests,json,uuid,pathlib,time,html
root=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_46_MCZ_ALTERNATIVE_ACCESS_AND_SPECIMEN_LEVEL_DATA_RECOVERY"); out=root/"01_MCZBASE_PUBLIC_ACCESS"; media=root/"02_ALTERNATIVE_DATA_ENDPOINTS"
s=requests.Session(); s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"application/json,text/html,*/*"})
ids=["843621","843622","843623","843624","843625","843626"]
rows=[]
for cat in ids:
 p={"method":"executeFixedSearch","returnformat":"json","result_id":str(uuid.uuid4()),"cat_num":cat,"pagesize":"50","recordstartindex":"0","recordendindex":"49"}
 r=s.get("https://mczbase.mcz.harvard.edu/specimens/component/search.cfc",params=p,timeout=(10,25))
 data=r.json()
 (out/f"MCZBASE_SPECIMEN_{cat}.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
 for rec in data:
  rows.append({"cat_num":cat,"guid":rec.get("GUID"),"scientific_name":rec.get("SCIENTIFIC_NAME"),"verbatim_locality":rec.get("VERBATIMLOCALITY"),"spec_locality":rec.get("SPEC_LOCALITY"),"locality_remarks":rec.get("LOCALITY_REMARKS"),"collector":rec.get("COLLECTORS"),"date_collected":rec.get("DATE_COLLECTED"),"began_date":rec.get("BEGAN_DATE"),"ended_date":rec.get("ENDED_DATE"),"latitude":rec.get("DEC_LAT"),"longitude":rec.get("DEC_LONG"),"uncertainty_m":rec.get("COORDINATEUNCERTAINTYINMETERS"),"georef_method":rec.get("GEOREFMETHOD"),"lat_long_source":rec.get("LAT_LONG_REF_SOURCE"),"media":rec.get("MEDIA"),"recordcount":rec.get("recordcount"),"part_detail":rec.get("PARTDETAIL"),"custom_id_type":rec.get("MYCUSTOMIDTYPE")})
 time.sleep(.3)
(root/"03_SPECIMEN_CROSSWALK"/"PHASE46_MCZBASE_SIX_SPECIMEN_CROSSWALK.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
# documented MediaSearch.cfm filters; test media by specimen relationship
tests=[]
for cat in ids:
 for params in [
  {"relationship":"shows cataloged_item","related_to":f"MCZ Ent {cat}"},
  {"related_to":f"MCZ Ent {cat}"},
  {"media_type":"image","related_to":f"MCZ Ent {cat}"},
 ]:
  url="https://mczbase.mcz.harvard.edu/MediaSearch.cfm"
  try:
   rr=s.get(url,params={"action":"search",**params},timeout=(10,20))
   item={"cat_num":cat,"params":params,"status":rr.status_code,"url":rr.url,"content_type":rr.headers.get("Content-Type"),"text":rr.text[:4000]}
   try:item["json"]=rr.json()
   except:pass
  except Exception as e:item={"cat_num":cat,"params":params,"error":repr(e)}
  tests.append(item); time.sleep(.2)
(media/"PHASE46_MEDIA_SEARCH_TESTS.json").write_text(json.dumps(tests,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"specimen_rows":rows,"media_tests":[{k:v for k,v in x.items() if k!="text"} for x in tests]},ensure_ascii=False,indent=2)[:18000])
