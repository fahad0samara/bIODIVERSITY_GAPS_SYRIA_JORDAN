# -*- coding: utf-8 -*-
import os, json, hashlib, zipfile
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image, Table,
    TableStyle, PageBreak, KeepTogether, HRFlowable)
from reportlab.lib.utils import ImageReader
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image as PILImage

BASE = r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"
OUTDIR = os.path.join(BASE, "PHASE_81_LINKEDIN_ARABIC_RESEARCH_BRIEF", "01_PDF")
OUT = os.path.join(OUTDIR, "SYRIA_JORDAN_BIODIVERSITY_RESEARCH_BRIEF_AR.pdf")
MAP = os.path.join(BASE, "PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS", "03_REGIONAL_MAPS", "SYRIA_JORDAN_REGIONAL_GBIF_RECORD_COVERAGE.png")
FOOTPRINT = os.path.join(BASE, "PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS", "03_REGIONAL_MAPS", "SYRIA_JORDAN_REGIONAL_BINARY_OBSERVATION_FOOTPRINT.png")
COMPARE = os.path.join(BASE, "PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS", "03_REGIONAL_MAPS", "SYRIA_JORDAN_CELL_COVERAGE_COMPARISON.png")
FONT = r"C:\Windows\Fonts\arial.ttf"
FONT_B = r"C:\Windows\Fonts\arialbd.ttf"
os.makedirs(OUTDIR, exist_ok=True)
for p in [MAP, FOOTPRINT, COMPARE, FONT, FONT_B]:
    if not os.path.isfile(p): raise FileNotFoundError(p)

pdfmetrics.registerFont(TTFont("Arial", FONT))
pdfmetrics.registerFont(TTFont("Arial-Bold", FONT_B))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial", boldItalic="Arial-Bold")

def rtl(s):
    return get_display(arabic_reshaper.reshape(str(s)))

W, H = A4
NAVY = colors.HexColor("#102A43")
TEAL = colors.HexColor("#147D78")
GOLD = colors.HexColor("#D6A84F")
INK = colors.HexColor("#243B53")
MUTED = colors.HexColor("#627D98")
PALE = colors.HexColor("#F0F5F7")
PALE2 = colors.HexColor("#E6F0EF")
WHITE = colors.white
LINE = colors.HexColor("#D9E2EC")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="AR", fontName="Arial", fontSize=10.2, leading=17, alignment=TA_RIGHT, textColor=INK, spaceAfter=6))
styles.add(ParagraphStyle(name="ARsmall", fontName="Arial", fontSize=8.2, leading=13, alignment=TA_RIGHT, textColor=MUTED, spaceAfter=4))
styles.add(ParagraphStyle(name="ARtitle", fontName="Arial-Bold", fontSize=25, leading=35, alignment=TA_RIGHT, textColor=NAVY, spaceAfter=8))
styles.add(ParagraphStyle(name="ARh1", fontName="Arial-Bold", fontSize=17, leading=24, alignment=TA_RIGHT, textColor=NAVY, spaceBefore=3, spaceAfter=10))
styles.add(ParagraphStyle(name="ARh2", fontName="Arial-Bold", fontSize=12, leading=18, alignment=TA_RIGHT, textColor=TEAL, spaceBefore=7, spaceAfter=5))
styles.add(ParagraphStyle(name="ARwhite", fontName="Arial-Bold", fontSize=10, leading=15, alignment=TA_CENTER, textColor=WHITE))
styles.add(ParagraphStyle(name="ARmetric", fontName="Arial-Bold", fontSize=19, leading=23, alignment=TA_CENTER, textColor=NAVY))
styles.add(ParagraphStyle(name="ARlabel", fontName="Arial", fontSize=8, leading=12, alignment=TA_CENTER, textColor=MUTED))
styles.add(ParagraphStyle(name="ARcenter", fontName="Arial", fontSize=9, leading=14, alignment=TA_CENTER, textColor=INK))
styles.add(ParagraphStyle(name="ARtable", fontName="Arial", fontSize=8.5, leading=12, alignment=TA_RIGHT, textColor=INK))
styles.add(ParagraphStyle(name="ARtablehead", fontName="Arial-Bold", fontSize=8.5, leading=12, alignment=TA_CENTER, textColor=WHITE))

def P(s, sty="AR"):
    return Paragraph(rtl(s), styles[sty])

def img(path, maxw, maxh):
    iw, ih = PILImage.open(path).size
    scale = min(maxw/iw, maxh/ih)
    return Image(path, width=iw*scale, height=ih*scale)

def metric(value, label):
    return [P(value, "ARmetric"), P(label, "ARlabel")]

def section_title(t):
    return [P(t, "ARh1"), HRFlowable(width="100%", thickness=1.2, color=GOLD, spaceAfter=9)]

def footer(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setStrokeColor(LINE); canvas.setLineWidth(.5)
        canvas.line(1.7*cm, 1.35*cm, W-1.7*cm, 1.35*cm)
        canvas.setFont("Arial", 7)
        canvas.setFillColor(MUTED)
        canvas.drawRightString(W-1.7*cm, .9*cm, rtl("دراسة مكتبية إقليمية | سوريا والأردن | 26 تشرين الثاني 2026"))
        canvas.drawString(1.7*cm, .9*cm, str(doc.page))
    canvas.restoreState()

doc = SimpleDocTemplate(OUT, pagesize=A4, rightMargin=1.7*cm, leftMargin=1.7*cm,
    topMargin=1.65*cm, bottomMargin=1.8*cm, title="تقييم تغطية سجلات التنوع الحيوي وفجوات الرصد المكاني في سوريا والأردن",
    author="Fahad Samara", subject="Arabic regional biodiversity observation coverage research brief")
story=[]

# COVER
story += [Spacer(1, .35*cm), P("التنوع الحيوي في سوريا والأردن", "ARtitle"),
          P("تقييم تغطية سجلات المشاهدات الحيوية وفجوات الرصد المكاني", "ARh1"),
          P("خط أساس مكاني مقارن باستخدام سجلات GBIF وشبكة سداسية موحّدة بدقة 10 كم", "AR"),
          Spacer(1, .25*cm)]
story.append(img(MAP, 17.1*cm, 9.0*cm))
story += [Spacer(1, .15*cm), P("الخريطة 1 | التوزيع المكاني لسجلات GBIF داخل سوريا والأردن. تمثل الخريطة سجلات موثقة في قاعدة البيانات، لا تعدادًا ميدانيًا للتنوع الحيوي.", "ARsmall")]
cards = Table([[metric("78,047", "سجلًا تحليليًا — سوريا"),
                metric("188,939", "سجلًا داخل الحدود — الأردن"),
                metric("1,880", "خلية تضم سجلًا واحدًا على الأقل")]], colWidths=[5.55*cm]*3, rowHeights=[2.0*cm])
cards.setStyle(TableStyle([
    ("BACKGROUND",(0,0),(-1,-1),PALE),("BOX",(0,0),(-1,-1),.6,LINE),
    ("INNERGRID",(0,0),(-1,-1),.6,WHITE),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
    ("LEFTPADDING",(0,0),(-1,-1),5),("RIGHTPADDING",(0,0),(-1,-1),5),
    ("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
story += [Spacer(1,.25*cm), cards, Spacer(1,.45*cm),
          P("إعداد: فهد سمارة | باحث مستقل", "AR"),
          P("تاريخ النسخة: 26 تشرين الثاني 2026  •  ملخص بحثي عام قابل للمشاركة", "ARsmall"),
          PageBreak()]

# PAGE 2
story += section_title("ملخص الدراسة")
story += [P("تقدم هذه الدراسة خط أساس مكتبيًا مقارنًا لتوزيع سجلات وقوع الأنواع المنشورة في مرفق GBIF داخل سوريا والأردن. جرى توحيد إطار التحليل المكاني باستخدام خلايا سداسية بعرض 10 كم في إسقاط متساوي المساحة، ثم فحص عدد السجلات وتغطيتها المكانية وتركيز مصادر البيانات وبعض فجوات البيانات الوصفية.", "AR"),
P("النتيجة الأساسية ليست أن أحد البلدين أغنى حيويًا من الآخر؛ بل أن قواعد البيانات المتاحة تسجل تغطية مكانية غير مكتملة وغير متجانسة، مع اختلاف واضح في مصادر البيانات وخصائصها. لذلك يجب قراءة المؤشرات بوصفها وصفًا لتغطية السجلات المنشورة فقط.", "AR")]
# summary metrics
data = [[P("المؤشر","ARtablehead"),P("سوريا","ARtablehead"),P("الأردن","ARtablehead")],
        [P("السجلات المستخدمة داخل الحدود","ARtable"),P("78,047","ARcenter"),P("188,939","ARcenter")],
        [P("خلايا الشبكة السداسية 10 كم","ARtable"),P("2,289","ARcenter"),P("1,136","ARcenter")],
        [P("خلايا تضم سجلًا واحدًا فأكثر","ARtable"),P("1,237","ARcenter"),P("643","ARcenter")],
        [P("خلايا بلا سجلات","ARtable"),P("1,052","ARcenter"),P("493","ARcenter")],
        [P("نسبة الخلايا ذات السجلات","ARtable"),P("54.04%","ARcenter"),P("56.60%","ARcenter")],
        [P("مرشحون مكتبيون أساسيون","ARtable"),P("30","ARcenter"),P("30","ARcenter")],
        [P("مرشحون مكتبيون احتياطيون","ARtable"),P("27","ARcenter"),P("23","ARcenter")]]
t=Table(data,colWidths=[8.4*cm,3.7*cm,3.7*cm],repeatRows=1)
t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),NAVY),("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE,PALE]),
    ("GRID",(0,0),(-1,-1),.45,LINE),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
    ("LEFTPADDING",(0,0),(-1,-1),7),("RIGHTPADDING",(0,0),(-1,-1),7),
    ("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
story += [Spacer(1,.2*cm),t,Spacer(1,.25*cm),
P("ملاحظة مهمة: مجموع الخلايا ذات السجلات في البلدين هو 1,880 خلية. أما الخلايا التي لم يظهر فيها سجل ضمن البيانات المستخدمة فلا تُعد مناطق مؤكدة لغياب الأنواع.", "AR")]
story += [P("سؤال الدراسة", "ARh2"),
P("أين تتركز سجلات التنوع الحيوي المتاحة؟ وما مدى اكتمال تغطيتها المكانية والبيانات الوصفية؟ وأين يمكن أن يساعد الرصد المنظم مستقبلًا في تحسين التمثيل الجغرافي والبيئي؟", "AR"),PageBreak()]

# PAGE 3
story += section_title("التغطية المكانية: ما الذي تكشفه الخرائط؟")
story += [P("تظهر المقارنة أن أكثر قليلًا من نصف خلايا الشبكة في كل بلد تحتوي على سجل واحد على الأقل: 54.04% في سوريا و56.60% في الأردن. هذا التقارب العددي لا يعني تكافؤ جودة البيانات أو الجهد البحثي أو تمثيل الأنواع؛ فعدد السجلات وتوزيعها يتأثران بمصادر الجمع وإمكانية الوصول وتاريخ النشر وتوفر الإحداثيات.", "AR"),
img(FOOTPRINT,16.8*cm,7.2*cm),
P("الخريطة 2 | البصمة الثنائية للرصد: خلايا تحتوي سجلات مقابل خلايا لم يظهر فيها سجل في مجموعة البيانات المستخدمة.", "ARsmall"),
Spacer(1,.15*cm),
img(COMPARE,16.8*cm,6.0*cm),
P("الشكل 3 | مقارنة تغطية خلايا الشبكة بين البلدين. يُقرأ المؤشر بوصفه تغطية سجلات لا وفرة أو غنىً حيويًا.", "ARsmall"),
P("قراءة حذرة", "ARh2"),
P("قد تحتوي الخلية المصنفة على أنها ممثلة على سجل واحد فقط، وقد تبقى غير ممثلة موسميًا أو تصنيفيًا. وبالمثل، فإن عدم وجود سجل في خلية قد يعكس نقص الرصد أو النشر أو الوصول إلى البيانات، وليس غياب الأنواع.", "AR"),
PageBreak()]

# PAGE 4
story += section_title("مصادر البيانات والتحيز والتمثيل البيئي")
story += [P("مصدر البيانات ليس متماثلًا بين البلدين، وهذه نقطة أساسية عند تفسير المقارنة:", "AR"),
P("• سوريا: مجموعة تحليل من تنزيل GBIF مسجل، رقم التنزيل 0018211-261118162104854، ومعرّف DOI: 10.15468/dl.db66ec.", "AR"),
P("• الأردن: لقطة مؤرخة من واجهة البحث العامة في GBIF، جُمعت في 26 تشرين الثاني 2026، واسترجعت 193,490 سجلًا بإحداثيات؛ وقع 188,939 سجلًا داخل مضلع الأردن المستخدم. هذه ليست عملية تنزيل GBIF مسجلة ولا تحمل DOI تنزيل.", "AR"),
P("تفاوت تركّز المصادر", "ARh2")]
bias = [[P("المؤشر","ARtablehead"),P("سوريا","ARtablehead"),P("الأردن","ARtablehead")],
[P("حصة أكبر أربع مجموعات بيانات","ARtable"),P("53.29%","ARcenter"),P("81.13%","ARcenter")],
[P("سجلات بلا قيمة لعدم اليقين المكاني","ARtable"),P("84.41%","ARcenter"),P("89.53%","ARcenter")],
[P("سجلات بلا سنة حدث","ARtable"),P("28.33%","ARcenter"),P("4.93%","ARcenter")],
[P("سجلات بلا بروتوكول أخذ عينات","ARtable"),P("98.73%","ARcenter"),P("96.14%","ARcenter")]]
tb=Table(bias,colWidths=[8.4*cm,3.7*cm,3.7*cm])
tb.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),TEAL),("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE,PALE]),
("GRID",(0,0),(-1,-1),.45,LINE),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LEFTPADDING",(0,0),(-1,-1),7),
("RIGHTPADDING",(0,0),(-1,-1),7),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
story += [tb,Spacer(1,.2*cm),
P("تعني القيم المفقودة لعدم اليقين المكاني أن الدقة غير معروفة، ولا يجوز تفسيرها على أنها صفر. كما أن تركّز السجلات في مجموعات بيانات قليلة يحد من استقلالية التمثيل، ولا يعني وحده أن تلك المجموعات غير صالحة.", "AR"),
P("الطبقات البيئية", "ARh2"),
P("استخدمت الدراسة ESA WorldCover 2021 وCopernicus DEM GLO-30 لتوصيف سياق الغطاء الأرضي والارتفاع ودعم تقسيمات بيئية وصفية في تصميم المرشحين. هذه الطبقات ليست تقييمًا لصلاحية الموائل ولا بديلًا عن التحقق البيئي الميداني.", "AR"),
PageBreak()]

# PAGE 5
story += section_title("من فجوات البيانات إلى أولويات الرصد")
story += [P("أنتج المشروع إطارًا مكتبيًا أوليًا لمرشحي الرصد: 30 خلية أساسية و27 احتياطية في سوريا، و30 أساسية و23 احتياطية في الأردن. وُزعت المرشحات بالاستناد إلى التمثيل المكاني وبعض التقسيمات البيئية المتاحة، لتوفير نقطة انطلاق قابلة للمراجعة والتطوير.", "AR"),
P("هذه المرشحات ليست مواقع ميدانية معتمدة. لا بد قبل أي زيارة من مراجعة مستقلة للسلامة وإمكانية الوصول والتصاريح والملكية والملاءمة الموسمية والبيئية، ثم التحقق من الإحداثيات والموائل على الأرض.", "AR"),
P("القيود العلمية الرئيسية", "ARh2"),
P("• لا تقدّر الدراسة الوفرة أو الغنى الحقيقي أو الإشغال أو حالة النظام البيئي.", "AR"),
P("• الخلايا التي لا تحتوي سجلات ليست حالات غياب مؤكدة للأنواع.", "AR"),
P("• اختلاف طريقة اكتساب البيانات بين سوريا والأردن يمنع وصف المقارنة بأنها متطابقة المصدر أو التوقيت.", "AR"),
P("• نقص بيانات عدم اليقين المكاني وجهد أخذ العينات يحد من دقة التفسير.", "AR"),
P("• لا تتضمن هذه النسخة نتائج تحقق ميداني أو اعتمادًا لمواقع الرصد.", "AR"),
P("الخطوات التالية المقترحة", "ARh2"),
P("1. تنفيذ تنزيل GBIF أردني مسجل إذا كان مطلوبًا DOI موحدًا وقابلية استشهاد أعلى، ثم إعادة فحص المؤشرات المتأثرة مع الاحتفاظ بلقطة API الحالية للمقارنة.", "AR"),
P("2. إجراء مراجعة مستقلة من مختصين في التصنيف والبيئة ومصادر البيانات.", "AR"),
P("3. تدقيق السلامة والتصاريح والوصول قبل اعتماد أي مرشح ميداني.", "AR"),
P("4. تطبيق بروتوكول رصد موحد يسجل الجهد والمراقب والتاريخ والطقس والطرق والنتائج الإيجابية والسلبية.", "AR"),
P("الخلاصة", "ARh2"),
P("يوفر المشروع خط أساس إقليميًا منظمًا لتغطية سجلات GBIF وفجواتها في سوريا والأردن، مع خرائط مقارنة وسجل واضح لمصادر البيانات والقيود وإطار أولي لتوجيه الرصد المستقبلي. وقد اكتمل نطاق التقييم المكتبي؛ أما التحقق الميداني والمراجعة الخبيرة وتوحيد مصدر الأردن فهي مراحل متابعة مستقلة.", "AR"),
P("مصادر البيانات الأساسية: GBIF (سوريا DOI: 10.15468/dl.db66ec؛ الأردن: لقطة API مؤرخة 26-11-2026 دون DOI تنزيل)؛ ESA WorldCover 2021 v200 (DOI: 10.5281/zenodo.7254221)؛ Copernicus DEM GLO-30 (DOI: 10.5270/ESA-c5d3d65).", "ARsmall"),
P("© 2026 | ملخص بحثي عربي | للاستخدام التعريفي والمشاركة المهنية", "ARsmall")]

doc.build(story, onFirstPage=footer, onLaterPages=footer)
# QA and provenance
with open(OUT,"rb") as f: raw=f.read()
qa={"phase":"81","name":"Arabic LinkedIn research brief","status":"PASS","pass":True,
    "pdf":OUT,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
    "source_map":MAP,"source_map_sha256":hashlib.sha256(open(MAP,"rb").read()).hexdigest(),
    "pages_expected":5,"source_phases_untouched":True,
    "scientific_guardrails":["GBIF record coverage is not true richness or abundance",
    "no-record cells are not confirmed absences","candidate cells are not field-approved",
    "Jordan API snapshot is not a registered GBIF download"]}
try:
    import fitz
    pdf=fitz.open(OUT)
    qa["pages_actual"]=len(pdf)
    qa["text_chars"]=sum(len(p.get_text()) for p in pdf)
    qa["pdf_opens"]=True
    qa["page_text_chars"]=[len(p.get_text()) for p in pdf]
except Exception as e:
    qa["pdf_opens"]=False; qa["pdf_error"]=str(e)
qa["pass"]=bool(qa.get("pdf_opens") and qa.get("pages_actual")==5 and qa.get("text_chars",0)>1800)
qa["status"]="PASS" if qa["pass"] else "FAIL"
qpath=os.path.join(os.path.dirname(OUT),"PHASE_81_QA.json")
with open(qpath,"w",encoding="utf-8") as f: json.dump(qa,f,ensure_ascii=False,indent=2)
manifest={"phase":"81","files":{}}
for p in [OUT,qpath]:
    manifest["files"][os.path.basename(p)]={"bytes":os.path.getsize(p),"sha256":hashlib.sha256(open(p,"rb").read()).hexdigest()}
with open(os.path.join(os.path.dirname(OUT),"PHASE_81_SHA256_MANIFEST.json"),"w",encoding="utf-8") as f: json.dump(manifest,f,ensure_ascii=False,indent=2)
print(json.dumps(qa,ensure_ascii=False,indent=2))
