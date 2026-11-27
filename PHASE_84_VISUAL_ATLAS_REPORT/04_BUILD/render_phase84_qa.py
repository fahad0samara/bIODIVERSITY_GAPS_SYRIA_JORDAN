import fitz,os
p=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_84_VISUAL_ATLAS_REPORT\01_REPORT_PDF\SYRIA_JORDAN_BIODIVERSITY_VISUAL_GIS_ATLAS_EN.pdf"
doc=fitz.open(p); out=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_84_VISUAL_ATLAS_REPORT\03_QA"
for i in [0,1,4,8,12]:
    doc[i].get_pixmap(matrix=fitz.Matrix(0.65,0.65),alpha=False).save(os.path.join(out,f"VISUAL_PAGE_{i+1:02d}.png"))
print("rendered",len(doc),"pages")
