"""Tender pipeline orchestration."""
from __future__ import annotations
import re,time,json
from pathlib import Path
from agents import call_llm_json
from rules import load_json,verify_nested,eligibility,risk_score,route_case,months
from storage import make_case_id,save_case,now_ist
ROOT=Path(__file__).resolve().parent
PQ=["eligibility","qualification","qualifying","pre-qualification","turnover","similar work","similar nature","net worth","bid capacity","estimated cost","estimated value","tender value","put to tender","emd","earnest money","bid security","completion period","period of completion","time allowed","experience"]
RK=["liquidated damages","compensation for delay","price variation","price adjustment","escalation","payment","running account","interim payment","mobilisation advance","mobilization advance","performance security","performance guarantee","retention","security deposit","defect liability","arbitration","dispute"]
def ingest(source,filename="tender.txt"):
    data=source if isinstance(source,bytes) else str(source).encode()
    if filename.lower().endswith(".pdf"):
        try:
            from pypdf import PdfReader
            import io
            r=PdfReader(io.BytesIO(data));return [{"page":i+1,"text":p.extract_text() or ""} for i,p in enumerate(r.pages)]
        except Exception as e:raise RuntimeError(f"PDF ingestion failed: {e}") from e
    text=data.decode("utf-8",errors="replace");parts=re.split(r"===\s*PAGE\s+(\d+)\s*===",text,flags=re.I)
    if len(parts)==1:return [{"page":1,"text":text}]
    return [{"page":int(parts[i]),"text":parts[i+1].strip()} for i in range(1,len(parts),2)]
def retrieve(pages,terms,cap=45000):
    scored=sorted(pages,key=lambda p:(-sum(p["text"].lower().count(k) for k in terms),p["page"]))
    choose={p["page"]:p for p in scored if any(k in p["text"].lower() for k in terms)}
    for p in pages:
        if p["page"]<=3:choose[p["page"]]=p
    out=[];size=0
    for p in sorted(choose.values(),key=lambda p:(0 if p["page"]<=3 else 1,-sum(p["text"].lower().count(k) for k in terms),p["page"])):
        block=f"=== PAGE {p['page']} ===\n{p['text']}\n"
        if size+len(block)<=cap:out.append(p);size+=len(block)
    return "\n".join(f"=== PAGE {p['page']} ===\n{p['text']}" for p in sorted(out,key=lambda p:p["page"]))
def run_pipeline(source,filename="tender.txt",llm=call_llm_json,api_key=None,base_url=None,model="gpt-4o-mini",original_bytes=None):
    start=time.time();cid=make_case_id(filename);steps=[];traces=[];counter={"calls":0}
    profile=load_json(ROOT/"config/company_profile.json");policy=load_json(ROOT/"config/risk_policy.json");raw=source if isinstance(source,bytes) else str(source).encode()
    def step(name,what,fn):
        t=time.time()
        try:
            val=fn();steps.append({"name":name,"what":what,"seconds":round(time.time()-t,2),"status":"SUCCESS","output":val});return val
        except Exception as e:
            steps.append({"name":name,"what":what,"seconds":round(time.time()-t,2),"status":"FAILED","output":str(e)});raise
    pages=step("Ingest","PDF text extraction or TXT page splitting",lambda:ingest(raw,filename))
    if pages and sum(len(x["text"].strip())<200 for x in pages)/len(pages)>.6:
        route={"route":"NEEDS_HUMAN_REVIEW","reasons":["SCANNED_PDF: over 60% of pages have fewer than 200 extracted characters; OCR unavailable."],"required_approver_roles":["bid_manager","director"],"audit_status":"NOT_APPLICABLE"}
        case={"case_id":cid,"created_at":now_ist().isoformat(),"filename":filename,"pages":len(pages),"steps":steps,"traces":[],"pq":{},"risk":{},"eligibility_rows":[],"verification":{},"risk_result":None,"route":route,"memo":{},"status":route["route"],"processing_seconds":round(time.time()-start,2),"llm_calls":0}
        _save(case,filename,original_bytes or raw);return case
    pqctx=step("Retrieve PQ evidence","Keyword-ranked PQ context; pages 1–3 always included",lambda:retrieve(pages,PQ))
    rkctx=step("Retrieve risk evidence","Keyword-ranked contract-risk context; pages 1–3 always included",lambda:retrieve(pages,RK))
    def invoke(prompt,name,ctx):
        if llm is call_llm_json:obj,tr=llm(prompt,ctx,name,api_key=api_key,base_url=base_url,model=model,counter=counter)
        else:
            counter["calls"]+=1
            if counter["calls"]>6:raise RuntimeError("Circuit breaker: maximum 6 LLM calls per case.")
            obj,tr=llm(prompt,ctx,name)
        traces.append(tr);return obj
    def agent(path,name,ctx):
        prompt=(ROOT/"prompts"/path).read_text(encoding="utf-8")
        return step(name,"Extract evidence with verbatim tender quotes",lambda:invoke(prompt,name,ctx))
    pq={};risk={};memo={};verification={};rows=[];ec=None;ecv=False;rr=None;failed=False
    try:
        pq=agent("pq_extractor.md","PQ Extraction Agent",pqctx);verification=verify_nested(pq,pages);rows,ec,ecv=eligibility(pq,profile,verification)
        fail=any(x["result"]=="FAIL" and x["verified"] and ecv for x in rows)
        if fail:steps.append({"name":"Adaptive plan","what":"Skipped contract-risk review: tender already fails PQ","seconds":0,"status":"SKIPPED","output":"Skipped contract-risk review: tender already fails PQ"});rr=None
        else:
            risk=agent("risk_extractor.md","Contract Risk Agent",rkctx);verification.update(verify_nested(risk,pages));cp=pq.get("completion_period",{});cm=months(cp.get("value"),cp.get("unit")) if cp.get("found") else None;rr=risk_score(risk,verification,policy,cm)
        route=route_case(cid,rows,ec,ecv,rr,verification=verification)
    except Exception as e:
        failed=True;route={"route":"DEFERRED","reasons":[f"AI pipeline failed: {e}"],"required_approver_roles":["bid_manager","director"],"audit_status":"NOT_APPLICABLE"}
        steps.append({"name":"Pipeline guardrail","what":"Stopped further AI actions; case deferred","seconds":0,"status":"FAILED","output":str(e)})
    if not failed:
        try:
            mp=(ROOT/"prompts/memo_writer.md").read_text(encoding="utf-8")
            memo=step("Memo Writer Agent","Write memo without changing deterministic router outcome",lambda:invoke(mp,"Memo Writer Agent",json.dumps({"route":route,"pq":pq,"eligibility":rows,"risk":risk,"risk_result":rr,"verification":verification},ensure_ascii=False)[:45000]))
            memo["recommendation"]=route["route"]
        except Exception as e:
            route={"route":"DEFERRED","reasons":[f"Memo agent failed: {e}"],"required_approver_roles":["bid_manager","director"],"audit_status":"NOT_APPLICABLE"};memo={};steps.append({"name":"Memo guardrail","what":"Memo failure deferred the case","seconds":0,"status":"FAILED","output":str(e)})
    case={"case_id":cid,"created_at":now_ist().isoformat(),"filename":filename,"pages":len(pages),"steps":steps,"traces":traces,"pq":pq,"risk":risk,"eligibility_rows":rows,"verification":verification,"risk_result":rr,"estimated_cost_cr":ec,"estimated_cost_verified":ecv,"route":route,"memo":memo,"status":route["route"],"processing_seconds":round(time.time()-start,2),"llm_calls":counter["calls"],"tokens_input":sum(x.get("input_tokens") or 0 for x in traces),"tokens_output":sum(x.get("output_tokens") or 0 for x in traces)}
    _save(case,filename,original_bytes or raw);return case
def _save(case,filename,raw):
    try:folder=save_case(case,filename,raw);case["steps"].append({"name":"Save case","what":"Persist case, memo and source file","seconds":0,"status":"SUCCESS","output":str(folder)})
    except Exception as e:case["save_error"]=str(e)
