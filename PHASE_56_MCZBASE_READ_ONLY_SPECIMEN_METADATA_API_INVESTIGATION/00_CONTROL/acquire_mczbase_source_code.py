import requests,json,hashlib,re
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
OUT=ROOT/"01_PUBLIC_SOURCE_CODE";OUT.mkdir(exist_ok=True)
s=requests.Session();s.headers.update({"User-Agent":"phase56-readonly-research/1.0","Accept":"application/vnd.github+json"})
repo_url="https://api.github.com/repos/MCZbase/MCZbase"
result={}
try:
 r=s.get(repo_url,timeout=(10,30));result["repo_status"]=r.status_code
 meta=r.json();result["repo_metadata"]={k:meta.get(k) for k in ["full_name","default_branch","html_url","updated_at","pushed_at","description"]}
 branch=meta.get("default_branch","main")
 tr=s.get(f"https://api.github.com/repos/MCZbase/MCZbase/git/trees/{branch}?recursive=1",timeout=(15,60))
 result["tree_status"]=tr.status_code
 if tr.status_code==200:
  tree=tr.json();result["tree_truncated"]=tree.get("truncated",False);paths=[x["path"] for x in tree.get("tree",[]) if x.get("type")=="blob"]
  result["tree_file_count"]=len(paths)
  patterns=["search.cfc","specimens/","collection_object","cataloged_item","guid","application.cfc","routes"]
  selected=[p for p in paths if any(k in p.lower() for k in patterns) and p.lower().endswith((".cfc",".cfm",".js",".md",".txt"))]
  result["selected_paths"]=selected[:100]
  (OUT/"MCZBASE_GITHUB_TREE_SELECTED.json").write_text(json.dumps(selected[:100],ensure_ascii=False,indent=2),encoding="utf-8")
  fetched=[]
  for i,p in enumerate(selected[:80],1):
   url=f"https://raw.githubusercontent.com/MCZbase/MCZbase/{branch}/{p}"
   try:
    fr=s.get(url,timeout=(10,30))
    rec={"path":p,"status":fr.status_code,"bytes":len(fr.content),"sha256":hashlib.sha256(fr.content).hexdigest()}
    if fr.status_code==200:
     safe=re.sub(r"[^A-Za-z0-9._-]+","_",p.replace("/","__"))
     (OUT/safe).write_bytes(fr.content);rec["saved_file"]=safe
    fetched.append(rec)
   except Exception as e:fetched.append({"path":p,"error":repr(e)})
   if i%10==0:print("fetched",i,"/",min(len(selected),80))
  result["fetched_files"]=fetched
except Exception as e:result["error"]=repr(e)
(ROOT/"00_CONTROL"/"PHASE56_GITHUB_SOURCE_ACQUISITION.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"repo_status":result.get("repo_status"),"repo":result.get("repo_metadata"),"tree_status":result.get("tree_status"),"tree_files":result.get("tree_file_count"),"selected":len(result.get("selected_paths",[])),"fetched_ok":sum(1 for x in result.get("fetched_files",[]) if x.get("status")==200)},ensure_ascii=False,indent=2))
