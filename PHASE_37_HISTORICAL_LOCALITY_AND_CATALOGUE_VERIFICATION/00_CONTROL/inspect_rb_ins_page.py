import requests,re
u="https://darwin.naturalsciences.be/search/view/uuid/162b4d79-65c3-490d-842a-1a8cf4ae6591"
r=requests.get(u,timeout=20)
print("status",r.status_code,"bytes",len(r.content))
for x in re.findall(r'<script[^>]+src=["\']([^"\']+)',r.text,re.I): print("SCRIPT",x)
for x in re.findall(r'https?[^"\']+',r.text):
 if any(k in x.lower() for k in ["api","specimen","darwin"]):print("URL",x[:500])
for term in ["specimen","api/","uuid","id_spec"]:
 print("TERM",term,[m.start() for m in re.finditer(term,r.text,re.I)][:10])
open(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION\01_PUBLISHER_RECORD_CHECKS\RBINS_PAGE_FULL.html","w",encoding="utf-8").write(r.text)
