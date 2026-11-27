import fitz
from PIL import Image,ImageOps,ImageDraw
p=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_82_SCIENTIFIC_GIS_REPORT_AR\01_REPORT_PDF\SYRIA_JORDAN_BIODIVERSITY_GIS_RESEARCH_REPORT_AR.pdf"
d=fitz.open(p)
idx=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29]
thumbs=[]
for i in idx:
    pix=d[i].get_pixmap(matrix=fitz.Matrix(.34,.34),alpha=False)
    im=Image.frombytes("RGB",[pix.width,pix.height],pix.samples)
    im.thumbnail((190,270))
    canvas=Image.new("RGB",(200,290),"white")
    canvas.paste(im,((200-im.width)//2,12))
    ImageDraw.Draw(canvas).text((8,274),f"Page {i+1}",fill="black")
    thumbs.append(canvas)
out=Image.new("RGB",(1000,1740),"#dddddd")
for j,im in enumerate(thumbs): out.paste(im,((j%5)*200,(j//5)*290))
out.save(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_82_SCIENTIFIC_GIS_REPORT_AR\04_QA\PHASE82_CONTACT_SHEET.png")
print("pages",len(d),"contact sheet saved")
