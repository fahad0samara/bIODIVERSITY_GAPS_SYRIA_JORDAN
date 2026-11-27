from pathlib import Path
import subprocess,sys,json,hashlib,datetime,traceback
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P76=R/"PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION"
P75=R/"PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS"
LOG=P76/"05_REPORTS"/"PHASE_76_75_FINALIZATION_LOG.txt"
LOG.parent.mkdir(parents=True,exist_ok=True)
def log(s):
 with LOG.open("a",encoding="utf-8") as f:f.write(datetime.datetime.now().isoformat()+" | "+str(s)+"\n")
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def manifest(folder,name):
 files=[]
 for f in sorted(folder.rglob("*")):
  if f.is_file() and f.name!=name and "__pycache__" not in f.parts and f.suffix!=".pyc":
   files.append({"path":str(f.relative_to(R)),"bytes":f.stat().st_size,"sha256":sha(f)})
 (folder/name).write_text(json.dumps({"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"files_count":len(files),"total_bytes":sum(x["bytes"] for x in files),"files":files},indent=2,ensure_ascii=False),encoding="utf-8")
 return len(files)
def run(label,script):
 log("START "+label)
 p=subprocess.run([sys.executable,str(script)],cwd=str(R),capture_output=True,text=True,encoding="utf-8",errors="replace")
 log("STDOUT "+label+"\n"+p.stdout[-16000:])
 if p.stderr:log("STDERR "+label+"\n"+p.stderr[-16000:])
 log("EXIT "+label+" "+str(p.returncode))
 if p.returncode!=0:raise RuntimeError(label+" failed with exit "+str(p.returncode))
try:
 run("PHASE76_FINALIZE_FROM_LOCAL_RASTERS",P76/"00_CONTROL"/"run_phase76_finalize.py")
 q76=json.loads((P76/"05_REPORTS"/"PHASE_76_QA.json").read_text(encoding="utf-8"))
 if not q76.get("pass"):raise RuntimeError("Phase76 QA failed: "+str(q76))
 n76=manifest(P76,"PHASE_76_SHA256_MANIFEST.json")
 log("PHASE76_QA_PASS manifest_files="+str(n76))
 run("PHASE75_COMPARATIVE_SYNTHESIS",P75/"00_CONTROL"/"run_phase75.py")
 q75=json.loads((P75/"04_REPORTS"/"PHASE_75_QA.json").read_text(encoding="utf-8"))
 if not q75.get("pass"):raise RuntimeError("Phase75 QA failed: "+str(q75))
 n75=manifest(P75,"PHASE_75_SHA256_MANIFEST.json")
 log("PHASE75_QA_PASS manifest_files="+str(n75))
 log("PHASE76_AND_75_COMPLETE")
 print(json.dumps({"status":"PHASE76_AND_75_COMPLETE","phase76_qa":q76,"phase75_qa":q75},ensure_ascii=False))
except Exception as e:
 log("PIPELINE_FAILED "+repr(e)+"\n"+traceback.format_exc())
 print(json.dumps({"status":"PIPELINE_FAILED","error":repr(e),"log":str(LOG)},ensure_ascii=False))
 raise
