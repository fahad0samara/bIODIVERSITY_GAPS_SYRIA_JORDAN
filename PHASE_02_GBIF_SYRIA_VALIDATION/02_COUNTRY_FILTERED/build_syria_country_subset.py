import csv, json, xml.etree.ElementTree as ET, hashlib
from pathlib import Path
from datetime import datetime, timezone
import geopandas as gpd
import numpy as np
import shapely

ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
RAW=ROOT/"01_DATA_RAW"/"GBIF"/"EXTRACTED_SY_0018211-261118162104854"
SHP=ROOT/"01_DATA_RAW"/"BOUNDARIES"/"NE_10M_ADMIN_0_COUNTRIES_5_1_1"/"ne_10m_admin_0_countries.shp"
OUT=ROOT/"PHASE_02_GBIF_SYRIA_VALIDATION"/"02_COUNTRY_FILTERED"
tree=ET.parse(RAW/"meta.xml")
core=tree.find("{http://rs.tdwg.org/dwc/text/}core")
fields=[]
for f in core.findall("{http://rs.tdwg.org/dwc/text/}field"):
    if "index" in f.attrib:
        fields.append((int(f.attrib["index"]),f.attrib.get("term","").rsplit("/",1)[-1]))
fields.sort()
names=[x[1] for x in fields]
if len(names)!=len(set(names)): raise RuntimeError("Duplicate Darwin Core field names")
idx={name:i for i,name in fields}
gdf=gpd.read_file(SHP)
poly=gdf.loc[gdf["SOVEREIGNT"].astype(str).str.casefold()=="syria","geometry"].iloc[0]
# Pass 1: classify coordinate-bearing records by geometry.
coord_ids=[]; coords=[]; invalid_ids=set()
with (RAW/"occurrence.txt").open("r",encoding="utf-8",newline="") as f:
    rd=csv.reader(f,delimiter="\t",quoting=csv.QUOTE_NONE); next(rd,None)
    for row in rd:
        if not row: continue
        a=row[idx["decimalLatitude"]].strip() if idx["decimalLatitude"]<len(row) else ""
        b=row[idx["decimalLongitude"]].strip() if idx["decimalLongitude"]<len(row) else ""
        if not a or not b: continue
        try:
            y,x=float(a),float(b)
            if -90<=y<=90 and -180<=x<=180:
                coord_ids.append(row[idx["gbifID"]]); coords.append((x,y))
            else: invalid_ids.add(row[idx["gbifID"]])
        except ValueError: invalid_ids.add(row[idx["gbifID"]])
pts=shapely.points(np.asarray([x for x,y in coords]),np.asarray([y for x,y in coords]))
inside_mask=np.asarray(shapely.covers(poly,pts),dtype=bool)
inside_ids={coord_ids[i] for i,v in enumerate(inside_mask) if v}
outside_ids={coord_ids[i] for i,v in enumerate(inside_mask) if not v}
inside_path=OUT/"GBIF_SYRIA_OCCURRENCES_POINT_IN_POLYGON.csv"
outside_path=OUT/"GBIF_SYRIA_COORDINATES_OUTSIDE_COUNTRY_REVIEW.csv"
extra=["geodeticDatum_assumed_by_DWCA_default","country_scope_status"]
counts={"inside":0,"outside":0,"no_coordinate":0,"invalid_coordinate":0}
with (RAW/"occurrence.txt").open("r",encoding="utf-8",newline="") as src, inside_path.open("w",encoding="utf-8",newline="") as fi, outside_path.open("w",encoding="utf-8",newline="") as fo:
    rd=csv.reader(src,delimiter="\t",quoting=csv.QUOTE_NONE); next(rd,None)
    wi=csv.writer(fi); wo=csv.writer(fo)
    wi.writerow(names+extra)
    wo.writerow(["gbifID","decimalLatitude","decimalLongitude","hasGeospatialIssues","basisOfRecord","license","countryCode","datasetKey","datasetName","scientificName","year","issue","country_scope_status"])
    for row in rd:
        if not row: continue
        rid=row[idx["gbifID"]]
        if rid in inside_ids:
            wi.writerow(row+["WGS84","INSIDE_NATURAL_EARTH_SYRIA"])
            counts["inside"]+=1
        elif rid in outside_ids:
            def v(k): return row[idx[k]] if idx[k]<len(row) else ""
            wo.writerow([v(k) for k in ["gbifID","decimalLatitude","decimalLongitude","hasGeospatialIssues","basisOfRecord","license","countryCode","datasetKey","datasetName","scientificName","year","issue"]]+["OUTSIDE_NATURAL_EARTH_SYRIA"])
            counts["outside"]+=1
        else:
            counts["no_coordinate"]+=1
manifest={
 "created_utc":datetime.now(timezone.utc).isoformat(),
 "source_archive":"GBIF_SY_0018211-261118162104854.zip",
 "source_doi":"10.15468/dl.db66ec",
 "boundary":"Natural Earth Admin 0 Countries 1:10m v5.1.1; Syria polygon; EPSG:4326",
 "filter":"shapely.covers(point, Syria polygon), includes points on polygon boundary",
 "source_archive_rows":sum(counts.values()),
 "counts":counts,
 "inside_subset_file":inside_path.name,
 "inside_subset_bytes":inside_path.stat().st_size,
 "inside_subset_sha256":hashlib.sha256(inside_path.read_bytes()).hexdigest(),
 "outside_review_file":outside_path.name,
 "outside_review_bytes":outside_path.stat().st_size,
 "outside_review_sha256":hashlib.sha256(outside_path.read_bytes()).hexdigest(),
 "coordinate_fields":"All indexed Darwin Core core fields retained; DWCA geodeticDatum default is represented as an explicit WGS84 assumption column.",
 "caveat":"This is a geographic country-scope subset, not a final taxonomic or positional-quality cleaned dataset. Outside points are quarantined for review, not deleted. Original DWCA archive and extraction remain unchanged."
}
(OUT/"COUNTRY_FILTER_MANIFEST.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(manifest,indent=2,ensure_ascii=False))
