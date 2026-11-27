import fitz,os
p=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_82_SCIENTIFIC_GIS_REPORT_AR\01_REPORT_PDF\SYRIA_JORDAN_BIODIVERSITY_GIS_RESEARCH_REPORT_AR.pdf"
out=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_82_SCIENTIFIC_GIS_REPORT_AR\04_QA"
d=fitz.open(p)
for n,name in [(0,"FINAL_COVER.png"),(11,"FINAL_MAP_PLATE.png"),(29,"FINAL_LAST_MAPS.png")]:
    d[n].get_pixmap(matrix=fitz.Matrix(1.0,1.0),alpha=False).save(os.path.join(out,name))
print("rendered final visual QA pages",len(d))
