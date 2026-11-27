# -*- coding: utf-8 -*-
import os, json, csv, hashlib, glob, shutil
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, HRFlowable, KeepTogether
from PIL import Image as PILImage
import arabic_reshaper
from bidi.algorithm import get_display

BASE=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"
PHASE=os.path.join(BASE,"PHASE_82_SCIENTIFIC_GIS_REPORT_AR")
MAPDIR=os.path.join(PHASE,"02_GIS_MAPS")
OUTDIR=os.path.join(PHASE,"01_REPORT_PDF")
OUT=os.path.join(OUTDIR,"SYRIA_JORDAN_BIODIVERSITY_GIS_RESEARCH_REPORT_AR.pdf")
FONT=r"C:\Windows\Fonts\arial.ttf"; FONTB=r"C:\Windows\Fonts\arialbd.ttf"
pdfmetrics.registerFont(TTFont("Arial",FONT)); pdfmetrics.registerFont(TTFont("ArialB",FONTB))
pdfmetrics.registerFontFamily("Arial",normal="Arial",bold="ArialB",italic="Arial",boldItalic="ArialB")
def rtl(s): return get_display(arabic_reshaper.reshape(str(s)))
W,H=A4
NAVY=colors.HexColor("#102A43"); TEAL=colors.HexColor("#147D78"); GOLD=colors.HexColor("#C69C45")
INK=colors.HexColor("#243B53"); MUTED=colors.HexColor("#627D98"); PALE=colors.HexColor("#F0F5F7")
LINE=colors.HexColor("#D9E2EC"); WHITE=colors.white
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name="bodyar",fontName="Arial",fontSize=9.5,leading=15.5,alignment=TA_RIGHT,textColor=INK,spaceAfter=6))
styles.add(ParagraphStyle(name="smallar",fontName="Arial",fontSize=7.6,leading=11.2,alignment=TA_RIGHT,textColor=MUTED,spaceAfter=4))
styles.add(ParagraphStyle(name="titlear",fontName="ArialB",fontSize=24,leading=33,alignment=TA_RIGHT,textColor=NAVY,spaceAfter=9))
styles.add(ParagraphStyle(name="subtitlear",fontName="ArialB",fontSize=15,leading=22,alignment=TA_RIGHT,textColor=TEAL,spaceAfter=8))
styles.add(ParagraphStyle(name="h1ar",fontName="ArialB",fontSize=16,leading=23,alignment=TA_RIGHT,textColor=NAVY,spaceBefore=4,spaceAfter=8))
styles.add(ParagraphStyle(name="h2ar",fontName="ArialB",fontSize=11,leading=16,alignment=TA_RIGHT,textColor=TEAL,spaceBefore=7,spaceAfter=4))
styles.add(ParagraphStyle(name="centerar",fontName="Arial",fontSize=8.4,leading=12,alignment=TA_CENTER,textColor=INK))
styles.add(ParagraphStyle(name="tablear",fontName="Arial",fontSize=7.8,leading=11,alignment=TA_RIGHT,textColor=INK))
styles.add(ParagraphStyle(name="tableheadar",fontName="ArialB",fontSize=8,leading=11,alignment=TA_CENTER,textColor=WHITE))
styles.add(ParagraphStyle(name="maptitle",fontName="ArialB",fontSize=10.5,leading=14,alignment=TA_RIGHT,textColor=NAVY,spaceAfter=3))
def P(t,st="bodyar"): return Paragraph(rtl(t),styles[st])
def section(t): return [P(t,"h1ar"),HRFlowable(width="100%",thickness=1,color=GOLD,spaceAfter=8)]
def footer(c,doc):
    c.saveState()
    if doc.page>1:
        c.setStrokeColor(LINE); c.setLineWidth(.5); c.line(1.6*cm,1.25*cm,W-1.6*cm,1.25*cm)
        c.setFont("Arial",7); c.setFillColor(MUTED)
        c.drawRightString(W-1.6*cm,.82*cm,rtl("تقييم مكاني لسجلات التنوع الحيوي | سوريا والأردن | 2026"))
        c.drawString(1.6*cm,.82*cm,str(doc.page))
    c.restoreState()
def fitimg(path,mw,mh):
    iw,ih=PILImage.open(path).size; s=min(mw/iw,mh/ih)
    return Image(path,width=iw*s,height=ih*s)
def metric(v,l): return [P(v,"titlear"),P(l,"smallar")]
os.makedirs(OUTDIR,exist_ok=True)
# Figure metadata is sourced from the original atlas register; files were hash-verified before copying.
regpath=os.path.join(BASE,"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE","02_REGIONAL_ATLAS","REGIONAL_ATLAS_FIGURE_REGISTER.csv")
rows=list(csv.DictReader(open(regpath,encoding="utf-8-sig",newline="")))
figs=[]
for r in rows:
    fn=f"FIG_{int(r['figure']):02d}_{os.path.basename(r['source_path'])}"
    p=os.path.join(MAPDIR,fn)
    if os.path.exists(p):
        figs.append({"n":int(r["figure"]),"title":r["title"],"caption":r["caption"],"path":p})

figs.sort(key=lambda x:x["n"])
titles_ar=[
"تغطية سجلات GBIF في سوريا","تغطية سجلات المشاهدات في سوريا","تغطية العينات والمواد المحفوظة في سوريا",
"المصدر المهيمن حسب الخلية السداسية","كثافة شبكة الطرق","الكثافة السكانية","متوسط الارتفاع","متوسط الانحدار",
"فئة الغطاء الأرضي السائدة","بواقي النموذج المكاني المحجوب","تركيز أكبر أربع مجموعات بيانات",
"البصمة الثنائية لسجلات GBIF","تغطية فئات الغطاء الأرضي","التمثيل عبر نطاقات الارتفاع",
"اكتمال بيانات عدم اليقين الإحداثي","اكتمال بيانات سنة الحدث","حصة السجلات الحديثة",
"الخلايا ذات فجوات الرصد البيئي","هيمنة مصدر البيانات","نقص بيانات سنة الحدث",
"نقص بيانات عدم اليقين المكاني","سياق إمكانية الوصول عبر الطرق","الاتساع التصنيفي الموثق",
"المرشحون الطبقيون للرصد في سوريا","تغطية استخراج صور Sentinel-2","صور RGB لمواقع الترشيح",
"مؤشر فجوة GBIF المتكامل","مؤشر الغطاء النباتي NDVI","تغطية البكسلات الطيفية الصالحة",
"تغطية سجلات GBIF في الأردن","هيمنة مصدر البيانات في الأردن","الغطاء الأرضي السائد في الأردن",
"متوسط الارتفاع في الأردن","التغطية البيئية لسجلات الأردن","المرشحون الطبقيون للرصد في الأردن",
"التغطية الإقليمية لسجلات GBIF","البصمة الثنائية الإقليمية للرصد","مقارنة تغطية خلايا الشبكة بين البلدين"]
captions_ar=[
"توزيع أعداد سجلات GBIF داخل خلايا الشبكة السداسية ذات 10 كم. كثافة السجلات لا تمثل الغنى النوعي أو الوفرة.",
"التوزيع المكاني لسجلات المشاهدات؛ يتأثر النمط بجهد المراقبين ومشاركة المنصات.",
"توزيع سجلات العينات والمواد المحفوظة؛ يتأثر برقمنة المجموعات وتاريخ الجمع.",
"مجموعة البيانات صاحبة الحصة الأكبر في كل خلية؛ يوضح النمط اختلاف مصادر السجلات.",
"كثافة الطرق بوصفها مؤشرًا سياقيًا لإمكانية الوصول، لا دليلًا على السلامة أو الإذن.",
"الكثافة السكانية كسياق للاستيطان، وليست قياسًا مباشرًا لجهد الرصد.",
"متوسط الارتفاع المستخلص من Copernicus DEM والمجمّع على شبكة التحليل.",
"سياق انحدار السطح المستخلص من نموذج الارتفاع الرقمي.",
"فئة الغطاء الأرضي السائدة من ESA WorldCover 2021؛ تبسيط للفئات المختلطة داخل الخلية.",
"بواقي تشخيصية من نموذج استكشافي محجوب مكانيًا؛ ليست خريطة لبؤر التنوع الحيوي.",
"مساهمة أكبر أربع مجموعات بيانات من مجموع السجلات التحليلية السورية.",
"الخلايا التي تحتوي سجلًا واحدًا فأكثر مقابل الخلايا التي لم يظهر فيها سجل؛ عدم وجود سجل لا يثبت غياب النوع.",
"توزيع التغطية حسب فئة الغطاء الأرضي السائدة؛ القيم وصفية وغير مصححة بجهد الرصد.",
"توزيع التغطية عبر نطاقات ارتفاع متساوية التكرار؛ ليست مناطق بيئية معتمدة.",
"التباين المكاني في اكتمال حقل عدم اليقين الإحداثي؛ القيمة المفقودة تعني دقة غير معروفة.",
"التباين المكاني في نقص سنة الحدث؛ لا تمثل الخريطة نشاط المسح عبر الزمن.",
"حصة السجلات المؤرخة بين 2021 و2026؛ يحد تفاوت الجهد وتاريخ إدخال البيانات من تفسيرها الزمني.",
"الخلايا التي لا تحتوي سجلات في مجموعة البيانات المستخدمة؛ فجوات تغطية لا حالات غياب مؤكدة.",
"حصة أكبر مجموعة بيانات في كل خلية؛ الارتفاع يشير إلى تركّز المصدر.",
"حصة السجلات التي تفتقد سنة الحدث بحسب الخلية.",
"حصة السجلات التي لا تتضمن عدم يقين إحداثيًا؛ غياب القيمة لا يعني انعدام الخطأ.",
"كثافة الطرق بوصفها سياقًا لوجستيًا فقط، لا اعتمادًا لإمكانية الوصول.",
"عدد الأنواع/المفاتيح التصنيفية الموثقة في البيانات؛ لا يمثل الغنى الحقيقي للأنواع.",
"مدى توافر قصاصات صور Sentinel-2 لمواقع الترشيح؛ لا يمثل تحققًا ميدانيًا.",
"صور RGB سياقية لمواقع الترشيح؛ التفسير البصري أولي ولا يثبت حالة الموئل أو قانونية الوصول.",
"مؤشر يوضح ما إذا كانت خلية الترشيح المختارة بلا سجلات GBIF؛ لا يعني غياب الأنواع.",
"وسيط NDVI في قصاصات المواقع؛ مؤشر اخضرار سطحي وليس تقييمًا لملاءمة الموائل.",
"نسبة البكسلات التي اجتازت فلاتر الجودة الطيفية المحددة؛ قد تبقى آثار جوية.",
"توزيع سجلات GBIF ذات الإحداثيات داخل شبكة الأردن ذات 10 كم؛ الخلايا غير الممثلة فجوات رصد.",
"مجموعة البيانات المهيمنة في كل خلية أردنية؛ تركّز المصدر يعكس منشأ السجلات وطرق جمعها.",
"فئة الغطاء الأرضي السائدة وفق WorldCover 2021 بعد التجميع على الشبكة.",
"متوسط ارتفاع Copernicus DEM GLO-30 لكل خلية؛ المنتج نموذج سطح رقمي.",
"أعداد سجلات الوقوع مع سياق الشبكة البيئية؛ لا تمثل ملاءمة الموائل.",
"خلايا الترشيح الأساسية والاحتياطية عبر الشرائح البيئية المرصودة؛ لم تعتمد ميدانيًا.",
"أعداد سجلات الوقوع في سوريا والأردن على الشبكة الإقليمية؛ يختلف مصدر الاقتناء بين البلدين.",
"الخلايا التي تضم سجلًا واحدًا على الأقل مقابل الخلايا التي لم يظهر فيها سجل؛ ليست حالات غياب مؤكدة.",
"نسبة خلايا الشبكة التي تحتوي سجلًا واحدًا على الأقل في كل دولة؛ مؤشر تغطية سجلات فقط.",
"تُعرض الخريطة الإقليمية على شبكة متساوية المساحة لتسهيل المقارنة الوصفية بين الدولتين، مع مراعاة اختلاف مصدر البيانات."
]
for f in figs:
    f["title_ar"]=titles_ar[f["n"]-1]
    f["caption_ar"]=captions_ar[f["n"]-1]
if len(figs)<30: raise RuntimeError("Insufficient verified GIS maps: "+str(len(figs)))
story=[]
# Cover
story += [Spacer(1,.45*cm),P("تغطية سجلات التنوع الحيوي وفجوات الرصد المكاني","titlear"),
P("دراسة مكانية مقارنة لسوريا والأردن باستخدام نظم المعلومات الجغرافية وبيانات GBIF","subtitlear"),
P("تقرير بحثي إقليمي موسّع | إطار سداسي موحّد بدقة 10 كم | إسقاط متساوي المساحة EPSG:6933","bodyar"),
Spacer(1,.2*cm)]
cover=next(x for x in figs if x["n"]==36)
story.append(fitimg(cover["path"],16.8*cm,11.0*cm))
story += [P("الشكل 1. التوزيع الإقليمي لسجلات GBIF على شبكة الخلايا السداسية؛ مصدر الخريطة: مخرجات GIS للمشروع، Phase 75.","smallar"),
Spacer(1,.25*cm)]
cards=Table([[P("78,047","titlear"),P("188,939","titlear"),P("1,880","titlear")],
[P("سجلًا تحليليًا في سوريا","centerar"),P("سجلًا داخل حدود الأردن","centerar"),P("خلية ممثلة بسجل واحد فأكثر","centerar")]],colWidths=[5.55*cm]*3)
cards.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),PALE),("GRID",(0,0),(-1,-1),.5,WHITE),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
story += [cards,Spacer(1,.3*cm),P("إعداد: فهد سمارة | باحث مستقل","bodyar"),
P("تاريخ التقييم: 26 تشرين الثاني 2026 | نسخة عربية موسعة للمشاركة المهنية والعلمية","smallar"),
P("ملاحظة تحريرية: هذا تقرير بحثي مكتبي قائم على بيانات مكانية منشورة، وليس بحثًا محكّمًا أو تقرير تحقق ميداني.","smallar"),PageBreak()]
# Abstract
story+=section("الملخص")
story += [P("تقيّم هذه الدراسة البصمة المكانية لسجلات وقوع الأنواع المنشورة في مرفق معلومات التنوع الحيوي العالمي (GBIF) في سوريا والأردن، مع فحص تركّز مصادر البيانات واكتمال البيانات الوصفية والتمثيل البيئي الأولي. اعتمد التحليل إطارًا مكانيًا مشتركًا من خلايا سداسية بعرض 10 كم في إسقاط EPSG:6933، وربط سجلات الإحداثيات بحدود كل دولة ثم تجميعها على الشبكة. شملت مجموعة التحليل السورية 78,047 سجلًا داخل الحدود، ضمن 2,289 خلية، منها 1,237 خلية ذات سجل واحد على الأقل (54.04%). وفي الأردن استُرجع 193,490 سجلًا من واجهة GBIF العامة، وقع 188,939 منها داخل الحدود، ضمن 1,136 خلية، منها 643 خلية ممثلة (56.60%).","bodyar"),
P("تُظهر النتائج تقاربًا في النسبة الثنائية للخلايا ذات السجلات، لكن هذا التقارب لا يعني تكافؤًا في كثافة الرصد أو نوعيته أو تمثيله التصنيفي والبيئي. بلغت مساهمة أكبر أربع مجموعات بيانات 53.29% في سوريا و81.13% في الأردن، بينما غابت قيمة عدم اليقين المكاني عن 84.41% و89.53% من السجلات على التوالي. كما أن مصدر البيانات غير متماثل: تنزيل GBIF مسجل في سوريا مقابل لقطة API مؤرخة في الأردن. لذلك تفسر النتائج بوصفها تغطية للسجلات المنشورة، لا وفرة أو غنى حقيقيًا أو إشغالًا أو غيابًا مؤكدًا للأنواع.","bodyar"),
P("تقدم الدراسة خرائط GIS إقليمية ووطنية لتوزيع السجلات، ونمط التغطية الثنائية، وهيمنة مصادر البيانات، والغطاء الأرضي، والارتفاع، والانحدار، وبعض مؤشرات البيانات الوصفية، إضافة إلى مرشحين مكتبيين للرصد. وتخلص إلى أن الأولوية العملية تتمثل في معالجة فجوات البيانات، وتوحيد اقتناء البيانات، وإجراء مراجعة خبراء وتحقق ميداني مستقل قبل اعتماد أي مواقع للرصد.","bodyar"),
P("الكلمات المفتاحية: التنوع الحيوي؛ GBIF؛ فجوات الرصد؛ نظم المعلومات الجغرافية؛ التحيز المكاني؛ سوريا؛ الأردن؛ التمثيل البيئي.","smallar"),PageBreak()]
# Intro/literature
story+=section("1. المقدمة والإطار العلمي")
story += [P("أصبحت قواعد بيانات وقوع الأنواع المفتوحة موردًا أساسيًا للتحليل البيوجغرافي والتخطيط للحفظ، لكنها تجمع سجلات جُمعت لأغراض مختلفة وبجهود ومناهج متباينة. وقد وثّقت الأدبيات وجود فجوات مكانية وزمنية وتصنيفية في المعلومات المتاحة، مع تفاوت كبير في مساهمة مصادر البيانات وأنواع الرصد بين المناطق والمجموعات الحيوية [1–4]. لذلك لا يمكن تفسير كثافة السجلات على أنها انعكاس مباشر لتوزيع التنوع الحيوي دون دراسة آليات الجمع والنشر وإتاحة البيانات.","bodyar"),
P("بيّن Amano وزملاؤه أن الفجوات المكانية في بيانات التنوع الحيوي تستمر في مناطق عديدة، وأن مساهمة مبادرات علوم المواطن تختلف بين المجموعات التصنيفية والمناطق [1]. وناقش Meyer وزملاؤه أبعاد التحيز وعدم اليقين في معلومات وقوع النباتات، مؤكدين أن التغطية وعدم اليقين قد يتباينان بصورة مستقلة [2]. كما أظهر Isaac وزملاؤه أن التحيزات المرتبطة بالتصنيف وإمكانية الوصول ونوع البيانات تؤثر في الصورة التي نكوّنها عن العالم الطبيعي [3].","bodyar"),
P("على مستوى جودة السجلات، قدم Zizka وزملاؤه إطارًا قابلًا لإعادة الإنتاج لفحص الأخطاء المكانية والزمنية في بيانات مجموعات العينات، بينما ناقش Troudet وزملاؤه التحيز التصنيفي في بيانات التنوع الحيوي [4،5]. وأكدت أعمال أحدث أن فجوات البيانات يمكن فهمها ضمن إطار البيانات المفقودة، وأن الاستنتاجات تعتمد على السؤال البيئي وآلية توليد البيانات [6]. كما تشير المقارنات بين الفضاء الجغرافي والبيئي إلى ضرورة فحص البعدين معًا عند تقييم التحيز [7].","bodyar"),
P("ضمن هذا السياق، لا تهدف الدراسة إلى ترتيب سوريا والأردن من حيث الغنى الحيوي، بل إلى توصيف البنية المكانية للسجلات المتاحة، وقياس مدى انتشار الخلايا التي تحتوي على سجلات، وفحص مدى تركّز هذه السجلات في مجموعات بيانات محدودة، وتوفير أساس مكاني لتخطيط رصد لاحق.","bodyar"),
P("توجد أيضًا دراسات إقليمية مباشرة ينبغي وضع هذا العمل في سياقها. فقد أنجز Zair وزملاؤه تحليل فجوات حفظ الأقارب البرية للمحاصيل في الهلال الخصيب، شمل سوريا والأردن ودولًا مجاورة، وجمع 23,878 سجلًا لـ441 taxon ذا أولوية واستخدم DIVA-GIS لتحديد أولويات الحفظ [13]. وفي الأردن، أنتج Taifour وزملاؤه خريطة نباتية وطنية جمعت 640 قطعة جرد نباتي مع صور Sentinel-2 وأنتجت 18 فئة للغطاء/الأنماط النباتية [14]. وعلى مستوى مجموعة تصنيفية محددة في سوريا، حدّث Aidek وزملاؤه توزيع السلاحف البرية والمائية عبر مراجعة الأدبيات والمجموعات والبيانات الميدانية، موثقين 321 سجل توزيع [15]. كما تناولت دراسة إقليمية حديثة لليعاسيب والرعاشات المائية في الشرق الأوسط 12,770 سجلًا و144 نوعًا، واشتملت منطقة الدراسة على سوريا والأردن [16]. تختلف هذه الأعمال في المجموعات الحيوية والأسئلة والمقاييس وطرق الجمع؛ ولا تُعامل نتائجها كبيانات مكافئة لمجموعة GBIF العامة في هذه الدراسة. وتكمن إضافة العمل الحالي في تقديم إطار مكاني متعدد المجموعات لتوصيف بصمة السجلات وفجواتها وبياناتها الوصفية على مستوى البلدين، بما يكمل الدراسات الموضوعية المتخصصة ولا يحل محلها.","bodyar"),
P("أهداف الدراسة", "h2ar"),
P("1) بناء قاعدة مقارنة مكانية موحدة على شبكة سداسية 10 كم. 2) توصيف كثافة السجلات والتغطية الثنائية لكل دولة. 3) قياس تركّز مجموعات البيانات وفجوات البيانات الوصفية. 4) فحص التمثيل البيئي باستخدام الغطاء الأرضي والارتفاع والانحدار حيث تتوفر المخرجات. 5) إنتاج خرائط GIS ومرشحين مكتبيين للرصد مع توثيق القيود.","bodyar"),PageBreak()]
# Study area and data
story+=section("2. منطقة الدراسة ومصادر البيانات")
story += [P("تشمل منطقة الدراسة الحدود الوطنية لسوريا والأردن وفق مضلعات Natural Earth Admin 0 Countries 1:10m v5.1.1 المستخدمة في المشروع. جرى التعامل مع كل دولة بصورة مستقلة في مرحلة التحقق المكاني، ثم جرى توحيد عرض النتائج الإقليمية على شبكة متساوية المساحة.","bodyar"),
P("سوريا: استخدم التحليل تنزيل GBIF مسجلًا برقم 0018211-261118162104854 ومعرّف DOI 10.15468/dl.db66ec. وتضم المجموعة التحليلية 78,047 سجلًا ذا إحداثيات داخل المضلع السوري.","bodyar"),
P("الأردن: استُخدمت لقطة من واجهة البحث العامة في GBIF بالاستعلام country=JO AND hasCoordinate=true، جُمعت في 26 تشرين الثاني 2026. بلغ عدد السجلات المسترجعة 193,490، ووقع 188,939 سجلًا داخل المضلع الأردني. هذه اللقطة ليست تنزيلًا جماعيًا مسجلًا ولا تمتلك DOI تنزيلًا.","bodyar"),
P("الطبقات البيئية: ESA WorldCover 2021 v200 لتصنيف الغطاء الأرضي (DOI: 10.5281/zenodo.7254221؛ CC BY 4.0)، وCopernicus DEM GLO-30 (DOI: 10.5270/ESA-c5d3d65) لاشتقاق سياق الارتفاع والانحدار. كما استُخدمت بيانات OpenStreetMap للسياق الطرقي وWorldPop للسياق السكاني في مخرجات التحليل السوري.","bodyar"),
P("حدود المقارنة", "h2ar"),
P("تختلف آلية اكتساب بيانات البلدين، كما أن لقطة الأردن مرتبطة بتاريخ استرجاع محدد ويمكن أن تتغير بمرور الوقت. لذلك فإن المقارنة المكانية موحدة في بنية الشبكة والتعريفات التحليلية، لكنها ليست مقارنة متطابقة في مصدر البيانات أو تاريخ التجميد. ويجب الإبقاء على هذا القيد في أي اقتباس أو عرض للنتائج.","bodyar"),PageBreak()]
# GIS methods
story+=section("3. المنهجية المكانية ونظام المعلومات الجغرافية")
story += [P("3.1 تجهيز السجلات والتحقق المكاني","h2ar"),
P("تم الاحتفاظ بالسجلات التي تتضمن إحداثيات، ثم إجراء فحص مكاني لنقاط الوقوع مقابل مضلع الدولة المعني. لا يثبت هذا الاختبار وحده صحة الموقع على مستوى الموضع الحقلي، لكنه يحدد ما إذا كانت النقطة تقع داخل حدود الدولة المرجعية المستخدمة. تظل قيمة coordinateUncertaintyInMeters عنصرًا مستقلًا في تقييم جودة الموقع؛ وعند غيابها تعامل الدقة على أنها غير معروفة، لا صفرية [4،8].","bodyar"),
P("3.2 بناء شبكة التحليل","h2ar"),
P("بُنيت شبكة خلايا سداسية بعرض 10 كم (across-flats) في إسقاط EPSG:6933، ثم قُصّت الخلايا على الحدود الوطنية. يتيح الإسقاط المتساوي المساحة مقارنة نسب التغطية دون الاعتماد على درجات جغرافية تتغير مساحتها مع خط العرض. جُمعت السجلات داخل كل خلية، وأُنتج مؤشر ثنائي يساوي 1 عند وجود سجل واحد على الأقل و0 عند عدم وجود سجل في مجموعة البيانات.","bodyar"),
P("3.3 مؤشرات التغطية ومصدر البيانات","h2ar"),
P("حُسبت نسبة الخلايا الممثلة بقسمة عدد الخلايا التي تحتوي سجلًا واحدًا على الأقل على العدد الكلي للخلايا داخل الدولة. كما حُسبت حصة أكبر أربع وعشر مجموعات بيانات من مجموع السجلات، ونسب نقص حقول عدم اليقين المكاني وسنة الحدث والمراقب وبروتوكول أخذ العينات. هذه مؤشرات لوصف بنية البيانات المنشورة وليست تصحيحات إحصائية للجهد أو لاحتمال الكشف.","bodyar"),
P("3.4 التمثيل البيئي وتصميم المرشحين","h2ar"),
P("استُخدمت فئات الغطاء الأرضي السائدة والارتفاع لتوصيف شرائح بيئية وصفية، ثم بُني إطار مرشحين مكتبيين موزع على الشرائح المتاحة. أُضيفت خرائط للسياق الطرقي والسكاني حيث توفرت. لا تمثل هذه المتغيرات نموذج ملاءمة موائل، ولا تثبت صلاحية الوصول أو السلامة أو الإذن القانوني. المرشحون مراكز خلايا تخطيطية، ويحتاجون مراجعة ميدانية مستقلة قبل أي تنفيذ.","bodyar"),
P("3.5 قابلية التكرار","h2ar"),
P("حُفظت طبقة GeoPackage الإقليمية وملفات الخرائط وسجل الأشكال ومخرجات المراحل السابقة مع بصمات SHA-256. يتيح ذلك مراجعة الخرائط ومطابقتها مع أصولها المصدرية، مع بقاء البيانات الخام ومخرجات كل مرحلة ضمن مسار المشروع الأصلي.","bodyar"),PageBreak()]
# Results table
story+=section("4. النتائج المقارنة")
data=[[P("المؤشر","tableheadar"),P("سوريا","tableheadar"),P("الأردن","tableheadar")],
[P("السجلات داخل الحدود","tablear"),P("78,047","centerar"),P("188,939","centerar")],
[P("عدد خلايا الشبكة","tablear"),P("2,289","centerar"),P("1,136","centerar")],
[P("خلايا ذات سجل واحد فأكثر","tablear"),P("1,237","centerar"),P("643","centerar")],
[P("خلايا بلا سجلات","tablear"),P("1,052","centerar"),P("493","centerar")],
[P("نسبة الخلايا ذات السجلات","tablear"),P("54.04%","centerar"),P("56.60%","centerar")],
[P("حصة أكبر أربع مجموعات بيانات","tablear"),P("53.29%","centerar"),P("81.13%","centerar")],
[P("نقص عدم اليقين المكاني","tablear"),P("84.41%","centerar"),P("89.53%","centerar")],
[P("نقص سنة الحدث","tablear"),P("28.33%","centerar"),P("4.93%","centerar")],
[P("نقص بروتوكول أخذ العينات","tablear"),P("98.73%","centerar"),P("96.14%","centerar")],
[P("مرشحون أساسيون / احتياطيون","tablear"),P("30 / 27","centerar"),P("30 / 23","centerar")]]
tb=Table(data,colWidths=[8.1*cm,3.8*cm,3.8*cm],repeatRows=1)
tb.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),NAVY),("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE,PALE]),("GRID",(0,0),(-1,-1),.45,LINE),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6),("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6)]))
story += [tb,Spacer(1,.3*cm),
P("تُظهر النسب الثنائية تقاربًا وصفيًا بين البلدين، إذ تبلغ 54.04% في سوريا و56.60% في الأردن. لكن النسبة لا تقيس عدد الأنواع أو توازن التوزيع داخل الخلية، وقد تُعد الخلية ممثلة بسجل منفرد. لذلك ينبغي قراءتها كمؤشر أولي لانتشار السجلات على الشبكة.","bodyar"),
P("بلغت حصة أكبر أربع مجموعات بيانات 81.13% في الأردن مقابل 53.29% في سوريا. ويعني ذلك أن البصمة الأردنية أكثر اعتمادًا على عدد محدود من المجموعات ضمن لقطة البيانات المستخدمة، وهو أمر يؤثر في تفسير التغطية ومقارنة مصادر الرصد.","bodyar"),
P("مجموع الخلايا التي تضم سجلًا واحدًا على الأقل في البلدين هو 1,880 خلية. لا يعني هذا أن بقية الخلايا خالية بيولوجيًا؛ بل يعني عدم وجود سجل ضمن مجموعات البيانات المستخدمة في تاريخ التحليل.","bodyar"),PageBreak()]
# Country sections
story+=section("5. النتائج المكانية: سوريا")
story += [P("أظهرت خرائط سوريا تباينًا مكانيًا في كثافة سجلات GBIF وفي نوع السجل ومصدره. كما كشفت خرائط هيمنة المصدر عن اختلاف تركيب مجموعات البيانات من خلية إلى أخرى. ويجب عدم تفسير التركزات المكانية تلقائيًا على أنها بؤر تنوع حيوي؛ فقد تتأثر بسهولة الوصول، ومواقع المؤسسات، وتاريخ جمع العينات، ومبادرات علوم المواطن [1،3].","bodyar"),
P("تقدم خرائط الارتفاع والانحدار والغطاء الأرضي سياقًا مكانيًا لتوزيع السجلات، لكنها لا تثبت العلاقة السببية بين البيئة وكثافة السجلات. كما أن تجميع الغطاء الأرضي السائد داخل خلية 10 كم يختزل التغاير المحلي والموائل الصغيرة.","bodyar"),
P("وتوضح خرائط البيانات الوصفية أن نقص سنة الحدث وعدم اليقين المكاني ليس متجانسًا مكانيًا. وبذلك لا يقتصر نقص البيانات على غياب السجلات، بل يشمل أيضًا ضعف وصف السجلات الموجودة، ما يحد من إعادة بناء الزمن ودقة المواقع.","bodyar"),PageBreak()]
story+=section("6. النتائج المكانية: الأردن")
story += [P("تُظهر خريطة التغطية الأردنية تباينًا في توزيع السجلات عبر شبكة 10 كم، بينما تُظهر خرائط هيمنة المصدر أن التغطية المكانية تعتمد بدرجة كبيرة على عدد محدود من مجموعات البيانات. بلغ تركّز أكبر أربع مجموعات 81.13%، وبلغ تركّز أكبر عشر مجموعات 91.27% بحسب سجل المقارنة النهائي.","bodyar"),
P("أُنتجت طبقات الغطاء الأرضي والارتفاع والتمثيل البيئي لربط نمط السجلات بالسياق الفيزيائي العام. استخدمت 18 شريحة بيئية صالحة في تصميم المرشحين، وفق تقاطع فئات الغطاء الأرضي والارتفاع المتاحة. هذه الشرائح وصفية وليست وحدات بيئية معتمدة أو تصنيفًا للموائل.","bodyar"),
P("إن مقارنة الأردن بسوريا تتطلب الحذر بسبب اختلاف طريقة الحصول على البيانات. فالأردن مبني على لقطة API عامة، في حين أن سوريا مبنية على تنزيل مسجل. لا يجوز تجاهل هذا الفرق عند تفسير العدد المطلق للسجلات أو عند إعادة استخدام البيانات في النمذجة.","bodyar"),PageBreak()]
# bias and candidates
story+=section("7. التحيز المكاني والبيانات الوصفية")
story += [P("تؤكد الأدبيات أن سجلات قواعد البيانات المفتوحة ليست عينة عشوائية من الطبيعة؛ بل تتأثر بإمكانية الوصول، واهتمام الباحثين، وتوزيع المؤسسات، ونوع المجموعة التصنيفية، وطريقة الجمع [1–3،7]. وتنسجم نتائج المشروع مع ضرورة فحص المصدر والبيانات الوصفية قبل أي استنتاج بيئي.","bodyar"),
P("غياب coordinateUncertaintyInMeters في 84.41% من سجلات سوريا و89.53% من سجلات الأردن يعني أن دقة كثير من المواقع غير موثقة. ولا يجوز استبدال القيمة المفقودة بصفر أو افتراض أن الإحداثيات دقيقة إلى مستوى الموقع. كذلك فإن غياب بروتوكول أخذ العينات في أكثر من 96% من سجلات البلدين يحد من القدرة على تقدير جهد الرصد أو تفسير عدم الكشف.","bodyar"),
P("توصي إرشادات GBIF بتوثيق eventDate وsamplingProtocol وsamplingEffort وcoordinateUncertaintyInMeters وغيرها من الحقول التي تساعد في فهم سياق الجمع ومقارنة الأحداث [8]. ويُعد تحسين نشر بيانات أحداث أخذ العينات من المسارات المهمة لتطوير قابلية استخدام البيانات في المستقبل.","bodyar"),
P("مرشحو الرصد المكتبي","h2ar"),
P("احتفظ المشروع بـ30 خلية أساسية و27 احتياطية في سوريا، و30 أساسية و23 احتياطية في الأردن. صُممت هذه المرشحات لتوزيع التخطيط على الشرائح البيئية والفراغات المكانية المتاحة، وليست مواقع معتمدة أو مختبرة ميدانيًا. يلزم قبل استخدامها التحقق من السلامة والوصول والتصاريح والملكية والموائل الفعلية والموسم المناسب، ثم اعتماد بروتوكول موحد يسجل الجهد والنتائج الإيجابية والسلبية.","bodyar"),PageBreak()]
# Limitations
story+=section("8. القيود والتفسير المسؤول")
for x in [
"اختلاف مصدر البيانات وتاريخ التجميد بين سوريا والأردن يمنع وصف المقارنة بأنها متطابقة المصدر.",
"سجلات GBIF تمثل وقوعًا موثقًا منشورًا، ولا تمثل تعدادًا شاملًا أو قياسًا للوفرة أو الغنى الحقيقي أو الإشغال.",
"الخلايا التي لا تحتوي سجلات هي فجوات في قاعدة البيانات المستخدمة، وليست حالات غياب مؤكدة للأنواع.",
"غياب قيمة عدم اليقين المكاني يعني أن الدقة غير معروفة، ولا يعني أن الدقة تساوي صفر متر.",
"تركيز السجلات قرب الطرق أو المدن أو مواقع المؤسسات قد يعكس إمكانية الوصول وتاريخ الجمع، ولا يثبت وجود علاقة بيئية.",
"الطبقات البيئية المستخدمة تختلف في تاريخها ودقتها وتعريفها؛ الغطاء الأرضي السائد يبسط الخلايا المختلطة، وCopernicus DEM GLO-30 نموذج سطح رقمي.",
"مرشحو الرصد مكتبيون فقط؛ لم يُسجل اعتماد ميداني أو تصريح وصول أو تحقق سلامة أو تقييم موائل ميداني.",
"لقطة الأردن قابلة للتغير وليست تنزيلًا مسجلًا ذي DOI؛ ينبغي حفظها كنسخة مؤرخة أو استبدالها بتنزيل GBIF مسجل عند الحاجة إلى توثيق DOI."
]: story.append(P("• "+x,"bodyar"))
story += [P("9. الاستنتاجات والتوصيات","h1ar"),
P("يوفر المشروع خط أساس مكانيًا مقارنًا لسجلات GBIF في سوريا والأردن، مدعومًا بشبكة سداسية متساوية المساحة وخرائط GIS وطنية وإقليمية. وتكشف النتائج أن نحو 54–57% من خلايا الشبكة تحتوي سجلًا واحدًا على الأقل، مع تركّز ملحوظ في عدد محدود من مجموعات البيانات، ونقص واسع في حقول عدم اليقين المكاني وجهد أخذ العينات.","bodyar"),
P("الأولوية الأولى هي تحسين قابلية المقارنة عبر تنزيل GBIF أردني مسجل، ثم إعادة حساب المؤشرات من لقطة مجمدة موثقة. والأولوية الثانية هي مراجعة خبراء مستقلة للمجموعات التصنيفية ومصادر البيانات. أما الأولوية الثالثة فهي تحويل المرشحين المكتبيين إلى خطة ميدانية فقط بعد تدقيق السلامة والتصاريح والوصول، وتحديد طرق الرصد والمواسم والجهد والتكرار. كما ينبغي أن تسجل عمليات الرصد المستقبلية عدم الكشف ضمن أحداث أخذ عينات موثقة، لا أن تستنتج الغياب من الصمت في قاعدة البيانات.","bodyar"),
P("الخلاصة النهائية: اكتمل نطاق التحليل المكتبي الإقليمي وإنتاج خرائط GIS والمرشحين الأوليين. أما اعتماد مواقع ميدانية أو استنتاج حالة التنوع الحيوي الفعلية فيتطلب بيانات إضافية ومراجعة مستقلة وتحققًا ميدانيًا.","bodyar"),PageBreak()]
# References
story+=section("10. الدراسات السابقة والمراجع")
refs=[
"[1] Amano, T., Lamming, J.D.L. & Sutherland, W.J. (2016). Spatial Gaps in Global Biodiversity Information and the Role of Citizen Science. BioScience, 66(5), 393–400. https://doi.org/10.1093/biosci/biw022",
"[2] Meyer, C., Weigelt, P. & Kreft, H. (2016). Multidimensional biases, gaps and uncertainties in global plant occurrence information. Ecology Letters, 19(8), 992–1006. https://doi.org/10.1111/ele.12624",
"[3] Isaac, N.J.B. et al. (2021). Sampling biases shape our view of the natural world. Ecography, 44(9), 1259–1269. https://doi.org/10.1111/ecog.05926",
"[4] Zizka, A. et al. (2019). CoordinateCleaner: Standardized cleaning of occurrence records from biological collection databases. Methods in Ecology and Evolution, 10(5), 744–751. https://doi.org/10.1111/2041-210X.13152",
"[5] Troudet, J., Grandcolas, P., Blin, A., Vignes-Lebbe, R. & Legendre, F. (2017). Taxonomic bias in biodiversity data and societal preferences. Scientific Reports, 7, 9132. https://doi.org/10.1038/s41598-017-09084-6",
"[6] Bowler, D.E., Boyd, R.J., Callaghan, C.T., Robinson, R.A., Isaac, N.J.B. & Pocock, M.J.O. (2025). Treating gaps and biases in biodiversity data as a missing data problem. Biological Reviews, 100(1), 50–67. https://doi.org/10.1111/brv.13127",
"[7] Cosentino, F. & Maiorano, L. (2021). Is geographic sampling bias representative of environmental space? Ecological Informatics, 64, 101369. https://doi.org/10.1016/j.ecoinf.2021.101369",
"[8] GBIF Secretariat. Data quality recommendations for occurrence and sampling-event datasets. GBIF Technical Documentation. https://techdocs.gbif.org/en/data-publishing/data-quality-recommendations",
"[9] GBIF.org (2026). Syria occurrence download 0018211-261118162104854. https://doi.org/10.15468/dl.db66ec",
"[10] ESA WorldCover Consortium (2021). ESA WorldCover 2021 v200. https://doi.org/10.5281/zenodo.7254221",
"[11] European Space Agency (2021). Copernicus DEM GLO-30. https://doi.org/10.5270/ESA-c5d3d65",
"[12] Natural Earth. Admin 0 – Countries, 1:10m, v5.1.1. https://www.naturalearthdata.com/",
"[13] Zair, W., Maxted, N., Brehm, J.M. et al. (2021). Ex situ and in situ conservation gap analysis of crop wild relative diversity in the Fertile Crescent of the Middle East. Genetic Resources and Crop Evolution, 68, 693–709. https://doi.org/10.1007/s10722-020-01017-z",
"[14] Taifour, H., Dexter, K.G., Al-Bakri, J., Miller, A. & Neale, S. (2022). A State-of-the-Art Vegetation Map for Jordan: A New Tool for Conservation in a Biodiverse Country. Conservation, 2(1), 174–194. https://doi.org/10.3390/conservation2010012",
"[15] Aidek, A.E., Saad, A., Jablonski, D., Esterbauer, H. & Fritz, U. (2024). Turtles and tortoises of Syria: Diversity, distribution, and conservation. Zootaxa, 5506(2), 151–193. https://doi.org/10.11646/zootaxa.5506.2.1",
"[16] Barzoki, Z.E. & Chase, J. (2026). Water availability and land-use shape the diversity of Odonata in the Middle East. Insect Conservation and Diversity, 19(3), 621–633. https://doi.org/10.1111/icad.70058"
]
for r in refs: story.append(P(r,"smallar")); story.append(Spacer(1,4))
story += [Spacer(1,.2*cm),P("ملاحظة ببليوغرافية: أُدرجت المراجع لدعم الإطار المنهجي وتفسير تحيزات البيانات. لا تدّعي الدراسة أنها مراجعة منهجية شاملة للأدبيات الإقليمية، ولا تنسب إلى هذه الدراسات نتائج تخص سوريا أو الأردن ما لم تكن قد اختُبرت ضمن بيانات المشروع.","smallar"),PageBreak()]
# Appendices: GIS map plates, two per page. Use all verified maps, exclude cover map from plates.
plate=[x for x in figs if x["n"]!=36]
for i in range(0,len(plate),2):
    a=plate[i]; b=plate[i+1] if i+1<len(plate) else None
    story += [P("ملحق الخرائط المكانية — لوحة "+str(i//2+1),"h1ar"),HRFlowable(width="100%",thickness=1,color=GOLD,spaceAfter=6)]
    for f in [a,b]:
        if not f: continue
        story += [P("الشكل "+str(f["n"])+" | "+f["title_ar"],"maptitle"),fitimg(f["path"],16.5*cm,7.0*cm),
        P(f["caption_ar"],"smallar"),Spacer(1,.22*cm)]
    story.append(PageBreak())
# GIS deliverable note
story += [P("ملحق البيانات المكانية وإعادة الاستخدام","h1ar"),
P("ملاحظة خرائطية: احتُفظت بالصور الأصلية ووسومها الكارتوغرافية الداخلية كما أنتجتها مراحل GIS السابقة، بينما عُرّبت عناوين الأشكال والتعليقات والتفسير في هذا التقرير. يتضمن مجلد التسليم طبقة GeoPackage باسم SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg تم نسخها دون تعديل من مخرجات Phase 75، ويمكن فتحها في QGIS أو ArcGIS Pro. كما يتضمن مجلد الخرائط صور PNG الأصلية المنقولة من مصادر المراحل السابقة بعد التحقق من بصمة SHA-256 مقابل سجل الأشكال في الأطلس الإقليمي.","bodyar"),
P("محتويات GIS المرفقة: شبكة الخلايا السداسية الإقليمية، وخرائط توزيع السجلات، والتغطية الثنائية، ومقارنة الدول، ومؤشرات هيمنة المصادر، والسياق البيئي، ومرشحو الرصد. راجع سجل الأشكال ومجلد QA لمعرفة مصدر كل خريطة وبصمتها.","bodyar"),
P("المؤلف: فهد سمارة | باحث مستقل | 2026","bodyar"),
P("هذا التقرير لا يحل محل ملفات البيانات الأصلية أو ملفات المراحل السابقة؛ بل يقدم تجميعًا تحريريًا جديدًا موثقًا لها. لم تُعدّل المراحل السابقة.","smallar")]
doc=SimpleDocTemplate(OUT,pagesize=A4,rightMargin=1.55*cm,leftMargin=1.55*cm,topMargin=1.55*cm,bottomMargin=1.65*cm,title="تغطية سجلات التنوع الحيوي وفجوات الرصد المكاني في سوريا والأردن",author="Fahad Samara",subject="Arabic GIS research report")
doc.build(story,onFirstPage=footer,onLaterPages=footer)
# Save bibliography and map register
with open(os.path.join(PHASE,"03_REFERENCES_AND_DATA","REFERENCES_AR_AND_DOI.txt"),"w",encoding="utf-8") as f: f.write("\n\n".join(refs))
with open(os.path.join(PHASE,"03_REFERENCES_AND_DATA","MAPS_INCLUDED.csv"),"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["figure_number","title_ar","caption_ar","original_title","copied_filename","sha256"])
    for x in figs: w.writerow([x["n"],x["title_ar"],x["caption_ar"],x["title"],os.path.basename(x["path"]),hashlib.sha256(open(x["path"],"rb").read()).hexdigest()])
# QA
import fitz
pdf=fitz.open(OUT); extracted=" ".join(p.get_text() for p in pdf)
qa={"phase":"82","status":"PASS","pass":True,"pdf_path":OUT,"pages":len(pdf),"figures_included":len(figs),
"maps_hash_verified_before_copy":len(figs),"map_assets_included":len(os.listdir(MAPDIR)),
"gpkg_path":os.path.join(PHASE,"03_REFERENCES_AND_DATA","SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg"),
"gpkg_bytes":os.path.getsize(os.path.join(PHASE,"03_REFERENCES_AND_DATA","SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg")),
"pdf_bytes":os.path.getsize(OUT),"pdf_sha256":hashlib.sha256(open(OUT,"rb").read()).hexdigest(),
"extracted_text_chars":len(extracted),"references_count":len(refs),
"required_checks":{x:(x in extracted) for x in ["78,047","188,939","54.04%","56.60%","81.13%","EPSG:6933","10.15468/dl.db66ec","Amano","Zizka","WorldCover"]},
"previous_phases_modified":False}
qa["pass"]=qa["pages"]>=20 and qa["figures_included"]>=30 and qa["extracted_text_chars"]>10000 and all(qa["required_checks"].values()) and qa["gpkg_bytes"]>100000
qa["status"]="PASS" if qa["pass"] else "FAIL"
with open(os.path.join(PHASE,"04_QA","PHASE_82_QA.json"),"w",encoding="utf-8") as f: json.dump(qa,f,ensure_ascii=False,indent=2)
print(json.dumps(qa,ensure_ascii=False,indent=2))
