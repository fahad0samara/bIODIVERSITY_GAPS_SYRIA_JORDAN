from pathlib import Path
p=Path(__file__).with_name("finalize_phase30.py")
s=p.read_text(encoding="utf-8")
s=s.replace('same_target=norm(c["accepted_usage_name"])==norm(b["accepted_usage_name"])','same_target=norm((c["accepted_usage_name"] or "").split(" (")[0])==norm((b["accepted_usage_name"] or "").split(" (")[0])')
p.write_text(s,encoding="utf-8")
print("accepted-target comparison now ignores authorship formatting")
