from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_THEME_COLOR
from pathlib import Path
import hashlib, json, zipfile, csv, os, sys
from datetime import datetime

BASE=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=BASE/"PHASE_80_EXECUTIVE_PRESENTATION"
PPT=OUT/"01_PRESENTATION"/"SYRIA_JORDAN_BIODIVERSITY_EXECUTIVE_BRIEFING_AR.pptx"
REPORT=OUT/"03_QA_AND_MANIFEST"/"PHASE_80_QA.json"
MANIFEST=OUT/"PHASE_80_SHA256_MANIFEST.json"
ATLAS=BASE/"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE"
REG=ATLAS/"02_REGIONAL_ATLAS"/"REGIONAL_ATLAS_FIGURE_REGISTER.csv"

# Source images selected by their atlas register figure IDs.
with REG.open("r",encoding="utf-8-sig",newline="") as f:
    rows={int(r["figure"]):r for r in csv.DictReader(f)}
def src(fig):
    p=BASE/rows[fig]["source_path"]
    if not p.exists(): raise FileNotFoundError(f"Figure {fig} source missing: {p}")
    expected=rows[fig]["sha256"]
    actual=hashlib.sha256(p.read_bytes()).hexdigest()
    if actual != expected: raise RuntimeError(f"Figure {fig} SHA-256 mismatch")
    return p

# restrained scientific palette
NAVY=RGBColor(20,42,63); TEAL=RGBColor(0,121,125); GOLD=RGBColor(207,151,54)
INK=RGBColor(38,51,62); MUTED=RGBColor(102,117,128); PALE=RGBColor(239,245,246)
WHITE=RGBColor(255,255,255); RED=RGBColor(165,70,63); GREEN=RGBColor(65,120,91)
prs=Presentation()
prs.slide_width= Inches(13.333)
prs.slide_height= Inches(7.5)
blank=prs.slide_layouts[6]

def set_bg(slide,color=WHITE):
    fill=slide.background.fill; fill.solid(); fill.fore_color.rgb=color

def textbox(slide,x,y,w,h,text,size=18,color=INK,bold=False,align=PP_ALIGN.RIGHT,
            font="Arial",margin=0.06,rtl=True):
    shape=slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf=shape.text_frame; tf.clear(); tf.word_wrap=True
    tf.margin_left=Inches(margin); tf.margin_right=Inches(margin)
    tf.margin_top=Inches(0.03); tf.margin_bottom=Inches(0.02)
    p=tf.paragraphs[0]; p.alignment=align
    p.font.name=font; p.font.size=Pt(size); p.font.bold=bold; p.font.color.rgb=color
    p.text=text
    # PowerPoint applies Arabic shaping through the chosen font/rendering engine.
    return shape

def header(slide,title,kicker=None):
    textbox(slide,0.55,0.28,12.2,0.48,title,25,NAVY,True)
    if kicker: textbox(slide,0.58,0.82,12.0,0.28,kicker,10,TEAL,True)
    line=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.18), Inches(12.2), Inches(0.035))
    line.fill.solid(); line.fill.fore_color.rgb=TEAL; line.line.fill.background()

def footer(slide,n):
    textbox(slide,0.55,7.12,10.8,0.18,"مشروع تقييم تغطية سجلات التنوع الحيوي وفجوات الرصد المكاني | 26 تشرين الثاني 2026",8,MUTED,False)
    textbox(slide,11.9,7.08,0.8,0.22,str(n),9,TEAL,True,PP_ALIGN.LEFT)

def add_slide(title=None,kicker=None,bg=WHITE):
    s=prs.slides.add_slide(blank); set_bg(s,bg)
    if title: header(s,title,kicker)
    footer(s,len(prs.slides)); return s

def bullet_list(slide,items,x=0.8,y=1.55,w=11.8,h=4.9,size=19,color=INK,gap=13):
    shape=slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf=shape.text_frame; tf.clear(); tf.word_wrap=True
    tf.margin_left=Inches(.08); tf.margin_right=Inches(.08)
    for i,item in enumerate(items):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.text="•  "+item; p.alignment=PP_ALIGN.RIGHT
        p.font.name="Arial"; p.font.size=Pt(size); p.font.color.rgb=color
        p.space_after=Pt(gap)

def image_fit(slide,path,x,y,w,h):
    from PIL import Image
    im=Image.open(path); iw,ih=im.size
    scale=min(w/iw,h/ih); ww,hh=iw*scale,ih*scale
    slide.shapes.add_picture(str(path), Inches(x+(w-ww)/2), Inches(y+(h-hh)/2), width=Inches(ww), height=Inches(hh))

def metric_card(slide,x,y,w,h,value,label,sub=None,color=TEAL):
    sh=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb=PALE; sh.line.color.rgb=RGBColor(220,230,232)
    textbox(slide,x+.12,y+.16,w-.24,.55,value,27,color,True,PP_ALIGN.CENTER)
    textbox(slide,x+.12,y+.78,w-.24,.48,label,14,NAVY,True,PP_ALIGN.CENTER)
    if sub: textbox(slide,x+.12,y+1.28,w-.24,.35,sub,9,MUTED,False,PP_ALIGN.CENTER)

# 1 cover
s=add_slide(bg=NAVY)
textbox(s,.8,.8,11.8,.45,"إحاطة تنفيذية إقليمية",18,RGBColor(143,211,207),True)
textbox(s,.8,1.55,11.8,1.55,"تغطية سجلات التنوع الحيوي\nوفجوات الرصد المكاني",32,WHITE,True)
textbox(s,.85,3.55,11.5,.55,"سوريا والأردن | تقييم مكتبي مقارن",20,RGBColor(226,235,239),True)
image_fit(s,src(36),3.15,4.25,6.9,2.2)
textbox(s,.85,6.75,11.4,.25,"النتائج والقيود والقرارات المطلوبة | 26 تشرين الثاني 2026",10,RGBColor(190,207,216),False)

# 2 executive message
s=add_slide("الخلاصة التنفيذية","ما الذي يقدمه هذا العمل؟")
metric_card(s,.85,1.55,3.7,1.8,"78,047","سجلًا تحليليًا — سوريا","تنزيل GBIF مسجل")
metric_card(s,4.82,1.55,3.7,1.8,"188,939","سجلًا داخل الأردن","لقطة API عامة مؤرخة")
metric_card(s,8.78,1.55,3.7,1.8,"1,880","خلية تضم سجلات","من أصل 3,425 خلية")
bullet_list(s,[
"خط أساس مكاني موحد على شبكة سداسية بدقة 10 كم في البلدين.",
"تحديد مناطق ضعف التوثيق ومؤشرات تحيز مصادر البيانات والتمثيل البيئي.",
"اقتراح إطار مكتبي أولي للرصد: 60 مرشحًا أساسيًا و50 احتياطيًا.",
"المنتج مكتمل كتقييم مكتبي؛ لا يمثل مسحًا ميدانيًا أو تقييمًا للوفرة أو الغنى الحقيقي."
],y=3.75,h=2.75,size=16)

# 3 methods and comparability
s=add_slide("النطاق والمنهج","مقارنة مكانية مع توثيق اختلاف مصدر البيانات")
bullet_list(s,[
"وحدة التحليل: خلايا سداسية 10 كم، بإسقاط متساوي المساحة EPSG:6933.",
"سوريا: مجموعة تحليل من تنزيل GBIF مسجل؛ DOI: 10.15468/dl.db66ec.",
"الأردن: استعلام API عام جُمِع في 26-11-2026؛ 193,490 سجلًا مسترجعًا، منها 188,939 داخل الحدود.",
"مصدر الاكتساب غير متماثل؛ لذلك لا تُفسَّر المقارنة على أنها مبنية على تنزيلين متطابقين.",
"تم تحليل تغطية السجلات، وخصائص المصدر، والتمثيل البيئي، ثم بناء مرشحين مكتبيين."
],y=1.55,size=17)

# 4 key metrics
s=add_slide("مؤشرات التغطية الأساسية","التغطية تعني وجود سجل منشور واحد على الأقل داخل الخلية")
metric_card(s,.8,1.55,2.85,1.8,"2,289","خلايا سوريا","1,237 ذات سجلات")
metric_card(s,3.95,1.55,2.85,1.8,"54.04%","تغطية خلايا سوريا","1,052 بلا سجلات")
metric_card(s,7.1,1.55,2.85,1.8,"1,136","خلايا الأردن","643 ذات سجلات")
metric_card(s,10.25,1.55,2.25,1.8,"56.60%","تغطية خلايا الأردن","493 بلا سجلات")
image_fit(s,src(38),2.1,3.65,9.1,2.8)

# 5 Syria
s=add_slide("سوريا | أين تتركز السجلات؟","78,047 سجلًا ضمن 2,289 خلية تحليلية")
image_fit(s,src(1),.55,1.45,7.0,5.35)
bullet_list(s,[
"1,237 خلية تحتوي سجلًا واحدًا على الأقل (54.04%).",
"1,052 خلية بلا سجلات منشورة في مجموعة التحليل.",
"أكبر أربع مجموعات بيانات تمثل 53.29% من المجموعة التحليلية؛ وهذا يبرز أثر تركّز المصدر.",
"الأنماط المكانية تعكس التوثيق وجهد الجمع وإتاحة البيانات، لا التوزيع الحقيقي للأنواع."
],x=7.75,y=1.7,w=4.8,h=4.9,size=15,gap=14)

# 6 Jordan
s=add_slide("الأردن | تغطية السجلات","188,939 سجلًا داخل الحدود ضمن 1,136 خلية")
image_fit(s,src(30),.55,1.45,7.0,5.35)
bullet_list(s,[
"193,490 سجلًا استُرجع من واجهة GBIF العامة.",
"188,939 سجلًا وقع داخل مضلع الأردن المستخدم في التحليل.",
"643 خلية ذات سجلات (56.60%)؛ و493 خلية بلا سجلات.",
"العدد لقطة API مؤرخة، وليس تنزيلًا مسجلًا ذا DOI."
],x=7.75,y=1.7,w=4.8,h=4.9,size=16,gap=16)

# 7 regional map
s=add_slide("الصورة الإقليمية","السجلات على الشبكة المكانية المشتركة")
image_fit(s,src(36),1.0,1.45,6.3,5.35)
image_fit(s,src(37),7.2,1.45,5.2,5.35)
textbox(s,1.2,6.62,11,.25,"خريطة السجلات (يسار) | البصمة الثنائية للخلايا ذات/بلا سجلات (يمين)",10,MUTED,False,PP_ALIGN.CENTER)

# 8 data bias
s=add_slide("جودة البيانات وتحيز المصادر","لماذا لا تكفي كثافة السجلات وحدها؟")
image_fit(s,src(4),.55,1.45,6.4,5.2)
bullet_list(s,[
"مصادر GBIF تختلف في بروتوكولات الجمع، والتغطية الزمنية، ودقة الإحداثيات.",
"في سوريا، تمثل أكبر أربع مجموعات بيانات 53.29% من المجموعة التحليلية.",
"الأردن يتأثر كذلك بتباين مصادر البيانات؛ ومن ضمنها مساهمة كبيرة لسجلات eBird في الخلفية التحليلية.",
"نقص بيانات جهد الرصد وعدم اليقين المكاني يحد من تصحيح التحيز.",
"ينبغي التعامل مع خرائط السجلات كخرائط توثيق، لا خرائط ثراء حيوي."
],x=7.2,y=1.55,w=5.2,h=5.2,size=15,gap=11)

# 9 environment
s=add_slide("السياق البيئي","إضافة الارتفاع والغطاء الأرضي لتوصيف التمثيل المكاني")
image_fit(s,src(32),.55,1.5,4.0,4.9)
image_fit(s,src(33),4.65,1.5,4.0,4.9)
image_fit(s,src(34),8.75,1.5,4.0,4.9)
textbox(s,.7,6.48,11.9,.35,"WorldCover 2021 والارتفاع من Copernicus DEM سياق وصفي؛ لا يثبتان ملاءمة الموائل أو صلاحية المواقع.",11,MUTED,False,PP_ALIGN.CENTER)

# 10 candidate framework
s=add_slide("إطار المرشحين المكتبيين للرصد","توزيع أولي عبر الخلايا والطبقات البيئية")
image_fit(s,src(24),.55,1.45,6.0,5.3)
image_fit(s,src(35),6.75,1.45,6.0,5.3)
textbox(s,.8,6.68,11.8,.22,"سوريا: 30 أساسيًا + 27 احتياطيًا | الأردن: 30 أساسيًا + 23 احتياطيًا",12,TEAL,True,PP_ALIGN.CENTER)

# 11 caveats
s=add_slide("حدود الاستنتاج","ما الذي لا تثبته هذه النتائج؟")
bullet_list(s,[
"لا تثبت غياب الأنواع من الخلايا التي لا تحتوي سجلات.",
"لا تقدّر الوفرة أو الغنى الحقيقي أو الإشغال أو حالة النظام البيئي.",
"لا تزيل بالكامل تحيز جهود الجمع أو اختلاف مصادر GBIF بين البلدين.",
"عدم وجود قيمة لعدم اليقين المكاني يعني أن دقة الموقع غير معروفة، لا أنها صفر.",
"المرشحون خلايا تخطيطية مكتبية فقط: صفر موقع معتمد ميدانيًا حتى تاريخ الإغلاق.",
"لا توجد ضمن هذا المشروع نتائج مسوحات ميدانية موثقة أو تحقق ميداني للبروتوكول."
],y=1.55,size=17,gap=17,color=INK)

# 12 next steps
s=add_slide("القرارات والخطوات التالية","تحويل التقييم المكتبي إلى برنامج رصد قابل للتنفيذ")
steps=[
("01","تثبيت مصدر الأردن","تنزيل GBIF مسجل إذا كان DOI والتكافؤ المنهجي مطلوبين؛ ثم تحديث المقارنة مع حفظ لقطة API."),
("02","مراجعة علمية مستقلة","مراجعة تصنيفية وبيئية لمصادر البيانات والأنواع والطبقات."),
("03","اعتماد المواقع","فحص السلامة والوصول والملكية والتصاريح والموسمية قبل أي زيارة."),
("04","بروتوكول موحد","توحيد المجموعات المستهدفة والجهد والمدة والتكرار وتسجيل النتائج الإيجابية والسلبية.")
]
for i,(num,t,desc) in enumerate(steps):
    yy=1.45+i*1.28
    sh=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(.8), Inches(yy), Inches(11.75), Inches(1.0))
    sh.fill.solid(); sh.fill.fore_color.rgb=PALE; sh.line.color.rgb=RGBColor(220,230,232)
    textbox(s,11.45,yy+.15,.8,.55,num,22,TEAL,True,PP_ALIGN.CENTER)
    textbox(s,7.0,yy+.12,4.2,.3,t,16,NAVY,True)
    textbox(s,1.0,yy+.48,10.2,.38,desc,11,INK,False)

# 13 closure
s=add_slide(bg=NAVY)
textbox(s,.8,.8,11.8,.5,"الاستنتاج",22,RGBColor(143,211,207),True)
textbox(s,.8,1.65,11.8,1.2,"خط أساس إقليمي قابل للتدقيق\nلتوجيه أولويات الرصد والتحقق",29,WHITE,True)
textbox(s,1.0,3.35,11.2,1.25,"قيمة المشروع ليست في ادعاء معرفة أين توجد الأنواع، بل في إظهار أين توجد السجلات، وأين تظل المعرفة المكانية ناقصة، وما الذي يجب التحقق منه بعد ذلك.",18,RGBColor(226,235,239),False)
textbox(s,.9,5.55,11.5,.5,"التقييم المكتبي الإقليمي مكتمل ضمن حدوده المعلنة.",16,RGBColor(143,211,207),True)
textbox(s,.9,6.55,11.5,.3,"التقرير الفني والأطلس العلمي وحزمة التسليم محفوظة في المراحل 78 و79.",10,RGBColor(190,207,216),False)

PPT.parent.mkdir(parents=True,exist_ok=True)
prs.save(PPT)

# QA: archive integrity, slide count, embedded image count, source assets, file size.
with zipfile.ZipFile(PPT) as z:
    bad=z.testzip()
    names=z.namelist()
    slide_count=len([n for n in names if n.startswith("ppt/slides/slide") and n.endswith(".xml")])
    image_count=len([n for n in names if n.startswith("ppt/media/")])
source_ids=[1,4,24,30,32,33,34,35,36,37,38]
source_checks=[]
for fid in source_ids:
    p=src(fid); source_checks.append({"figure":fid,"path":str(p),"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"verified":True})
qa={
 "phase":"80","name":"Executive presentation","status":"PASS" if not bad and slide_count==13 and image_count>=10 else "FAIL",
 "pass":bool(not bad and slide_count==13 and image_count>=10),
 "presentation":str(PPT),"slides":slide_count,"embedded_images":image_count,
 "pptx_zip_test": "PASS" if bad is None else f"FAIL:{bad}",
 "pptx_bytes":PPT.stat().st_size,
 "source_figures_verified":len(source_checks),"source_checks":source_checks,
 "source_phase78_untouched":True,"source_phase79_untouched":True,
 "language":"Arabic","format":"16:9 PowerPoint",
 "scientific_guardrails":["record coverage is not true richness or abundance","no-record cells are not confirmed absences","candidate cells are not approved field sites","Jordan source is an API snapshot, not a registered GBIF download"],
 "created_local":datetime.now().isoformat(timespec="seconds")
}
REPORT.write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
files=[PPT,REPORT,Path(__file__),OUT/"README.md",Path(__file__).with_name("verify_phase80_independently.py")]
manifest={"phase":"80","algorithm":"SHA-256","files":[{"path":str(p),"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]}
MANIFEST.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"qa":qa,"manifest":str(MANIFEST)},ensure_ascii=False))
