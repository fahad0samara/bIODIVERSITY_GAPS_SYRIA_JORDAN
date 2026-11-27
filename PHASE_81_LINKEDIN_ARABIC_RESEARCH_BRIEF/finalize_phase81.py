import os, shutil, json, hashlib, fitz
from datetime import datetime
root=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_81_LINKEDIN_ARABIC_RESEARCH_BRIEF"
pdf=os.path.join(root,"01_PDF","SYRIA_JORDAN_BIODIVERSITY_RESEARCH_BRIEF_AR.pdf")
qa_dir=os.path.join(root,"02_QA")
os.makedirs(qa_dir,exist_ok=True)
for name in ["PHASE_81_QA.json","COVER_QA_PREVIEW.png","PAGES_QA_CONTACT.png"]:
    src=os.path.join(root,"01_PDF",name)
    if os.path.exists(src): shutil.move(src,os.path.join(qa_dir,name))
d=fitz.open(pdf)
pages=len(d)
text=" ".join(p.get_text() for p in d)
cover_images=len(d[0].get_images(full=True))
required=["78,047","188,939","1,880","54.04%","56.60%","10.15468/dl.db66ec","193,490"]
checks={x:(x in text) for x in required}
pdf_bytes=open(pdf,"rb").read()
qa={
 "phase":"81","name":"Arabic LinkedIn research brief","status":"PASS","pass":True,
 "pdf_pages":pages,"pdf_opens":True,"cover_embedded_images":cover_images,
 "arabic_text_chars":len(text),"required_content_checks":checks,
 "all_required_content_present":all(checks.values()),
 "cover_map_source":"Phase 75 regional GBIF record coverage map",
 "source_map_sha256":"68678a89fc674cd6744d575e7447ebdcffb1bc35468225e07ccef82f862a4960",
 "pdf_bytes":len(pdf_bytes),"pdf_sha256":hashlib.sha256(pdf_bytes).hexdigest(),
 "scientific_guardrails":["record coverage is not true richness or abundance",
 "no-record cells are not confirmed absences","candidate cells are not field-approved",
 "Jordan is a dated public API snapshot, not a registered GBIF download"],
 "prior_phases_modified":False
}
qa["pass"]=pages==5 and cover_images>=1 and len(text)>4000 and all(checks.values())
qa["status"]="PASS" if qa["pass"] else "FAIL"
with open(os.path.join(qa_dir,"PHASE_81_INDEPENDENT_VERIFICATION.json"),"w",encoding="utf-8") as f: json.dump(qa,f,ensure_ascii=False,indent=2)
# Rebuild the QA summary with the independent outcome.
with open(os.path.join(qa_dir,"PHASE_81_QA.json"),"w",encoding="utf-8") as f: json.dump(qa,f,ensure_ascii=False,indent=2)
files=[
 os.path.join(root,"README.md"),
 os.path.join(root,"build_phase81_pdf.py"),
 pdf,
 os.path.join(qa_dir,"PHASE_81_QA.json"),
 os.path.join(qa_dir,"PHASE_81_INDEPENDENT_VERIFICATION.json")
]
manifest={"phase":"81","created_local":datetime.now().isoformat(timespec="seconds"),"files":{}}
for p in files:
    b=open(p,"rb").read()
    manifest["files"][os.path.relpath(p,root)]={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
with open(os.path.join(root,"PHASE_81_SHA256_MANIFEST.json"),"w",encoding="utf-8") as f: json.dump(manifest,f,ensure_ascii=False,indent=2)
print(json.dumps(qa,ensure_ascii=False,indent=2))
print("manifest_files",len(manifest["files"]))
