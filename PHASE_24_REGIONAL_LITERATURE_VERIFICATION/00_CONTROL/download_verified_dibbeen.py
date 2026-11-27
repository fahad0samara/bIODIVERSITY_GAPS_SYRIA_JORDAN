import requests,pathlib,hashlib,json
P=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_24_REGIONAL_LITERATURE_VERIFICATION")
url="https://vertebrate-zoology.arphahub.com/article/30972/download/pdf/"
out=P/"02_FULLTEXT_DISCOVERY"/"VERIFIED_OA"
out.mkdir(parents=True,exist_ok=True)
r=requests.get(url,timeout=45,headers={"User-Agent":"SyriaJordanBiodiversityPhase24/1.0","Accept":"application/pdf"})
print("HTTP",r.status_code,"type",r.headers.get("content-type"),"bytes",len(r.content))
if r.status_code==200 and r.content.startswith(b"%PDF"):
 f=out/"DAMHOUREYEH_ET_AL_2009_DIBBEEN_JORDAN_CC_BY_4.0.pdf"
 f.write_bytes(r.content)
 try:
  import fitz
  d=fitz.open(stream=r.content,filetype="pdf")
  text=" ".join(page.get_text() for page in d)
  (out/"DAMHOUREYEH_ET_AL_2009_DIBBEEN_JORDAN_EXTRACTED_TEXT.txt").write_text(text,encoding="utf-8")
  print("PAGES",len(d),"TEXT_CHARS",len(text),"HASH",hashlib.sha256(r.content).hexdigest())
  print(text[:2500])
 except Exception as e:print("PDF_TEXT_EXTRACTION_ERROR",e)
else:print(r.text[:500])
