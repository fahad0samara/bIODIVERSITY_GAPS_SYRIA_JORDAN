import pandas as pd,json
from pathlib import Path
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
A=R/"PHASE_34_GBIF_RECORD_LEVEL_SPATIAL_REVALIDATION"
df=pd.read_csv(A/"02_RECORD_LEVEL_REVALIDATION/PHASE34_GBIF_LIVE_OCCURRENCE_RECORDS.csv",low_memory=False)
sp=pd.read_csv(R/"PHASE_35_SPATIAL_UNCERTAINTY_AND_RECORD_RELIABILITY_REVIEW/03_SPATIAL_UNCERTAINTY/PHASE35_SPATIAL_REVIEW_RECORDS.csv",low_memory=False)
print(json.dumps({"columns":list(df.columns),"special_records":len(sp),"special_datasets":sp.datasetKey.value_counts(dropna=False).head(30).to_dict(),"dataset_keys_unique":int(sp.datasetKey.nunique(dropna=True))},indent=2,default=str))
