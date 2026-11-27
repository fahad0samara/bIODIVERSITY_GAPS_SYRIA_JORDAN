import fitz,os
p=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_83_ENGLISH_PUBLICATION_LINKEDIN\01_ENGLISH_REPORT\SYRIA_JORDAN_BIODIVERSITY_GIS_RESEARCH_REPORT_EN.pdf"
o=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_83_ENGLISH_PUBLICATION_LINKEDIN\05_QA"
d=fitz.open(p)
for n,name in [(0,"EN_COVER_QA.png"),(1,"EN_ABSTRACT_QA.png"),(10,"EN_MAP_PLATE_QA.png")]:
 d[n].get_pixmap(matrix=fitz.Matrix(1.0,1.0),alpha=False).save(os.path.join(o,name))
print("rendered visual QA pages",len(d))
