from pathlib import Path
p=Path(__file__).with_name("run_phase31.py")
s=p.read_text(encoding="utf-8")
s=s.replace('"backbone_status":r["backbone_status"],"phase30_comparison":r["cross_taxonomy_comparison"],','"backbone_status":r["backbone_status"],"phase30_decision":r["phase30_decision"],"phase30_comparison":r["cross_taxonomy_comparison"],')
p.write_text(s,encoding="utf-8")
print("site impact rows now carry the Phase30 decision field")
