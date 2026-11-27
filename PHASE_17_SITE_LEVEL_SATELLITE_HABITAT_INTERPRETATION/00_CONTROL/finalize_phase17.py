from pathlib import Path
import hashlib, json, csv, sys
root=Path(__file__).resolve().parents[1]
manifest=root/'PHASE_17_SHA256_MANIFEST.json'
final_check=root/'00_CONTROL'/'PHASE17_FINAL_INTEGRITY_CHECK.json'
files=[]
for p in sorted(root.rglob('*')):
    if not p.is_file() or p in (manifest,final_check) or '__pycache__' in p.parts:
        continue
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    files.append({'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
payload={'phase':17,'algorithm':'SHA-256','manifest_self_excluded':True,'final_integrity_summary_excluded_to_avoid_circular_hash':True,'file_count':len(files),'files':files}
manifest.write_text(json.dumps(payload,indent=2),encoding='utf-8')
bad=[]
for x in files:
    p=root/x['path']
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    if not p.exists() or p.stat().st_size!=x['bytes'] or h.hexdigest()!=x['sha256']: bad.append(x['path'])
with open(root/'04_SITE_METRICS'/'SITE_LEVEL_SPECTRAL_SCREENING_METRICS.csv',newline='',encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
ids=[r['candidate_id'] for r in rows]
summary={'phase':17,'manifest_file_count':len(files),'manifest_verification_failures':bad,'metrics_rows':len(rows),'unique_candidate_ids':len(set(ids)),'all_extracted':all(r['status']=='EXTRACTED' for r in rows),'failure_log_bytes':(root/'04_SITE_METRICS'/'EXTRACTION_FAILURE_LOG.csv').stat().st_size,'ndvi_png_count':len(list((root/'03_SPECTRAL_INDICES').glob('*_NDVI.png'))),'ndvi_tif_count':len(list((root/'03_SPECTRAL_INDICES').glob('*_NDVI_20m.tif'))),'ndwi_tif_count':len(list((root/'03_SPECTRAL_INDICES').glob('*_NDWI_20m.tif'))),'rgb_jpg_count':len(list((root/'02_SITE_CHIPS').glob('*_TRUE_COLOUR.jpg'))),'chip_tif_count':len(list((root/'02_SITE_CHIPS').glob('*_20m.tif'))),'pass':not bad and len(rows)==57 and len(set(ids))==57 and all(r['status']=='EXTRACTED' for r in rows)}
final_check.write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
if not summary['pass']: sys.exit(2)
