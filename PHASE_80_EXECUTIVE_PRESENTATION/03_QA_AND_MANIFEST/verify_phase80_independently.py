from pathlib import Path
import hashlib, json, zipfile
from pptx import Presentation
base=Path(r"C:\\Users\\fahad\\Documents\\BIODIVERSITY_GAPS_SYRIA_JORDAN\\PHASE_80_EXECUTIVE_PRESENTATION")
manifest=json.loads((base/"PHASE_80_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
checks=[]
for item in manifest["files"]:
    p=Path(item["path"])
    actual=hashlib.sha256(p.read_bytes()).hexdigest()
    checks.append({"path":str(p),"exists":p.exists(),"bytes_match":p.stat().st_size==item["bytes"],"sha256_match":actual==item["sha256"]})
ppt=base/"01_PRESENTATION"/"SYRIA_JORDAN_BIODIVERSITY_EXECUTIVE_BRIEFING_AR.pptx"
with zipfile.ZipFile(ppt) as z:
    zip_bad=z.testzip()
    media=[n for n in z.namelist() if n.startswith("ppt/media/")]
prs=Presentation(str(ppt))
slides=[]
for i,slide in enumerate(prs.slides,1):
    slides.append("\\n".join(sh.text for sh in slide.shapes if getattr(sh,"has_text_frame",False)))
slide2=slides[1] if len(slides)>1 else ""
all_text="\\n".join(slides)
result={
 "phase":"80","independent_verification":"PASS" if all(c["exists"] and c["bytes_match"] and c["sha256_match"] for c in checks) and zip_bad is None and len(slides)==13 and len(media)==11 and "1,880" in slide2 and "2,373" not in slide2 else "FAIL",
 "manifest_checks":checks,"slide_count":len(slides),"embedded_media_count":len(media),"pptx_zip_test":"PASS" if zip_bad is None else str(zip_bad),
 "slide_2_has_correct_total":"1,880" in slide2,"slide_2_old_incorrect_total_absent":"2,373" not in slide2,
 "limitations_mentioned":("لا تثبت غياب الأنواع" in all_text and "لا تقدّر الوفرة" in all_text),
 "next_steps_mentioned":("تنزيل GBIF مسجل" in all_text and "التصاريح" in all_text)
}
out=base/"03_QA_AND_MANIFEST"/"PHASE_80_INDEPENDENT_VERIFICATION.json"
out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=False,indent=2))
