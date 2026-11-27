p=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_82_SCIENTIFIC_GIS_REPORT_AR\build_phase82_report.py"
s=open(p,encoding="utf-8").read()
old='P("الشكل "+str(f["n"])+" | "+f["title"],"maptitle")'
new='P("الشكل "+str(f["n"])+" | "+f["title_ar"],"maptitle")'
assert old in s
s=s.replace(old,new,1)
old2='w.writerow(["figure_number","title","caption","copied_filename","sha256"])'
new2='w.writerow(["figure_number","title_ar","caption_ar","original_title","copied_filename","sha256"])'
s=s.replace(old2,new2,1)
old3='for x in figs: w.writerow([x["n"],x["title"],x["caption"],os.path.basename(x["path"]),hashlib.sha256(open(x["path"],"rb").read()).hexdigest()])'
new3='for x in figs: w.writerow([x["n"],x["title_ar"],x["caption_ar"],x["title"],os.path.basename(x["path"]),hashlib.sha256(open(x["path"],"rb").read()).hexdigest()])'
s=s.replace(old3,new3,1)
open(p,"w",encoding="utf-8").write(s)
print("Arabic map titles and register fields set")
