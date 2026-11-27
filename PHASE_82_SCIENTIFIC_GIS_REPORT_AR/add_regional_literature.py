p=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_82_SCIENTIFIC_GIS_REPORT_AR\build_phase82_report.py"
s=open(p,encoding="utf-8").read()
needle='P("أهداف الدراسة", "h2ar"),'
insert='''P("توجد أيضًا دراسات إقليمية مباشرة ينبغي وضع هذا العمل في سياقها. فقد أنجز Zair وزملاؤه تحليل فجوات حفظ الأقارب البرية للمحاصيل في الهلال الخصيب، شمل سوريا والأردن ودولًا مجاورة، وجمع 23,878 سجلًا لـ441 taxon ذا أولوية واستخدم DIVA-GIS لتحديد أولويات الحفظ [13]. وفي الأردن، أنتج Taifour وزملاؤه خريطة نباتية وطنية جمعت 640 قطعة جرد نباتي مع صور Sentinel-2 وأنتجت 18 فئة للغطاء/الأنماط النباتية [14]. وعلى مستوى مجموعة تصنيفية محددة في سوريا، حدّث Aidek وزملاؤه توزيع السلاحف البرية والمائية عبر مراجعة الأدبيات والمجموعات والبيانات الميدانية، موثقين 321 سجل توزيع [15]. كما تناولت دراسة إقليمية حديثة لليعاسيب والرعاشات المائية في الشرق الأوسط 12,770 سجلًا و144 نوعًا، واشتملت منطقة الدراسة على سوريا والأردن [16]. تختلف هذه الأعمال في المجموعات الحيوية والأسئلة والمقاييس وطرق الجمع؛ ولا تُعامل نتائجها كبيانات مكافئة لمجموعة GBIF العامة في هذه الدراسة. وتكمن إضافة العمل الحالي في تقديم إطار مكاني متعدد المجموعات لتوصيف بصمة السجلات وفجواتها وبياناتها الوصفية على مستوى البلدين، بما يكمل الدراسات الموضوعية المتخصصة ولا يحل محلها.","bodyar"),
P("أهداف الدراسة", "h2ar"),'''
assert needle in s
s=s.replace(needle,insert,1)
needle2='"[12] Natural Earth. Admin 0 – Countries, 1:10m, v5.1.1. https://www.naturalearthdata.com/"'
insert2='''"[12] Natural Earth. Admin 0 – Countries, 1:10m, v5.1.1. https://www.naturalearthdata.com/",
"[13] Zair, W., Maxted, N., Brehm, J.M. et al. (2021). Ex situ and in situ conservation gap analysis of crop wild relative diversity in the Fertile Crescent of the Middle East. Genetic Resources and Crop Evolution, 68, 693–709. https://doi.org/10.1007/s10722-020-01017-z",
"[14] Taifour, H., Dexter, K.G., Al-Bakri, J., Miller, A. & Neale, S. (2022). A State-of-the-Art Vegetation Map for Jordan: A New Tool for Conservation in a Biodiverse Country. Conservation, 2(1), 174–194. https://doi.org/10.3390/conservation2010012",
"[15] Aidek, A.E., Saad, A., Jablonski, D., Esterbauer, H. & Fritz, U. (2024). Turtles and tortoises of Syria: Diversity, distribution, and conservation. Zootaxa, 5506(2), 151–193. https://doi.org/10.11646/zootaxa.5506.2.1",
"[16] Barzoki, Z.E. & Chase, J. (2026). Water availability and land-use shape the diversity of Odonata in the Middle East. Insect Conservation and Diversity, 19(3), 621–633. https://doi.org/10.1111/icad.70058"'''
assert needle2 in s
s=s.replace(needle2,insert2,1)
open(p,"w",encoding="utf-8").write(s)
print("Added four directly relevant regional studies and expanded bibliography to 16 references")
