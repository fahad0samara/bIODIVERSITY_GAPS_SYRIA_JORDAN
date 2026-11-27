import csv, json, xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import geopandas as gpd
import numpy as np
import shapely

ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
RAW=ROOT/"01_DATA_RAW"/"GBIF"/"EXTRACTED_SY_0018211-261118162104854"
SHP=ROOT/"01_DATA_RAW"/"BOUNDARIES"/"NE_10M_ADMIN_0_COUNTRIES_5_1_1"/"ne_10m_admin_0_countries.shp"
OUT=ROOT/"PHASE_02_GBIF_SYRIA_VALIDATION"/"01_QA"
gdf=gpd.read_file(SHP)
syria=gdf[gdf["SOVEREIGNT"].astype(str).str.casefold()=="syria"]
if len(syria)!=1: raise RuntimeError(f"Expected one Syria polygon, found {len(syria)}")
poly=syria.geometry.iloc[0]
if gdf.crs is None or str(gdf.crs)!="EPSG:4326": raise RuntimeError(f"Unexpected boundary CRS: {gdf.crs}")
tree=ET.parse(RAW/"meta.xml")
core=tree.find("{http://rs.tdwg.org/dwc/text/}core")
idx={f.attrib["term"].rsplit("/",1)[-1]:int(f.attrib["index"]) for f in core.findall("{http://rs.tdwg.org/dwc/text/}field") if "index" in f.attrib}
need=["gbifID","decimalLatitude","decimalLongitude","hasCoordinate","hasGeospatialIssues","basisOfRecord","license","datasetKey","year","countryCode"]
missing=[x for x in need if x not in idx]
if missing: raise RuntimeError("Missing fields: "+str(missing))
lat=[]; lon=[]; ids=[]; issues=[]; bases=[]; licenses=[]; datasets=[]; years=[]; total=0; no_coord=0; invalid=0
with (RAW/"occurrence.txt").open("r",encoding="utf-8",newline="") as f:
    rd=csv.reader(f,delimiter="\t",quoting=csv.QUOTE_NONE); next(rd,None)
    for row in rd:
        if not row: continue
        total+=1
        def v(k):
            i=idx[k]; return row[i].strip() if i<len(row) else ""
        a,b=v("decimalLatitude"),v("decimalLongitude")
        if not a or not b:
            no_coord+=1; continue
        try:
            y,x=float(a),float(b)
            if not (-90<=y<=90 and -180<=x<=180): invalid+=1; continue
        except ValueError:
            invalid+=1; continue
        lat.append(y); lon.append(x); ids.append(v("gbifID")); issues.append(v("hasGeospatialIssues")); bases.append(v("basisOfRecord")); licenses.append(v("license")); datasets.append(v("datasetKey")); years.append(v("year"))
pts=shapely.points(np.asarray(lon),np.asarray(lat))
inside=np.asarray(shapely.covers(poly,pts),dtype=bool)
inside_n=int(inside.sum()); outside_n=int((~inside).sum())
inside_issues=Counter(issues[i] or "[MISSING]" for i in range(len(issues)) if inside[i])
outside_issues=Counter(issues[i] or "[MISSING]" for i in range(len(issues)) if not inside[i])
inside_basis=Counter(bases[i] or "[MISSING]" for i in range(len(bases)) if inside[i])
inside_license=Counter(licenses[i] or "[MISSING]" for i in range(len(licenses)) if inside[i])
inside_year=Counter(years[i] or "[MISSING]" for i in range(len(years)) if inside[i])
inside_datasets={datasets[i] for i in range(len(datasets)) if inside[i] and datasets[i]}
outside_examples=[]
for i,flag in enumerate(inside):
    if not flag and len(outside_examples)<25:
        outside_examples.append({"gbifID":ids[i],"latitude":lat[i],"longitude":lon[i],"hasGeospatialIssues":issues[i]})
summary={
 "audit_utc":datetime.now(timezone.utc).isoformat(),
 "boundary_source":"Natural Earth Admin 0 Countries 1:10m v5.1.1",
 "boundary_feature":"Syria (SOVEREIGNT=Syria)",
 "boundary_crs":str(gdf.crs),
 "boundary_geometry_valid":bool(poly.is_valid),
 "boundary_bounds":[float(x) for x in poly.bounds],
 "archive_records":total,
 "records_with_no_coordinate_pair":no_coord,
 "invalid_or_unparseable_coordinate_pairs":invalid,
 "coordinate_pairs_tested":len(lat),
 "point_in_syria_including_boundary":inside_n,
 "coordinate_points_outside_syria":outside_n,
 "share_of_coordinate_points_inside_syria_pct":round(100*inside_n/len(lat),4) if lat else None,
 "share_of_all_archive_records_inside_syria_pct":round(100*inside_n/total,4) if total else None,
 "inside_hasGeospatialIssues":dict(inside_issues),
 "outside_hasGeospatialIssues":dict(outside_issues),
 "inside_basisOfRecord":dict(inside_basis.most_common()),
 "inside_license":dict(inside_license.most_common()),
 "inside_year_top20":dict(inside_year.most_common(20)),
 "unique_dataset_keys_inside":len(inside_datasets),
 "inside_coordinate_bounds":[min(lon[i] for i,x in enumerate(inside) if x),min(lat[i] for i,x in enumerate(inside) if x),max(lon[i] for i,x in enumerate(inside) if x),max(lat[i] for i,x in enumerate(inside) if x)] if inside_n else None,
 "outside_examples_first25":outside_examples,
 "caveat":"Natural Earth is a cartographic boundary dataset showing de facto boundaries. Point-in-polygon is a country-scope QA screen, not a substitute for checking coordinate uncertainty, datum, geospatial issue flags, or disputed boundary interpretation."
}
(OUT/"GBIF_SYRIA_POINT_IN_POLYGON_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
for name,c in [("INSIDE_BASISOFRECORD",inside_basis),("INSIDE_LICENSE",inside_license),("INSIDE_YEAR",inside_year),("INSIDE_GEOSPATIAL_ISSUES",inside_issues)]:
    with (OUT/(name+"_COUNTS.csv")).open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f); w.writerow(["value","records"]); w.writerows(sorted(c.items(),key=lambda x:(-x[1],x[0])))
print(json.dumps({k:v for k,v in summary.items() if k!="outside_examples_first25"},indent=2,ensure_ascii=False))
