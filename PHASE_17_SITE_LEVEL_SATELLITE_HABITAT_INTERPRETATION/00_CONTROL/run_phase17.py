from pathlib import Path
import json, hashlib, math
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
from rasterio.vrt import WarpedVRT
from rasterio.warp import transform as crs_transform
from pystac_client import Client
import planetary_computer as pc
from PIL import Image, ImageDraw
from shapely.geometry import shape

ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P15=ROOT/"PHASE_15_FIELD_SITE_VALIDATION_RECONNAISSANCE"
P16=ROOT/"PHASE_16_RECENT_IMAGERY_PROTECTED_AREA_REVIEW"
OUT=ROOT/"PHASE_17_SITE_LEVEL_SATELLITE_HABITAT_INTERPRETATION"
DATE_START="2025-11-26T00:00:00Z"; DATE_END="2026-11-26T23:59:59Z"
HALF_SIZE_M=2000; MAX_ITEMS_PER_SITE=12
CLEAR_CLASSES={4,5,6}

def sha(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()

def verify_manifest(mp):
    m=json.loads(mp.read_text(encoding="utf-8")); bad=[]
    for x in m["files"]:
        f=ROOT/x["path"]
        if not f.exists() or f.stat().st_size!=x["bytes"] or sha(f)!=x["sha256"]: bad.append(x["path"])
    return {"files":len(m["files"]),"failures":bad,"all_pass":not bad}

def stretch(a,mask):
    vals=a[mask & np.isfinite(a)]
    if vals.size<20: return np.zeros(a.shape,dtype=np.uint8)
    lo,hi=np.nanpercentile(vals,[2,98])
    if not np.isfinite(lo+hi) or hi<=lo: return np.zeros(a.shape,dtype=np.uint8)
    return np.clip((a-lo)/(hi-lo)*255,0,255).astype(np.uint8)

def extract(item, sitegeom):
    item=pc.sign(item)
    req=["B02","B03","B04","B08","SCL"]
    if any(k not in item.assets for k in req): raise RuntimeError("Missing required Sentinel-2 assets")
    with rasterio.open(item.assets["SCL"].href) as sd:
        pt=sitegeom.representative_point()
        xx,yy=crs_transform("EPSG:4326",sd.crs,[pt.x],[pt.y]); x,y=xx[0],yy[0]
        win=from_bounds(x-HALF_SIZE_M,y-HALF_SIZE_M,x+HALF_SIZE_M,y+HALF_SIZE_M,sd.transform)
        win=win.round_offsets().round_lengths().intersection(rasterio.windows.Window(0,0,sd.width,sd.height))
        win=win.round_offsets().round_lengths()
        if win.width<10 or win.height<10: raise RuntimeError("Insufficient SCL window coverage")
        scl=sd.read(1,window=win); tr=sd.window_transform(win)
        prof={"driver":"GTiff","height":int(win.height),"width":int(win.width),"count":7,
              "dtype":"float32","crs":sd.crs,"transform":tr,"nodata":-9999.0,
              "compress":"deflate","predictor":3}
        bands={}
        for k in ["B02","B03","B04","B08"]:
            with rasterio.open(item.assets[k].href) as src:
                with WarpedVRT(src,crs=sd.crs,transform=tr,width=int(win.width),height=int(win.height),
                               resampling=Resampling.average,nodata=0) as vrt:
                    a=vrt.read(1).astype("float32")
                    bands[k]=np.where(a>0,a/10000.0,np.nan)
    clear=np.isin(scl,list(CLEAR_CLASSES)); valid=clear.copy()
    for a in bands.values(): valid &= np.isfinite(a) & (a>0)
    b02,b03,b04,b08=(bands[k] for k in ["B02","B03","B04","B08"])
    ndvi=np.divide(b08-b04,b08+b04,out=np.full_like(b08,np.nan),where=((b08+b04)>0)&valid)
    ndwi=np.divide(b03-b08,b03+b08,out=np.full_like(b08,np.nan),where=((b03+b08)>0)&valid)
    arrays={"B02":b02,"B03":b03,"B04":b04,"B08":b08,"NDVI":ndvi,"NDWI":ndwi,"SCL":scl.astype("float32")}
    for k in ["B02","B03","B04","B08","NDVI","NDWI"]: arrays[k]=np.where(valid,arrays[k],-9999).astype("float32")
    st={"local_clear_class_fraction_pct":round(float(clear.mean())*100,3),
        "valid_spectral_pixel_fraction_pct":round(float(valid.mean())*100,3),
        "nonclear_or_shadow_class_fraction_pct":round(float((~clear).mean())*100,3),
        "pixel_count":int(scl.size),"valid_pixel_count":int(valid.sum()),
        "valid_ndvi_median":float(np.nanmedian(ndvi)) if np.isfinite(ndvi).any() else None,
        "valid_ndwi_median":float(np.nanmedian(ndwi)) if np.isfinite(ndwi).any() else None}
    return arrays,prof,st

def main():
    for d in ["01_SCENE_SEARCH","02_SITE_CHIPS","03_SPECTRAL_INDICES","04_SITE_METRICS","05_MAPS","06_REPORTS"]:
        (OUT/d).mkdir(parents=True,exist_ok=True)
    m15=verify_manifest(P15/"00_CONTROL/PHASE_15_SHA256_MANIFEST.json")
    m16=verify_manifest(P16/"00_CONTROL/PHASE_16_SHA256_MANIFEST.json")
    if not m15["all_pass"] or not m16["all_pass"]: raise RuntimeError(f"Upstream manifest failed P15={m15} P16={m16}")
    cand=gpd.read_file(P15/"01_GEOMETRY_AUDIT/PHASE15_CANDIDATE_GEOMETRY_AUDIT.gpkg").to_crs(4326)
    if len(cand)!=57 or cand.candidate_id.nunique()!=57: raise RuntimeError("Expected 57 unique candidate sites")
    cat=Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
    search_rows=[]; metric_rows=[]; chip_rows=[]; failures=[]; scene_ids=set()
    for n,(_,r) in enumerate(cand.iterrows(),1):
        cid=r.candidate_id; pt=r.geometry.representative_point()
        dlat=HALF_SIZE_M/111320.0; dlon=HALF_SIZE_M/(111320.0*max(.2,math.cos(math.radians(pt.y))))
        try:
            sr=cat.search(collections=["sentinel-2-l2a"],bbox=[pt.x-dlon,pt.y-dlat,pt.x+dlon,pt.y+dlat],
                datetime=f"{DATE_START}/{DATE_END}",query={"eo:cloud_cover":{"lt":80}},max_items=MAX_ITEMS_PER_SITE)
            items=[it for it in sr.items() if it.geometry and shape(it.geometry).covers(pt)]
            items.sort(key=lambda it:((it.properties.get("eo:cloud_cover") or 100),
                                      -(it.datetime.timestamp() if it.datetime else 0)))
            for it in items:
                scene_ids.add(it.id)
                search_rows.append({"candidate_id":cid,"scene_id":it.id,
                    "datetime":it.datetime.isoformat() if it.datetime else None,
                    "scene_cloud_cover_pct":it.properties.get("eo:cloud_cover"),
                    "platform":it.properties.get("platform"),"mgrs_tile":it.properties.get("s2:mgrs_tile"),
                    "footprint_covers_reference":True})
            tested=[]
            for it in items[:8]:
                try:
                    ar,pr,st=extract(it,r.geometry)
                    tested.append((st["valid_spectral_pixel_fraction_pct"],it.datetime.timestamp() if it.datetime else 0,it,ar,pr,st))
                except Exception as e: failures.append({"candidate_id":cid,"scene_id":it.id,"stage":"extract","error":str(e)[:300]})
            if tested:
                tested.sort(key=lambda z:(z[0],z[1]),reverse=True)
                score,_,best,arrays,profile,stats=tested[0]
                sid=best.id.replace("/","_")
                tif=OUT/"02_SITE_CHIPS"/f"{cid}_{sid}_20m.tif"
                with rasterio.open(tif,"w",**profile) as dst:
                    for bi,k in enumerate(["B02","B03","B04","B08","NDVI","NDWI","SCL"],1):
                        dst.write(arrays[k],bi); dst.set_band_description(bi,k)
                for key in ["NDVI","NDWI"]:
                    ip=OUT/"03_SPECTRAL_INDICES"/f"{cid}_{key}_20m.tif"
                    with rasterio.open(ip,"w",driver="GTiff",height=profile["height"],width=profile["width"],
                        count=1,dtype="float32",crs=profile["crs"],transform=profile["transform"],
                        nodata=-9999,compress="deflate") as dst:
                        dst.write(arrays[key],1); dst.set_band_description(1,key)
                valid=arrays["NDVI"]!=-9999
                rgb=np.dstack([stretch(arrays["B04"],valid),stretch(arrays["B03"],valid),stretch(arrays["B02"],valid)])
                rgb[~valid]=0
                rgbpath=OUT/"02_SITE_CHIPS"/f"{cid}_TRUE_COLOUR.jpg"
                Image.fromarray(rgb).save(rgbpath,quality=92)
                nd=arrays["NDVI"].copy(); ok=nd!=-9999
                z=np.clip((np.where(ok,nd,0.0)+0.2)/1.0,0,1)
                # Simple red-yellow-green screening ramp, rendered without a GUI backend.
                red=np.clip(255*(1-z),0,255).astype("uint8")
                green=np.clip(255*z,0,255).astype("uint8")
                blue=np.full(nd.shape,35,dtype="uint8")
                nd_rgb=np.dstack([red,green,blue]); nd_rgb[~ok]=0
                ndpng=OUT/"03_SPECTRAL_INDICES"/f"{cid}_NDVI.png"
                Image.fromarray(nd_rgb).save(ndpng)
                metric_rows.append({"candidate_id":cid,"candidate_role":r.candidate_role,"status":"EXTRACTED",
                    "selected_scene_id":best.id,"acquisition_datetime":best.datetime.isoformat() if best.datetime else None,
                    "scene_cloud_cover_pct":best.properties.get("eo:cloud_cover"),"mgrs_tile":best.properties.get("s2:mgrs_tile"),
                    "chip_extent":"up to 4 km x 4 km around representative point","analysis_grid_m":20,**stats,
                    "median_ndvi_interpretation":"surface greenness screening only",
                    "median_ndwi_interpretation":"water/moisture screening only","field_status":"NOT_APPROVED",
                    "permission_status":"UNKNOWN","safety_status":"UNKNOWN"})
                chip_rows.append((cid,rgbpath)); print(f"[{n}/57] {cid}: extracted; local valid {score:.1f}%",flush=True)
            else:
                metric_rows.append({"candidate_id":cid,"candidate_role":r.candidate_role,"status":"NO_USABLE_SCENE",
                    "scenes_found":len(items),"field_status":"NOT_APPROVED","permission_status":"UNKNOWN","safety_status":"UNKNOWN"})
                print(f"[{n}/57] {cid}: no usable scene; matches={len(items)}",flush=True)
        except Exception as e:
            failures.append({"candidate_id":cid,"stage":"search","error":str(e)[:500]})
            metric_rows.append({"candidate_id":cid,"candidate_role":r.candidate_role,"status":"SEARCH_FAILED",
                "field_status":"NOT_APPROVED","permission_status":"UNKNOWN","safety_status":"UNKNOWN"})
            print(f"[{n}/57] {cid}: search failed {str(e)[:180]}",flush=True)
    pd.DataFrame(search_rows).to_csv(OUT/"01_SCENE_SEARCH/SITE_SCENE_SEARCH_RESULTS.csv",index=False)
    pd.DataFrame(metric_rows).to_csv(OUT/"04_SITE_METRICS/SITE_LEVEL_SPECTRAL_SCREENING_METRICS.csv",index=False)
    pd.DataFrame(failures).to_csv(OUT/"04_SITE_METRICS/EXTRACTION_FAILURE_LOG.csv",index=False)
    tiles=[]
    for cid,path in chip_rows:
        im=Image.open(path).convert("RGB"); im.thumbnail((260,210))
        tile=Image.new("RGB",(280,250),"white"); tile.paste(im,((280-im.width)//2,8))
        ImageDraw.Draw(tile).text((8,222),cid,fill="black"); tiles.append(tile)
    if tiles:
        cols=5; rows=math.ceil(len(tiles)/cols); sheet=Image.new("RGB",(cols*280,rows*250),(235,235,235))
        for i,t in enumerate(tiles): sheet.paste(t,((i%cols)*280,(i//cols)*250))
        sheet.save(OUT/"05_MAPS/PHASE17_SITE_RGB_CONTACT_SHEET.jpg",quality=90)
    mdf=pd.DataFrame(metric_rows); mdf["extract_ok"]=mdf.status.eq("EXTRACTED")
    gdf=cand.merge(mdf[["candidate_id","status","extract_ok"]],on="candidate_id",how="left")
    # Lightweight locator map from candidate point coordinates; no GUI plotting backend required.
    canvas=Image.new("RGB",(1200,1050),(248,248,245)); draw=ImageDraw.Draw(canvas)
    minx,miny,maxx,maxy=gdf.total_bounds
    pad=.04*(maxx-minx); minx-=pad; maxx+=pad; miny-=pad; maxy+=pad
    def xy(pt):
        return (int(70+(pt.x-minx)/(maxx-minx)*1060),int(970-(pt.y-miny)/(maxy-miny)*890))
    draw.rectangle((65,65,1135,975),outline=(80,80,80),width=2)
    draw.text((75,25),"Syria pilot candidates | Sentinel-2 site extraction status",fill=(20,20,20))
    for _,rr in gdf.iterrows():
        q=rr.geometry.representative_point(); px,py=xy(q)
        colour=(25,135,65) if bool(rr.extract_ok) else (190,70,45)
        draw.ellipse((px-7,py-7,px+7,py+7),fill=colour,outline=(20,20,20),width=1)
        draw.text((px+8,py-8),str(rr.candidate_id).replace("SY-P13-",""),fill=(35,35,35))
    draw.text((80,990),"Green = chip extracted | Red = no usable extraction / search issue",fill=(30,30,30))
    canvas.save(OUT/"05_MAPS/PHASE17_EXTRACTION_COVERAGE.png")
    gdf.to_file(OUT/"04_SITE_METRICS/PHASE17_SITE_SCREENING.gpkg",layer="site_screening",driver="GPKG")
    m15a=verify_manifest(P15/"00_CONTROL/PHASE_15_SHA256_MANIFEST.json")
    m16a=verify_manifest(P16/"00_CONTROL/PHASE_16_SHA256_MANIFEST.json")
    qa={"phase":17,"candidate_count":len(cand),"unique_candidate_ids":int(cand.candidate_id.nunique()),
        "site_scene_matches":len(search_rows),"unique_scenes":len(scene_ids),
        "extracted_sites":int(mdf.status.eq("EXTRACTED").sum()),
        "no_usable_scene_sites":int(mdf.status.eq("NO_USABLE_SCENE").sum()),
        "search_failed_sites":int(mdf.status.eq("SEARCH_FAILED").sum()),"failure_log_rows":len(failures),
        "analysis_resolution_m":20,"chip_half_extent_m":HALF_SIZE_M,
        "stac_date_window_utc":[DATE_START,DATE_END],"max_items_per_site":MAX_ITEMS_PER_SITE,
        "scl_clear_classes":[4,5,6],"ndvi_formula":"(B08-B04)/(B08+B04)","ndwi_formula":"(B03-B08)/(B03+B08)",
        "interpretation_limit":"Spectral indices are surface screening indicators only; not species presence, richness, abundance, habitat suitability, or ecological priority.",
        "permissions":"UNKNOWN","safety":"UNKNOWN","field_status":"NOT_APPROVED",
        "phase15_manifest_before":m15,"phase15_manifest_after":m15a,
        "phase16_manifest_before":m16,"phase16_manifest_after":m16a,
        "upstream_integrity_pass":m15a["all_pass"] and m16a["all_pass"]}
    (OUT/"00_CONTROL/PHASE17_QA_VERIFICATION.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
    report=f"""# Phase 17 — Site-level Sentinel-2 spectral screening

## Scope
Independent site-level STAC searches for all 57 Phase 13 pilot candidates, using Sentinel-2 L2A scenes from {DATE_START} to {DATE_END}. Each extracted chip covers up to 4 km × 4 km around the geometry representative point and is analysed on a 20 m grid aligned to the Scene Classification Layer (SCL).

## Results
- Candidate sites: {len(cand)}
- Extracted usable site chips: {qa['extracted_sites']}
- Sites with no usable scene: {qa['no_usable_scene_sites']}
- Search-failed sites: {qa['search_failed_sites']}
- Scene/site search matches recorded: {len(search_rows)}
- Unique scenes encountered: {len(scene_ids)}
- Extraction failures logged: {len(failures)}

## Processing
- Bands: B02, B03, B04, B08, SCL.
- SCL clear classes retained: 4 (vegetation), 5 (not-vegetated), 6 (water); other classes excluded from spectral statistics.
- Reflectance bands resampled to the 20 m SCL grid using average resampling.
- NDVI = (B08 − B04) / (B08 + B04).
- NDWI = (B03 − B08) / (B03 + B08), a water/moisture screening index.
- Scene choice prioritises greatest local valid spectral pixel fraction, then acquisition recency among tested scenes.
- Scene-wide cloud percentage is reported separately and is not treated as local cloud fraction.

## Interpretation and limitations
1. NDVI indicates spectral surface greenness, not habitat quality, species presence, richness, abundance, or biodiversity.
2. NDWI is a screening indicator; arid soils, sparse vegetation, shadows, and mixed pixels can affect interpretation.
3. Chips are centred on geometry representative points, not surveyed field plots or confirmed access points.
4. 20 m analysis is constrained by SCL resolution; visible bands were averaged to this grid.
5. SCL classes 4/5/6 are the valid surface classes. Their fraction is not a complete atmospheric quality assessment; residual haze and sub-pixel cloud may remain.
6. No scene match or failed extraction does not imply absence of satellite observations or habitat.
7. No site is field-approved. Permissions and safety remain UNKNOWN; all sites remain NOT_APPROVED.
8. This phase does not generate a final habitat suitability or biodiversity-priority ranking.

## Integrity
Phase 15 and Phase 16 SHA-256 manifests were checked before and after processing. See 00_CONTROL/PHASE17_QA_VERIFICATION.json.
"""
    (OUT/"06_REPORTS/PHASE_17_REPORT.md").write_text(report,encoding="utf-8")
    if not qa["upstream_integrity_pass"]: raise RuntimeError("Upstream integrity changed during Phase17")
    print("PHASE17_PROCESSING_COMPLETE",json.dumps(qa),flush=True)

if __name__=="__main__": main()
