import json,hashlib,pathlib
root=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_46_MCZ_ALTERNATIVE_ACCESS_AND_SPECIMEN_LEVEL_DATA_RECOVERY")
qa=json.loads((root/"04_REPORTS"/"PHASE46_FINAL_QA.json").read_text(encoding="utf-8"))
probe=json.loads((root/"02_ALTERNATIVE_DATA_ENDPOINTS"/"PHASE46_MEDIA_API_PROBE.json").read_text(encoding="utf-8"))
qa["media_search_API_probe"]={"attempted_queries":len(probe),"successful_responses":sum("status" in x for x in probe),"timeouts":sum("error" in x for x in probe),"scope":"only tested against specimen 843621; not exhaustive"}
qa["original_label_images_acquired"]=0
(root/"04_REPORTS"/"PHASE46_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
report=root/"04_REPORTS"/"PHASE_46_REPORT.md"
txt=report.read_text(encoding="utf-8")
txt=txt.replace("The MEDIA field is blank in all six returned specimen rows. This is not proof that no media exist elsewhere in MCZbase.","The MEDIA field is blank in all six returned specimen rows. Three documented MediaSearch endpoint query variants were also attempted for specimen 843621, but all timed out; this was not an exhaustive media search and is not proof that no media exist elsewhere in MCZbase.")
report.write_text(txt,encoding="utf-8")
files=[]
for p in sorted(root.rglob("*")):
 if p.is_file() and p.name!="PHASE_46_SHA256_MANIFEST.json":
  files.append({"path":str(p.relative_to(root)),"size_bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
man={"phase":46,"algorithm":"SHA-256","file_count":len(files),"files":files}
(root/"PHASE_46_SHA256_MANIFEST.json").write_text(json.dumps(man,ensure_ascii=False,indent=2),encoding="utf-8")
bad=[]
for x in files:
 p=root/x["path"]
 if not p.exists() or p.stat().st_size!=x["size_bytes"] or hashlib.sha256(p.read_bytes()).hexdigest()!=x["sha256"]:bad.append(x["path"])
qa["phase46_manifest_entries"]=len(files);qa["phase46_manifest_failures"]=len(bad)
(root/"04_REPORTS"/"PHASE46_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"phase46_files":len(files),"manifest_failures":bad,"media_probe":qa["media_search_API_probe"],"upstream_phase45_verified":qa["upstream_phase45_verified"],"upstream_failures":qa["upstream_failures"]},ensure_ascii=False,indent=2))
