from pathlib import Path
import geopandas as gpd, pandas as pd, json, datetime, hashlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm, Normalize

ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
GPKG=ROOT/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"/"01_HEX_COVERAGE"/"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg"
SHP=ROOT/"01_DATA_RAW"/"BOUNDARIES"/"NE_10M_ADMIN_0_COUNTRIES_5_1_1"/"ne_10m_admin_0_countries.shp"
OUT=ROOT/"PHASE_05_SOURCE_BIAS_STRATIFICATION"/"01_SOURCE_STRATIFICATION"
MAP=ROOT/"04_MAPS"
g=gpd.read_file(GPKG)
country=gpd.read_file(SHP)
syria=country[country["SOVEREIGNT"].astype(str).str.casefold()=="syria"][["geometry"]].to_crs(g.crs)
# Basis-of-record profile is aggregated from the exact country-filtered input.
inp=ROOT/"PHASE_02_GBIF_SYRIA_VALIDATION"/"02_COUNTRY_FILTERED"/"GBIF_SYRIA_OCCURRENCES_POINT_IN_POLYGON.csv"
df=pd.read_csv(inp,usecols=["basisOfRecord"],dtype=str,low_memory=False)
basis=df["basisOfRecord"].fillna("[MISSING]").value_counts()
obs=int(basis.get("HUMAN_OBSERVATION",0)+basis.get("MACHINE_OBSERVATION",0)+basis.get("OBSERVATION",0))
spec=int(basis.get("PRESERVED_SPECIMEN",0)+basis.get("LIVING_SPECIMEN",0)+basis.get("MATERIAL_SAMPLE",0)+basis.get("FOSSIL_SPECIMEN",0))
generic=int(basis.get("OCCURRENCE",0))
other=int(len(df)-obs-spec-generic)
g["observation_share_pct"]=100*g["observation_records"]/g["record_count"].replace(0,pd.NA)
g["specimen_material_share_pct"]=100*g["specimen_material_records"]/g["record_count"].replace(0,pd.NA)
g["unclassified_occurrence_records"]=0
g.loc[g["record_count"]>0,"unclassified_occurrence_records"]=g.loc[g["record_count"]>0,"record_count"]-g.loc[g["record_count"]>0,"observation_records"]-g.loc[g["record_count"]>0,"specimen_material_records"]
cols=["cell_id","cell_area_km2","record_count","observation_records","observation_share_pct","specimen_material_records","specimen_material_share_pct","unclassified_occurrence_records","unique_dataset_keys","unique_taxon_keys","unique_species_keys","dominant_dataset_key","dominant_dataset_records","dominant_dataset_share_pct","coverage_class"]
g[cols].to_csv(OUT/"HEX_SOURCE_BIAS_PROFILE.csv",index=False)
def draw(metric,title,filename,log=False,vmin=None,vmax=None):
    fig,ax=plt.subplots(figsize=(11,10))
    plot=g.copy()
    field=metric+"_plot"
    plot[field]=plot[metric].where(plot["record_count"]>0)
    kwargs={"column":field,"ax":ax,"legend":True,"edgecolor":"black","linewidth":0.10,"missing_kwds":{"color":"#eeeeee","label":"0 records"}}
    if log:
        vmax2=float(plot[field].max()) if plot[field].notna().any() else 2
        kwargs["norm"]=LogNorm(vmin=1,vmax=max(2,vmax2))
        kwargs["legend_kwds"]={"label":title+" (log scale)","shrink":0.68}
    else:
        kwargs["norm"]=Normalize(vmin=vmin if vmin is not None else 0,vmax=vmax if vmax is not None else 100)
        kwargs["legend_kwds"]={"label":title,"shrink":0.68}
    plot.plot(**kwargs)
    syria.boundary.plot(ax=ax,color="black",linewidth=0.8)
    ax.set_title("Syria — "+title+"\n10 km across-flats hexagons | GBIF in-country records")
    ax.set_axis_off()
    fig.text(0.02,0.02,"Source-stratified observation coverage only; not biodiversity abundance or richness. Grey cells have no records.",fontsize=8)
    plt.tight_layout()
    path=MAP/filename
    fig.savefig(path,dpi=300,bbox_inches="tight")
    plt.close(fig)
    return path
maps=[]
maps.append(draw("observation_records","Human and machine observation records","SYRIA_GBIF_10KM_HEX_OBSERVATION_COVERAGE.png",True))
maps.append(draw("specimen_material_records","Specimen and material records","SYRIA_GBIF_10KM_HEX_SPECIMEN_COVERAGE.png",True))
maps.append(draw("dominant_dataset_share_pct","Dominant dataset share (%)","SYRIA_GBIF_10KM_HEX_SOURCE_DOMINANCE.png",False,0,100))
summary={
 "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "input_records":len(df),
 "basisOfRecord_counts":{str(k):int(v) for k,v in basis.items()},
 "observation_records":obs,
 "observation_share_pct":round(100*obs/len(df),3),
 "specimen_material_records":spec,
 "specimen_material_share_pct":round(100*spec/len(df),3),
 "generic_occurrence_records":generic,
 "generic_occurrence_share_pct":round(100*generic/len(df),3),
 "other_basis_records":other,
 "hex_cells":len(g),
 "cells_with_records":int((g.record_count>0).sum()),
 "cells_without_records":int((g.record_count==0).sum()),
 "median_dominant_dataset_share_nonempty_pct":float(g.loc[g.record_count>0,"dominant_dataset_share_pct"].median()),
 "cells_dominant_source_share_ge80":int(((g.record_count>0)&(g.dominant_dataset_share_pct>=80)).sum()),
 "cells_dominant_source_share_ge95":int(((g.record_count>0)&(g.dominant_dataset_share_pct>=95)).sum()),
 "maps":[str(x.relative_to(ROOT)) for x in maps],
 "caveat":"Dataset concentration and record type are sampling-process descriptors. They do not measure species abundance or richness. 'OCCURRENCE' and other basis values are kept separate rather than assumed to be direct observations."
}
(OUT/"SOURCE_BIAS_STRATIFICATION_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
md=["# Syria GBIF source-bias stratification","",f"- Total in-country records: {len(df):,}",f"- Human/machine/other observation classes: {obs:,} ({summary['observation_share_pct']}%)",f"- Specimen/material classes: {spec:,} ({summary['specimen_material_share_pct']}%)",f"- Generic OCCURRENCE class: {generic:,} ({summary['generic_occurrence_share_pct']}%)",f"- Cells with records: {summary['cells_with_records']:,}",f"- Cells with zero records: {summary['cells_without_records']:,}",f"- Median dominant-source share in non-empty cells: {summary['median_dominant_dataset_share_nonempty_pct']:.1f}%",f"- Cells where one dataset contributes at least 80%: {summary['cells_dominant_source_share_ge80']:,}",f"- Cells where one dataset contributes at least 95%: {summary['cells_dominant_source_share_ge95']:,}","","## Interpretation",summary["caveat"],"","## Outputs","- HEX_SOURCE_BIAS_PROFILE.csv","- SOURCE_BIAS_STRATIFICATION_SUMMARY.json","- Three source-stratified coverage maps in 04_MAPS."]
(OUT/"SOURCE_BIAS_STRATIFICATION_REPORT.md").write_text("\n".join(md),encoding="utf-8")
print(json.dumps(summary,indent=2,ensure_ascii=False))
