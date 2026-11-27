from pathlib import Path
import hashlib,json,sys,pandas as pd,geopandas as gpd
root=Path(__file__).resolve().parents[1]
manifest=root/'PHASE_18_SHA256_MANIFEST.json'; qa=root/'00_CONTROL'/'PHASE18_FINAL_QA.json'
items=[]
for p in sorted(root.rglob('*')):
 if not p.is_file() or p in (manifest,qa) or '__pycache__' in p.parts: continue
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 items.append({'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
manifest.write_text(json.dumps({'phase':18,'algorithm':'SHA-256','manifest_self_excluded':True,'final_qa_excluded_to_avoid_circular_hash':True,'file_count':len(items),'files':items},indent=2),encoding='utf-8')
bad=[]
for x in items:
 p=root/x['path'];h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 if p.stat().st_size!=x['bytes'] or h.hexdigest()!=x['sha256']: bad.append(x['path'])
df=pd.read_csv(root/'01_INTEGRATED_TABLES'/'SYRIA_57_CANDIDATE_INTEGRATED_SCREENING.csv')
gdf=gpd.read_file(root/'02_SPATIAL_OUTPUTS'/'SYRIA_INTEGRATED_CANDIDATE_SCREENING.gpkg')
qa_data={'phase':18,'manifest_entries':len(items),'manifest_hash_failures':bad,'integrated_csv_rows':len(df),'unique_candidates':int(df.candidate_id.nunique()),'spatial_features':len(gdf),'spatial_unique_candidates':int(gdf.candidate_id.nunique()),'all_satellite_matched':bool(df.selected_scene_id.notna().all()),'all_field_not_approved':bool(df.field_authorisation.eq('NOT_APPROVED').all()),'maps':{p.name:p.stat().st_size for p in (root/'03_DIAGNOSTIC_MAPS').glob('*.png')},'upstream_integrity_recorded':(root/'00_CONTROL'/'PHASE18_INPUT_INTEGRITY.json').exists(),'pass':bool(not bad and len(df)==57 and df.candidate_id.nunique()==57 and len(gdf)==57 and gdf.candidate_id.nunique()==57 and df.selected_scene_id.notna().all())}
qa.write_text(json.dumps(qa_data,indent=2,default=lambda o:o.item() if hasattr(o,'item') else str(o)),encoding='utf-8')
print(json.dumps(qa_data,indent=2,default=lambda o:o.item() if hasattr(o,'item') else str(o)))
if not qa_data['pass']: sys.exit(2)
