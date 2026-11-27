from pathlib import Path
import subprocess,sys,time,json,datetime,traceback
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P75=R/"PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS"
P76=R/"PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION"
LOG=R/"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE"/"04_QA"/"PHASE_77_78_EXECUTION_LOG.txt"
LOG.parent.mkdir(parents=True,exist_ok=True)
def log(s):
 with LOG.open("a",encoding="utf-8") as f:f.write(datetime.datetime.now().isoformat()+" | "+str(s)+"\n")
def run(label,script):
 log("START "+label)
 p=subprocess.run([sys.executable,str(script)],cwd=str(R),capture_output=True,text=True,encoding="utf-8",errors="replace")
 log("STDOUT "+label+"\n"+p.stdout[-16000:])
 if p.stderr:log("STDERR "+label+"\n"+p.stderr[-16000:])
 log("EXIT "+label+" "+str(p.returncode))
 if p.returncode!=0:raise RuntimeError(label+" failed with exit "+str(p.returncode))
 return p.stdout
try:
 log("WAITING_FOR_PHASE75_AND_76")
 deadline=time.time()+5400
 while time.time()<deadline:
  ready=(P75/"PHASE_75_SHA256_MANIFEST.json").exists() and (P76/"PHASE_76_SHA256_MANIFEST.json").exists()
  if ready:break
  time.sleep(15)
 else:raise TimeoutError("Phases 75 and 76 did not finish within 90 minutes")
 q75=json.loads((P75/"04_REPORTS"/"PHASE_75_QA.json").read_text(encoding="utf-8"))
 q76=json.loads((P76/"05_REPORTS"/"PHASE_76_QA.json").read_text(encoding="utf-8"))
 if not q75.get("pass") or not q76.get("pass"):raise RuntimeError("Phase75 or Phase76 QA failed")
 run("PHASE77",R/"PHASE_77_JORDAN_DESKTOP_MONITORING_CANDIDATE_DESIGN"/"00_CONTROL"/"run_phase77.py")
 q77=json.loads((R/"PHASE_77_JORDAN_DESKTOP_MONITORING_CANDIDATE_DESIGN"/"04_REPORTS"/"PHASE_77_QA.json").read_text(encoding="utf-8"))
 if not q77.get("pass"):raise RuntimeError("Phase77 QA failed")
 run("PHASE78",R/"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE"/"00_CONTROL"/"run_phase78_final_package.py")
 q78=json.loads((R/"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE"/"04_QA"/"PHASE_78_QA.json").read_text(encoding="utf-8"))["qa"]
 if not q78.get("pass"):raise RuntimeError("Phase78 QA failed")
 log("PROJECT_FINAL_PACKAGE_COMPLETE")
 print(json.dumps({"status":"PHASES_77_78_COMPLETE","phase78_qa":q78,"log":str(LOG)},ensure_ascii=False))
except Exception as e:
 log("PIPELINE_FAILED "+repr(e)+"\n"+traceback.format_exc())
 print(json.dumps({"status":"PIPELINE_FAILED","error":repr(e),"log":str(LOG)},ensure_ascii=False))
 raise
