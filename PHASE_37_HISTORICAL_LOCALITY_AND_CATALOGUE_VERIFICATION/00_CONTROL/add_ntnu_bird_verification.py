import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
import pandas as pd,mgrs
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION")
P=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION")
f=pd.read_csv(O/"03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_BIRD_DWC_MATCHED_SOURCE_RECORDS.csv",low_memory=False).iloc[0]
mgrid=str(f.fieldNumber).split("cartographicCoordinates:")[-1].strip()
lat,lon=mgrs.MGRS().toLatLon(mgrid)
pub_lat=float(f.decimalLatitude);pub_lon=float(f.decimalLongitude)
gb=pd.read_csv(P/"03_GEOREFERENCE_ASSESSMENT/PHASE36_396_RECORD_SOURCE_TRACEABILITY.csv",low_memory=False)
g=gb[gb.catalogNumber.astype(str).str.casefold().eq(str(f.catalogNumber).casefold())].iloc[0]
gb_lat=float(g.decimalLatitude_source);gb_lon=float(g.decimalLongitude_source)
from pyproj import Geod
geod=Geod(ellps="WGS84")
def dist(a,b,c,d):return geod.inv(b,a,d,c)[2]
result={"catalogNumber":f.catalogNumber,"occurrenceID":f.occurrenceID,"publisher_country":f.country,"publisher_stateProvince":f.stateProvince,"publisher_county":f.county,"publisher_locality":f.locality,"publisher_occurrenceRemarks":f.occurrenceRemarks,"fieldNumber":f.fieldNumber,"MGRS_reference":mgrid,"MGRS_decoded_latitude":lat,"MGRS_decoded_longitude":lon,"publisher_decimalLatitude":pub_lat,"publisher_decimalLongitude":pub_lon,"gbif_decimalLatitude":gb_lat,"gbif_decimalLongitude":gb_lon,"distance_mgrs_to_publisher_coordinate_m":dist(lat,lon,pub_lat,pub_lon),"distance_publisher_to_gbif_m":dist(pub_lat,pub_lon,gb_lat,gb_lon),"coordinateUncertaintyInMeters":float(f.coordinateUncertaintyInMeters),"interpretation":"MGRS reference decodes to the same rounded 35N,38E point. Despite the MGRS string's numeric precision, publisher uncertainty is 100 km and locality is only Syria / Hamah / Salamiyah; do not treat as a metre-accurate site coordinate."}
(O/"03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_BIRD_MGRS_DECODE.json").write_text(json.dumps(result,indent=2,ensure_ascii=False,default=str),encoding="utf-8")
summary=json.loads((O/"04_REPORTS/PHASE37_SUMMARY.json").read_text(encoding="utf-8"))
summary["ntnu_bird_collection_direct_source_check"]={"archive_rows_matched":1,"archive_bytes":2960196,"archive_sha256":"2b483c79a0844af0f4495a16f50a0947de30235f0c961bcbfdc6b8bc44a44d47","catalogue_number":str(f.catalogNumber),"publisher_locality":{"country":str(f.country),"stateProvince":str(f.stateProvince),"county":str(f.county),"locality":str(f.locality)},"fieldNumber":str(f.fieldNumber),"MGRS_decoded_latitude":lat,"MGRS_decoded_longitude":lon,"distance_MGRS_to_publisher_coordinate_m":result["distance_mgrs_to_publisher_coordinate_m"],"publisher_coordinate_uncertainty_m":float(f.coordinateUncertaintyInMeters),"interpretation":result["interpretation"]}
(O/"04_REPORTS/PHASE37_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False,default=str),encoding="utf-8")
report=O/"04_REPORTS/PHASE_37_REPORT.md"
s=report.read_text(encoding="utf-8")
s += f"""
## NTNU University Museum — bird collection (one record)
- Retrieved the separate NTNU bird-collection archive (2,960,196 bytes; SHA-256 2b483c79a0844af0f4495a16f50a0947de30235f0c961bcbfdc6b8bc44a44d47).
- Matched the GBIF record to the publisher archive by catalogue number {f.catalogNumber}.
- The publisher record gives country Syria, state/province {f.stateProvince}, county {f.county}, and locality {f.locality}.
- Its fieldNumber includes MGRS reference {mgrid}, which decodes to {lat:.8f}°N, {lon:.8f}°E.
- The decoded point is only {result['distance_mgrs_to_publisher_coordinate_m']:.2f} m from the publisher decimal coordinate, but the publisher explicitly assigns 100,000 m uncertainty.

**Interpretation:** the grid reference independently confirms the coarse 35°N, 38°E coordinate. It does not justify metre-level precision or an exact site assignment because the publisher's stated uncertainty remains 100 km and the locality text is broad.
"""
s += "\nAdditional output: 03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_BIRD_MGRS_DECODE.json and PHASE37_NTNU_BIRD_DWC_CROSSWALK.csv.\n"
report.write_text(s,encoding="utf-8")
qa=json.loads((O/"04_REPORTS/PHASE37_FINAL_QA.json").read_text(encoding="utf-8"))
qa["checks"]["ntnu_bird_record_matched_to_publisher_archive"]=True
qa["checks"]["ntnu_bird_mgrs_reference_decoded"]=True
qa["checks"]["ntnu_bird_uncertainty_preserved_100km"]=float(f.coordinateUncertaintyInMeters)==100000
qa["counts"]["ntnu_bird_archive_bytes"]=2960196
qa["counts"]["ntnu_bird_catalogue_records_matched"]=1
(O/"04_REPORTS/PHASE37_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
files=[]
for x in sorted(O.rglob("*")):
 if x.is_file() and x.name!="PHASE_37_SHA256_MANIFEST.json":files.append({"path":x.relative_to(O).as_posix(),"bytes":x.stat().st_size,"sha256":hashlib.sha256(x.read_bytes()).hexdigest()})
(O/"PHASE_37_SHA256_MANIFEST.json").write_text(json.dumps({"phase":37,"generated_utc":datetime.now(timezone.utc).isoformat(),"file_count":len(files),"files":files},indent=2),encoding="utf-8")
m=json.loads((O/"PHASE_37_SHA256_MANIFEST.json").read_text(encoding="utf-8"));bad=[]
for e in m["files"]:
 x=O/e["path"]
 if not x.is_file() or x.stat().st_size!=e["bytes"] or hashlib.sha256(x.read_bytes()).hexdigest()!=e["sha256"]:bad.append(e["path"])
print(json.dumps({"ntnu_bird_record":result,"qa":qa,"manifest_files":len(files),"manifest_failures":bad},indent=2,ensure_ascii=False,default=str))
