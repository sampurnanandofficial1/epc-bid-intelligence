"""Local JSON case storage and append-only hash chained ledger."""
from __future__ import annotations
import json,re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from rules import ledger_hash
ROOT=Path(__file__).resolve().parent;DATA=ROOT/"data";CASES=DATA/"cases";LEDGER=DATA/"ledger.jsonl"
def now_ist():return datetime.now(ZoneInfo("Asia/Kolkata"))
def slug(name):return re.sub(r"[^a-zA-Z0-9]+","-",Path(name).stem.lower()).strip("-")[:55] or "tender"
def make_case_id(name):return f"{slug(name)}-{now_ist():%Y%m%d-%H%M%S}"
def save_case(case,original_name=None,original_bytes=None):
    d=CASES/case["case_id"];d.mkdir(parents=True,exist_ok=True)
    (d/"case.json").write_text(json.dumps(case,indent=2,ensure_ascii=False),encoding="utf-8")
    (d/"memo.md").write_text(case.get("memo",{}).get("memo_markdown","Memo not available."),encoding="utf-8")
    if original_name and original_bytes is not None:(d/Path(original_name).name).write_bytes(original_bytes)
    return d
def list_cases():
    out=[]
    if CASES.exists():
        for p in CASES.iterdir():
            f=p/"case.json"
            if f.exists():
                try:out.append(json.loads(f.read_text(encoding="utf-8")))
                except Exception:pass
    return sorted(out,key=lambda x:x.get("created_at",""),reverse=True)
def get_case(case_id):
    p=CASES/case_id/"case.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
def append_ledger(case_id,actor,role,action,recommendation,reason):
    DATA.mkdir(parents=True,exist_ok=True);prev=""
    if LEDGER.exists():
        lines=[x for x in LEDGER.read_text(encoding="utf-8").splitlines() if x.strip()]
        if lines:prev=json.loads(lines[-1]).get("hash","")
    entry={"timestamp_ist":now_ist().isoformat(),"case_id":case_id,"actor":actor,"role":role,"action":action,"agent_recommendation":recommendation,"reason":reason,"prev_hash":prev}
    entry["hash"]=ledger_hash(entry)
    with LEDGER.open("a",encoding="utf-8") as f:f.write(json.dumps(entry,ensure_ascii=False)+"\n")
    return entry
def read_ledger():
    if not LEDGER.exists():return []
    out=[]
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:out.append(json.loads(line))
            except Exception:out.append({"corrupt_line":line})
    return out
def verify_chain():
    prev=""
    if not LEDGER.exists():return True,None
    for i,line in enumerate(LEDGER.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip():continue
        try:e=json.loads(line)
        except Exception:return False,i
        if e.get("prev_hash","")!=prev or e.get("hash")!=ledger_hash(e):return False,i
        prev=e["hash"]
    return True,None
def update_case(case):
    d=CASES/case["case_id"];d.mkdir(parents=True,exist_ok=True)
    (d/"case.json").write_text(json.dumps(case,indent=2,ensure_ascii=False),encoding="utf-8")
    return case
