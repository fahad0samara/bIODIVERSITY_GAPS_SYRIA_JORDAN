from pathlib import Path
p=Path(__file__).with_name("run_phase30.py")
lines=p.read_text(encoding="utf-8").splitlines()
lines=[(' fails=sum(1 for x in results if x["http_status"]!=200 or x["request_error"])' if line.lstrip().startswith("fails=sum(") else line) for line in lines]
p.write_text("\n".join(lines)+"\n",encoding="utf-8")
print("patched",p)
