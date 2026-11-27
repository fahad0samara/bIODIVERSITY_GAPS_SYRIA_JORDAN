from pathlib import Path
import xml.etree.ElementTree as ET, pandas as pd, json, datetime
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
RAW=ROOT/"01_DATA_RAW"/"GBIF"/"EXTRACTED_SY_0018211-261118162104854"
INP=ROOT/"PHASE_02_GBIF_SYRIA_VALIDATION"/"02_COUNTRY_FILTERED"/"GBIF_SYRIA_OCCURRENCES_POINT_IN_POLYGON.csv"
OUT=ROOT/"PHASE_03_SYRIA_RECORD_PROFILE"/"01_PROFILE"
def local(tag): return tag.rsplit("}",1)[-1]
def first_text(node,name):
    for e in node.iter():
        if local(e.tag)==name and e.text and e.text.strip(): return e.text.strip()
    return ""
metadata={}
for p in (RAW/"dataset").glob("*.xml"):
    try:
        root=ET.parse(p).getroot()
        title=first_text(root,"title")
        creator=""
        for e in root.iter():
            if local(e.tag)=="creator":
                org=first_text(e,"organizationName")
                surname=first_text(e,"surName")
                creator=org or surname
                if creator: break
        doi=""
        for e in root.iter():
            if local(e.tag)=="alternateIdentifier" and e.text and e.text.strip().startswith("10."):
                doi=e.text.strip(); break
        metadata[p.stem]={"datasetKey":p.stem,"metadata_title":title or "[TITLE_MISSING]","creator_or_organization":creator or "[CREATOR_MISSING]","dataset_doi":doi}
    except Exception as ex:
        metadata[p.stem]={"datasetKey":p.stem,"metadata_title":"[XML_PARSE_ERROR]","creator_or_organization":"","dataset_doi":"","parse_error":str(ex)}
df=pd.read_csv(INP,usecols=["datasetKey","datasetName"],dtype=str,low_memory=False)
g=df.groupby("datasetKey",dropna=False).size().rename("in_country_records").reset_index()
g["datasetName_in_occurrence"]=g["datasetKey"].map(df.groupby("datasetKey")["datasetName"].agg(lambda s: next((x for x in s if pd.notna(x) and str(x).strip()),"")))
g["metadata_title"]=g["datasetKey"].map({k:v["metadata_title"] for k,v in metadata.items()})
g["creator_or_organization"]=g["datasetKey"].map({k:v["creator_or_organization"] for k,v in metadata.items()})
g["dataset_doi"]=g["datasetKey"].map({k:v["dataset_doi"] for k,v in metadata.items()})
g["resolved_dataset_title"]=g["datasetName_in_occurrence"].where(g["datasetName_in_occurrence"].notna() & (g["datasetName_in_occurrence"].astype(str).str.strip()!=""),g["metadata_title"])
g["metadata_resolution_status"]=g["metadata_title"].notna().map({True:"EML_METADATA_FOUND",False:"EML_METADATA_NOT_FOUND"})
g=g.sort_values("in_country_records",ascending=False)
g.to_csv(OUT/"ENRICHED_DATASET_SOURCE_PROFILE.csv",index=False)
top10=float(g.head(10)["in_country_records"].sum()/g["in_country_records"].sum()*100)
summary={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"dataset_xml_files_available":len(metadata),"in_country_dataset_keys":int(g["datasetKey"].nunique()),"keys_with_eml_metadata":int(g["metadata_title"].notna().sum()),"keys_without_eml_metadata":int(g["metadata_title"].isna().sum()),"top10_dataset_keys_share_pct":round(top10,3),"top20_dataset_keys_share_pct":round(float(g.head(20)["in_country_records"].sum()/g["in_country_records"].sum()*100),3),"top20_sources":g.head(20).to_dict(orient="records"),"note":"Dataset names are enriched from the archive's EML metadata by datasetKey; raw occurrence fields remain unchanged."}
(OUT/"DATASET_METADATA_ENRICHMENT_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(summary,indent=2,ensure_ascii=False))
