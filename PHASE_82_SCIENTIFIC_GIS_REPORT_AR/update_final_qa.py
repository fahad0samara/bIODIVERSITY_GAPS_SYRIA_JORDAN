p=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_82_SCIENTIFIC_GIS_REPORT_AR\finalize_phase82.py"
s=open(p,encoding="utf-8").read()
needle='"literature_doi":"10.1111/brv.13127" in t,'
repl='"literature_doi":"10.1111/brv.13127" in t,\n"regional_literature":"10.1007/s10722-020-01017-z" in t and "10.3390/conservation2010012" in t and "10.11646/zootaxa.5506.2.1" in t and "10.1111/icad.70058" in t,'
assert needle in s
s=s.replace(needle,repl,1)
open(p,"w",encoding="utf-8").write(s)
print("QA now checks all four Levant/Middle East research DOIs")
