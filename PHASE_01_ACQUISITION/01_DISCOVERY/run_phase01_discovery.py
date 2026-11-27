import json, hashlib, platform, sys, importlib.util, time
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT = Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PHASE = ROOT / "PHASE_01_ACQUISITION"
OUT = PHASE / "01_DISCOVERY"
CONTROL = PHASE / "00_CONTROL"
API = "https://api.gbif.org/v1/occurrence/search"
session = requests.Session()
session.headers.update({"User-Agent":"Biodiversity-Gaps-Syria-Jordan/0.2 (phase 01 reproducible discovery)"})

# Immutable pre-phase baseline: all existing files outside this new phase directory.
baseline = {}
for p in sorted(ROOT.rglob("*")):
    if p.is_file() and PHASE not in p.parents:
        try:
            baseline[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
        except Exception as e:
            baseline[str(p.relative_to(ROOT))] = "READ_ERROR:" + repr(e)
(CONTROL / "PRE_PHASE_01_SHA256_BASELINE.json").write_text(
    json.dumps({"created_utc":datetime.now(timezone.utc).isoformat(),"files":baseline},indent=2),encoding="utf-8")

def get(params):
    response = session.get(API, params=params, timeout=90)
    response.raise_for_status()
    return response.json()

result = {
 "project":"Biodiversity Observation Coverage and Spatial Monitoring Gaps in Syria and Jordan",
 "phase":"01 acquisition discovery; no occurrence records downloaded",
 "retrieved_utc":datetime.now(timezone.utc).isoformat(),
 "api":API,
 "method":"Count-only occurrence search and one-facet-at-a-time summaries; no pagination or bulk extraction.",
 "countries":{},
 "limitations":[
  "GBIF country filters are discovery filters only; coordinates must later be checked against authoritative country polygons.",
  "hasCoordinate=true does not establish coordinate precision, correctness, or ecological validity.",
  "hasGeospatialIssue=false is only GBIF's interpreted flag and does not replace independent QA.",
  "Facet counts can overlap only according to the queried facet and should not be summed across categories.",
  "Live counts may change; this discovery output is timestamped and is not a citable occurrence download.",
  "No taxon absence, abundance, population size, or biodiversity richness inference is supported by record counts."
 ]
}
facets = [("kingdom",100),("basisOfRecord",100),("license",100),("year",100),("datasetKey",100)]
for code,name in [("SY","Syria"),("JO","Jordan")]:
    c={"country_code":code,"country_name":name}
    for label, extra in [
      ("all_records",{}),
      ("with_coordinates",{"hasCoordinate":"true"}),
      ("coordinates_no_gbif_geospatial_issue",{"hasCoordinate":"true","hasGeospatialIssue":"false"})
    ]:
      try:
        q={"country":code,"limit":0}; q.update(extra)
        data=get(q); c[label]={"count":data.get("count"),"status":"OK"}
      except Exception as e: c[label]={"status":"ERROR","error":repr(e)}
    c["coordinate_facets"]={}
    for facet,limit in facets:
      try:
        q={"country":code,"hasCoordinate":"true","limit":0,"facet":facet,"facetLimit":limit}
        data=get(q)
        c["coordinate_facets"][facet]={
          "count":data.get("count"),
          "values":data.get("facets",[{}])[0].get("counts",[]) if data.get("facets") else [],
          "status":"OK"
        }
      except Exception as e:
        c["coordinate_facets"][facet]={"status":"ERROR","error":repr(e)}
      time.sleep(0.25)
    result["countries"][code]=c

result["python_environment"]={
 "version":sys.version,"platform":platform.platform(),
 "packages":{p:bool(importlib.util.find_spec(p)) for p in
 ["requests","pandas","geopandas","shapely","pyproj","rasterio","pyogrio","matplotlib","scipy"]}
}
result["baseline_file_count"]=len(baseline)
(OUT/"GBIF_PHASE01_DISCOVERY.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")

lines=[
 "# Phase 01 — GBIF Discovery and Acquisition Readiness",
 "",
 f"Retrieved UTC: {result['retrieved_utc']}",
 "",
 "## Count summary",
 "",
 "| Country | All records | With coordinates | Coordinates, GBIF geospatial issue=false |",
 "|---|---:|---:|---:|"
]
for code,name in [("SY","Syria"),("JO","Jordan")]:
    c=result["countries"][code]
    def val(k):
        v=c.get(k,{})
        return v.get("count","ERROR") if v.get("status")=="OK" else "ERROR"
    lines.append(f"| {name} ({code}) | {val('all_records')} | {val('with_coordinates')} | {val('coordinates_no_gbif_geospatial_issue')} |")
for code,name in [("SY","Syria"),("JO","Jordan")]:
    c=result["countries"][code]
    lines += ["",f"## {name}: coordinate-record facets",""]
    for facet,info in c["coordinate_facets"].items():
        lines += [f"### {facet}",""]
        if info.get("status")=="OK":
            lines += ["| Value | Count |","|---|---:|"]
            for x in info.get("values",[]):
                lines.append(f"| {x.get('name')} | {x.get('count')} |")
        else: lines.append("Facet query failed: "+info.get("error","unknown"))
        lines.append("")
lines += [
 "## Acquisition decision and safeguards",
 "",
 "- Taxonomic scope retained as All Taxa for discovery; no taxonomic group is excluded at this stage.",
 "- No bulk download was submitted. GBIF occurrence search is capped at 100,000 results per query and 300 records per page; it is not suitable for complete national extraction at this scale.",
 "- GBIF's asynchronous download service requires a registered GBIF account and authenticated username/password. Credentials must not be placed in scripts, project files, or chat.",
 "- Next safe path: use the GBIF website while signed in, or a locally configured secure credential mechanism, to request a country-filtered DWCA download for SY and JO separately; retain each download key, DOI, citation, metadata, and license breakdown.",
 "- Do not proceed with a large authenticated download until the user confirms a secure authenticated session is available. This phase performs discovery only.",
 "",
 "## Key limitations",
 ""
] + ["- "+x for x in result["limitations"]]
(OUT/"PHASE_01_DISCOVERY_REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")

# Verify that every pre-existing file remains byte-identical.
verification={}
for rel, expected in baseline.items():
    p=ROOT/rel
    actual=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "MISSING"
    verification[rel]={"expected":expected,"actual":actual,"match":actual==expected}
failures=[k for k,v in verification.items() if not v["match"]]
(CONTROL/"PRE_PHASE_01_INTEGRITY_VERIFICATION.json").write_text(
 json.dumps({"verified_utc":datetime.now(timezone.utc).isoformat(),"checked":len(verification),"failures":failures,"files":verification},indent=2),encoding="utf-8")
print(json.dumps({"status":"PASS" if not failures else "FAIL","baseline_files":len(baseline),"integrity_failures":failures,
 "counts":{code:{k:result["countries"][code].get(k,{}).get("count") for k in ["all_records","with_coordinates","coordinates_no_gbif_geospatial_issue"]} for code in ["SY","JO"]},
 "output":str(OUT),"retrieved_utc":result["retrieved_utc"]},indent=2))
