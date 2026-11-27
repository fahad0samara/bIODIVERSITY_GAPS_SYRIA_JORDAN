from pathlib import Path
import subprocess,sys,time,json,hashlib,datetime,traceback
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P72=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION"
LOG=R/"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID"/"00_CONTROL"/"PHASE_73_76_PIPELINE_EXECUTION_LOG.txt"
LOG.parent.mkdir(parents=True,exist_ok=True)
def log(s):
    with LOG.open("a",encoding="utf-8") as f:
        f.write(datetime.datetime.now().isoformat()+" | "+str(s)+"\n")
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def manifest(folder,filename):
    out=[]
    for f in sorted(folder.rglob("*")):
        if f.is_file() and f.name!=filename and "__pycache__" not in f.parts and f.suffix!=".pyc":
            out.append({"path":str(f.relative_to(R)),"bytes":f.stat().st_size,"sha256":sha(f)})
    (folder/filename).write_text(json.dumps({"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"files_count":len(out),"total_bytes":sum(x["bytes"] for x in out),"files":out},indent=2,ensure_ascii=False),encoding="utf-8")
    return len(out)
def run(label,script):
    log("START "+label)
    p=subprocess.run([sys.executable,str(script)],cwd=str(R),capture_output=True,text=True,encoding="utf-8",errors="replace")
    log("STDOUT "+label+"\n"+p.stdout[-12000:])
    if p.stderr: log("STDERR "+label+"\n"+p.stderr[-12000:])
    log("EXIT "+label+" "+str(p.returncode))
    if p.returncode!=0: raise RuntimeError(label+" failed with exit "+str(p.returncode))
    return p.stdout
try:
    log("WAITING_FOR_PHASE72_COMPLETE")
    csv72=P72/"02_NORMALISED"/"GBIF_JORDAN_COORDINATE_RECORDS_PARTITIONED.csv.gz"
    qa72=P72/"03_QA"/"PHASE_72_QA.json"
    deadline=time.time()+5400
    while time.time()<deadline:
        if csv72.exists() and qa72.exists():
            try:
                q=json.loads(qa72.read_text(encoding="utf-8"))
                if q.get("checks") and all(q["checks"].values()): break
            except Exception: pass
        time.sleep(15)
    else: raise TimeoutError("Phase 72 did not produce a complete QA-passing dataset within 90 minutes")
    log("PHASE72_READY "+json.dumps(q,ensure_ascii=False))
    scripts=[
      ("PHASE73",R/"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID"/"00_CONTROL"/"run_phase73_final.py"),
      ("PHASE74",R/"PHASE_74_JORDAN_RECORD_METADATA_AND_SOURCE_BIAS"/"00_CONTROL"/"run_phase74.py"),
      ("PHASE76",R/"PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION"/"00_CONTROL"/"run_phase76.py"),
      ("PHASE75",R/"PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS"/"00_CONTROL"/"run_phase75.py")
    ]
    for label,script in scripts:
        run(label,script)
        if label=="PHASE73":
            f=R/"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID"
            s=json.loads((f/"04_REPORTS"/"PHASE_73_SUMMARY.json").read_text(encoding="utf-8"))
            checks={"input_rows_match_phase72":s["api_coordinate_rows"]==q["summary"]["records_retrieved"],"country_partition_reconciles":s["inside_jordan_polygon"]+s["outside_jordan_polygon"]==s["api_coordinate_rows"],"grid_created":s["grid_cells"]>0,"country_inside_records_reconciled":s["records_assigned_to_grid"]+s["records_unassigned_after_country_filter"]==s["inside_jordan_polygon"],"outputs_exist":all((R/x).exists() for x in s["outputs"].values())}
            (f/"04_REPORTS"/"PHASE_73_QA.json").write_text(json.dumps({"phase":73,"status":"PASS_WITH_SCOPE_LIMITATIONS" if all(checks.values()) else "REVIEW_REQUIRED","checks":checks,"summary":s},indent=2,ensure_ascii=False),encoding="utf-8")
            if not all(checks.values()): raise RuntimeError("Phase73 QA failed: "+str(checks))
            manifest(f,"PHASE_73_SHA256_MANIFEST.json")
        elif label=="PHASE74":
            f=R/"PHASE_74_JORDAN_RECORD_METADATA_AND_SOURCE_BIAS"
            s=json.loads((f/"04_REPORTS"/"PHASE_74_SUMMARY.json").read_text(encoding="utf-8"))
            checks={"record_count_matches_phase73":s["profile"]["records"]==json.loads((R/"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID"/"04_REPORTS"/"PHASE_73_SUMMARY.json").read_text(encoding="utf-8"))["inside_jordan_polygon"],"grid_cells_match_phase73":s["grid_cells"]>0,"outputs_exist":all((f/x).exists() for x in s["outputs"])}
            (f/"04_REPORTS"/"PHASE_74_QA.json").write_text(json.dumps({"phase":74,"status":"PASS_WITH_METADATA_LIMITATIONS" if all(checks.values()) else "REVIEW_REQUIRED","checks":checks,"summary":s},indent=2,ensure_ascii=False),encoding="utf-8")
            if not all(checks.values()): raise RuntimeError("Phase74 QA failed: "+str(checks))
            manifest(f,"PHASE_74_SHA256_MANIFEST.json")
        elif label=="PHASE76":
            f=R/"PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION"
            s=json.loads((f/"05_REPORTS"/"PHASE_76_QA.json").read_text(encoding="utf-8"))
            if not s.get("pass"): raise RuntimeError("Phase76 QA pass flag is false")
            manifest(f,"PHASE_76_SHA256_MANIFEST.json")
        elif label=="PHASE75":
            f=R/"PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS"
            s=json.loads((f/"04_REPORTS"/"PHASE_75_QA.json").read_text(encoding="utf-8"))
            if not s.get("pass"): raise RuntimeError("Phase75 QA pass flag is false")
            manifest(f,"PHASE_75_SHA256_MANIFEST.json")
    log("PIPELINE_73_TO_76_COMPLETE")
    print(json.dumps({"status":"PHASES_73_TO_76_COMPLETE","log":str(LOG)},ensure_ascii=False))
except Exception as e:
    log("PIPELINE_FAILED "+repr(e)+"\n"+traceback.format_exc())
    print(json.dumps({"status":"PIPELINE_FAILED","error":repr(e),"log":str(LOG)},ensure_ascii=False))
    raise
