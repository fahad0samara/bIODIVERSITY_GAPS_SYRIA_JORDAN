from pathlib import Path
p=Path(__file__).with_name("run_phase31.py")
s=p.read_text(encoding="utf-8")
s=s.replace('int(e["bytes"])','int(e.get("bytes",e.get("size_bytes",p.stat().st_size)))')
p.write_text(s,encoding="utf-8")
print("manifest byte-field compatibility patched")
