p=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_82_SCIENTIFIC_GIS_REPORT_AR\build_phase82_report.py"
s=open(p,encoding="utf-8").read()
old='"نسبة خلايا الشبكة التي تحتوي سجلًا واحدًا على الأقل في كل دولة؛ مؤشر تغطية سجلات فقط."\n]'
new='"نسبة خلايا الشبكة التي تحتوي سجلًا واحدًا على الأقل في كل دولة؛ مؤشر تغطية سجلات فقط.",\n"تُعرض الخريطة الإقليمية على شبكة متساوية المساحة لتسهيل المقارنة الوصفية بين الدولتين، مع مراعاة اختلاف مصدر البيانات."\n]'
assert old in s
open(p,"w",encoding="utf-8").write(s.replace(old,new,1))
print("caption list completed",len(__import__("ast").parse(open(p,encoding="utf-8").read()).body))
