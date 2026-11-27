import csv, json, xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone

ROOT = Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
RAW = ROOT / "01_DATA_RAW" / "GBIF" / "EXTRACTED_SY_0018211-261118162104854"
OUT = ROOT / "PHASE_02_GBIF_SYRIA_VALIDATION" / "01_QA"
META = RAW / "meta.xml"
OCC = RAW / "occurrence.txt"
NS = {"dwc": "http://rs.tdwg.org/dwc/text/"}
tree = ET.parse(META)
core = tree.find("dwc:core", NS)
idx = {}
for f in core.findall("dwc:field", NS):
    term = f.attrib.get("term", "")
    name = term.rsplit("/", 1)[-1]
    if "index" in f.attrib:
        idx[name] = int(f.attrib["index"])
    elif name == "geodeticDatum":
        pass

required = ["gbifID","license","basisOfRecord","eventDate","year","countryCode","decimalLatitude","decimalLongitude","coordinateUncertaintyInMeters","hasCoordinate","hasGeospatialIssues","kingdom","phylum","class","order","family","genus","species","taxonRank","datasetKey","datasetName","recordedBy","publishingCountry","issue","iucnRedListCategory"]
missing = [x for x in required if x not in idx]
if missing:
    raise RuntimeError("Missing required fields in meta.xml: " + ", ".join(missing))

counts = {k: Counter() for k in ["license","basisOfRecord","kingdom","year","countryCode","taxonRank","publishingCountry","iucnRedListCategory"]}
n=0; has_coord=0; valid_coord=0; invalid_coord=0; geospatial_issue_true=0
lat_values=[]; lon_values=[]; unique_datasets=set(); missing_year=0; missing_license=0; missing_basis=0; missing_taxon=0
issue_counts=Counter()
with OCC.open("r", encoding="utf-8", newline="") as fh:
    reader = csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)
    header = next(reader, None)
    for row in reader:
        if not row:
            continue
        n += 1
        def val(key):
            i=idx[key]
            return row[i].strip() if i < len(row) else ""
        for key in counts:
            v=val(key) or "[MISSING]"
            counts[key][v]+=1
        if not val("license"): missing_license+=1
        if not val("basisOfRecord"): missing_basis+=1
        if not val("year"): missing_year+=1
        if not val("species"): missing_taxon+=1
        if val("datasetKey"): unique_datasets.add(val("datasetKey"))
        if val("hasCoordinate").lower()=="true":
            has_coord+=1
        lat_s, lon_s = val("decimalLatitude"), val("decimalLongitude")
        if lat_s and lon_s:
            try:
                lat, lon = float(lat_s), float(lon_s)
                if -90 <= lat <= 90 and -180 <= lon <= 180:
                    valid_coord+=1
                    if len(lat_values)<100000:
                        lat_values.append(lat); lon_values.append(lon)
                else:
                    invalid_coord+=1
            except ValueError:
                invalid_coord+=1
        if val("hasGeospatialIssues").lower()=="true":
            geospatial_issue_true+=1
        for issue in val("issue").split(";"):
            if issue.strip(): issue_counts[issue.strip()]+=1

def write_counter(name, counter):
    path=OUT/(name.upper()+"_COUNTS.csv")
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f); w.writerow(["value","records"])
        w.writerows(sorted(counter.items(),key=lambda x:(-x[1],x[0])))
    return path.name

report = {
 "audit_utc": datetime.now(timezone.utc).isoformat(),
 "source_archive": "GBIF_SY_0018211-261118162104854.zip",
 "download_key": "0018211-261118162104854",
 "doi": "10.15468/dl.db66ec",
 "input_occurrence_rows": n,
 "unique_dataset_keys": len(unique_datasets),
 "hasCoordinate_true": has_coord,
 "decimal_coordinates_in_global_numeric_range": valid_coord,
 "decimal_coordinates_out_of_range_or_unparseable": invalid_coord,
 "hasGeospatialIssues_true": geospatial_issue_true,
 "missing_license": missing_license,
 "missing_basisOfRecord": missing_basis,
 "missing_year": missing_year,
 "missing_species_name": missing_taxon,
 "latitude_sample_min": min(lat_values) if lat_values else None,
 "latitude_sample_max": max(lat_values) if lat_values else None,
 "longitude_sample_min": min(lon_values) if lon_values else None,
 "longitude_sample_max": max(lon_values) if lon_values else None,
 "counts": {k: dict(v.most_common()) for k,v in counts.items()},
 "top_issue_flags": dict(issue_counts.most_common(30)),
 "interpretation_note": "This is a country-filtered GBIF archive audit, not a spatial point-in-polygon validation. hasCoordinate and hasGeospatialIssues are GBIF interpreted flags, not proof of coordinate accuracy. Occurrence-record counts are not abundance or true biodiversity richness."
}
files=[]
for k,c in counts.items(): files.append(write_counter(k,c))
files.append(write_counter("issue_flags",issue_counts))
(OUT/"GBIF_SYRIA_DWCA_QA_SUMMARY.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
md = ["# Syria GBIF DWCA — Initial QA", "", f"- Audit UTC: {report['audit_utc']}", f"- Occurrence rows: {n:,}", f"- Unique dataset keys: {len(unique_datasets):,}", f"- hasCoordinate=true: {has_coord:,}", f"- Coordinates numerically within global ranges: {valid_coord:,}", f"- Coordinates out of range/unparseable: {invalid_coord:,}", f"- hasGeospatialIssues=true: {geospatial_issue_true:,}", f"- Missing license: {missing_license:,}", f"- Missing basisOfRecord: {missing_basis:,}", f"- Missing year: {missing_year:,}", f"- Missing species name: {missing_taxon:,}", "", "## Important limitations", report["interpretation_note"], "", "## Output tables", *[f"- {x}" for x in files], ""]
(OUT/"GBIF_SYRIA_DWCA_QA_REPORT.md").write_text("\n".join(md),encoding="utf-8")
print(json.dumps({k:report[k] for k in ["input_occurrence_rows","unique_dataset_keys","hasCoordinate_true","decimal_coordinates_in_global_numeric_range","decimal_coordinates_out_of_range_or_unparseable","hasGeospatialIssues_true","missing_license","missing_basisOfRecord","missing_year","missing_species_name","latitude_sample_min","latitude_sample_max","longitude_sample_min","longitude_sample_max","top_issue_flags"]},indent=2,ensure_ascii=False))
print("QA_OUTPUT",OUT)
