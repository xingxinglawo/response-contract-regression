import json
from pathlib import Path
from main import evaluate

sample=json.loads(Path(__file__).with_name("样例数据.json").read_text(encoding="utf-8"))

rows=evaluate(sample)
assert rows[0]["status"]=="pass" and rows[2]["status"]=="pass"
assert rows[1]=={"name":"viewer_followup","status":"review","unexpected":["items[].flag"],"missing":["items[].id","summary.count"]}
empty={"name":"empty","role":"viewer","json":{"items":[],"summary":{"count":0},"private":{}}}
assert evaluate({**sample,"exports":[empty]})[0]["unexpected"]==["private"]
assert rows[3]["status"]=="unknown_role"
assert "SYNTHETIC" not in str(rows)
print("PASS: nested list field and missing required control found; role-specific pass; field values omitted")
