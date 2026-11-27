import csv,json,hashlib, pathlib, collections, re
root=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
p22=root/"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE"
manifest=json.loads((p22/"PHASE_22_SHA256_MANIFEST.json").read_text(encoding="utf-8-sig"))
bad=[]
for item in manifest["files"]:
    f=p22/item["path"]
    h=hashlib.sha256(f.read_bytes()).hexdigest()
    expected=item.get("sha256") or item.get("sha256_hash") or item.get("hash")
    if expected and h.lower()!=expected.lower(): bad.append({"path":item["path"],"expected":expected,"actual":h})
bib=p22/"03_REFERENCE_EVIDENCE"/"PHASE22_TAXON_BIBLIOGRAPHY.csv"
rows=list(csv.DictReader(bib.open(encoding="utf-8-sig",newline="")))
dois=[(r.get("doi") or "").strip() for r in rows]
norm=lambda s: re.sub(r"\s+"," ",(s or "").strip().lower())
bydoi=collections.defaultdict(list); byref=collections.defaultdict(list)
for r in rows:
    d=norm(r.get("doi","")).replace("https://doi.org/","").replace("http://doi.org/","")
    if d: bydoi[d].append(r)
    byref[norm(r.get("reference_id",""))].append(r)
print(json.dumps({"manifest_count":manifest.get("file_count"),"manifest_failures":len(bad),"manifest_bad":bad[:3],"bibliography_rows":len(rows),"doi_nonempty":sum(bool(d) for d in dois),"unique_doi":len(bydoi),"duplicate_doi_groups":sum(len(v)>1 for v in bydoi.values()),"rows_in_duplicate_doi_groups":sum(len(v) for v in bydoi.values() if len(v)>1),"unique_reference_id":len(byref),"duplicate_reference_id_groups":sum(len(v)>1 for v in byref.values()),"citation_nonempty":sum(bool((r.get("citation") or "").strip()) for r in rows),"sample_fields":list(rows[0].keys()) if rows else [],"sample_doi":[r.get("doi") for r in rows[:10]],"phase22_manifest_entries":len(manifest["files"])},ensure_ascii=False,indent=2))
