import fitz
from PIL import Image
pdf=fitz.open(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_81_LINKEDIN_ARABIC_RESEARCH_BRIEF\01_PDF\SYRIA_JORDAN_BIODIVERSITY_RESEARCH_BRIEF_AR.pdf")
ims=[]
for i in range(1,len(pdf)):
    p=pdf[i].get_pixmap(matrix=fitz.Matrix(.55,.55),alpha=False)
    im=Image.frombytes("RGB",[p.width,p.height],p.samples)
    im.thumbnail((330,470))
    ims.append(im)
out=Image.new("RGB",(660,940),"white")
for j,im in enumerate(ims):
    out.paste(im,((j%2)*330,(j//2)*470))
out.save(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_81_LINKEDIN_ARABIC_RESEARCH_BRIEF\01_PDF\PAGES_QA_CONTACT.png")
print("contact sheet saved",len(ims))
