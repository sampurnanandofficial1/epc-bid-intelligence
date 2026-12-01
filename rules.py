"""Deterministic tender rules. No Streamlit dependency."""
from __future__ import annotations
import hashlib,json,re
from datetime import date
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def load_json(path):
    with open(path,encoding="utf-8") as f:return json.load(f)
def number(value):
    if value is None:return None
    if isinstance(value,(int,float)):return float(value)
    m=re.search(r"-?\d+(?:\.\d+)?",str(value).replace(",","").replace("₹",""))
    return float(m.group()) if m else None
def money_to_cr(value,unit):
    n=number(value)
    return None if n is None else {"crore":n,"lakh":n/100,"rupees":n/1e7}.get(unit)
def months(value,unit):
    n=number(value)
    return None if n is None else n/30 if unit=="days" else n if unit=="months" else None
def normalise(text):return " ".join("".join(c.lower() if c.isalnum() else " " for c in str(text)).split())
def verify_evidence(field,pages):
    if not isinstance(field,dict) or not field.get("found") or not field.get("quote") or not isinstance(field.get("page"),int):return False
    page_map={p["page"]:p.get("text","") for p in pages}
    evidence=" ".join(page_map.get(i,"") for i in (field["page"]-1,field["page"],field["page"]+1))
    q=normalise(field["quote"]); e=normalise(evidence)
    if not q or (q not in e and q[:80] not in e):return False
    value=field.get("value")
    if value is not None:
        raw=re.sub(r"[\s,]","",str(field["quote"]))
        v=str(value).rstrip("0").rstrip(".") if isinstance(value,float) else str(value)
        if v and v not in raw:return False
    return True
def verify_nested(obj,pages,prefix=""):
    out={}
    if isinstance(obj,dict):
        if "found" in obj:out[prefix or "field"]=verify_evidence(obj,pages)
        else:
            for k,v in obj.items():
                key=prefix+k
                if isinstance(v,dict) and "found" in v:out[key]=verify_evidence(v,pages)
                elif isinstance(v,dict) and v.get("quote") and v.get("page") is not None:out[key]=verify_evidence({"found":True,"quote":v["quote"],"page":v["page"]},pages)
                elif isinstance(v,dict):out.update(verify_nested(v,pages,key+"."))
                elif isinstance(v,list):
                    for i,item in enumerate(v):
                        if isinstance(item,dict):out.update(verify_nested(item,pages,f"{key}[{i}]."))
    return out
def eligibility(pq,profile,verification,today=None):
    today=today or date.today(); ecf=pq.get("estimated_cost",{})
    ec=money_to_cr(ecf.get("value"),ecf.get("unit")) if ecf.get("found") else None
    ec_verified=verification.get("estimated_cost",False); rows=[]
    def add(name,req,comp,res,field=None,verified=False):
        rows.append({"criterion":name,"requirement":req,"company_value":comp,"result":res,"page":field.get("page") if isinstance(field,dict) else None,"quote":field.get("quote") if isinstance(field,dict) else None,"verified":bool(verified)})
    turnover=pq.get("avg_annual_turnover",{}); tf=turnover.get("required_value",{})
    req=money_to_cr(tf.get("value"),tf.get("unit")) if tf.get("found") else None
    if req is None and ec is not None and turnover.get("pct_of_estimated_cost") is not None:req=ec*float(turnover["pct_of_estimated_cost"])/100
    n=int(turnover.get("years_considered") or 3); vals=sorted(profile.get("turnover_by_fy_cr",{}).items())[-n:]
    avg=sum(v for _,v in vals)/len(vals) if vals else None; res="UNKNOWN" if req is None else "PASS" if avg is not None and avg>=req else "FAIL"
    add("Average annual turnover",f"≥ ₹{req:.2f} cr" if req is not None else "Requirement not found",f"₹{avg:.2f} cr" if avg is not None else "Unavailable",res,tf,verification.get("avg_annual_turnover.required_value",False))
    sim=pq.get("similar_works",{}); cat=sim.get("category","unclear"); opts=sim.get("options",[])
    if cat in ("other","unclear") or not opts:sres="UNKNOWN"; count=0; reqs="Not determinable"
    else:
        count=0; met=[]; look=int(sim.get("lookback_years") or 7)
        for o in opts:
            mf=o.get("min_value") or {}; threshold=money_to_cr(mf.get("value"),mf.get("unit")) if mf else None
            if threshold is None and ec is not None and o.get("min_pct_of_estimated_cost") is not None:threshold=ec*float(o["min_pct_of_estimated_cost"])/100
            works=[w for w in profile.get("completed_works",[]) if w["category"]==cat and today.year-int(w["completion_year"])<=look and threshold is not None and w["value_cr"]>=threshold]
            count=max(count,len(works));met.append(bool(works))
        sres="PASS" if any(met) else "FAIL";reqs="Tender options: "+str(opts)
    add("Similar works",reqs,f"{count} qualifying {cat} work(s)",sres,sim,verification.get("similar_works",False))
    nw=pq.get("net_worth",{});typ=nw.get("requirement","not_specified")
    if typ=="positive":nres="PASS" if profile["net_worth_cr"]>0 else "FAIL";nreq="Positive net worth"
    elif typ=="minimum":
        f=nw.get("min_value") or {};v=money_to_cr(f.get("value"),f.get("unit"));nres="UNKNOWN" if v is None else "PASS" if profile["net_worth_cr"]>=v else "FAIL";nreq=f"≥ ₹{v:.2f} cr" if v is not None else "Minimum unquantified"
    else:nres="PASS";nreq="Not specified (not tested)"
    add("Net worth",nreq,f"₹{profile['net_worth_cr']:.2f} cr",nres,nw,verification.get("net_worth",False))
    bp=pq.get("bid_capacity",{})
    if bp.get("applies"):
        cp=pq.get("completion_period",{});cm=months(cp.get("value"),cp.get("unit")) if cp.get("found") else None;m=number(bp.get("multiplier_M")) or 2.5
        if ec is None or cm is None:bres="UNKNOWN";working="Missing EC/completion period"
        else:
            A=profile["max_annual_works_value_cr"];N=cm/12;B=profile["ongoing_commitments_cr"];cap=A*N*m-B;bres="PASS" if cap>=ec else "FAIL";working=f"A×N×M−B = {A}×{N:.3f}×{m}−{B} = ₹{cap:.2f} cr vs EC ₹{ec:.2f} cr"
        add("Bid capacity",working,"Computed from fictional profile",bres,bp,verification.get("bid_capacity",False) and verification.get("completion_period",False))
    else:add("Bid capacity","Not applicable","Not tested","PASS",bp,True)
    return rows,ec,ec_verified
def risk_score(risk,verification,policy,completion_months=None):
    th=policy["thresholds"];items=[]
    def score(k,a,r,nf="GREEN"):
        f=risk.get(k,{})
        if not f.get("found"):lev=nf
        else:
            v=number(f.get("value"));lev="UNKNOWN" if v is None else "RED" if r is not None and v>r else "AMBER" if v>a else "GREEN"
        items.append({"risk":k,"value":f.get("value"),"level":lev,"verified":verification.get(k,False),"page":f.get("page"),"quote":f.get("quote")})
    score("ld_cap_pct",th["ld_cap_pct_amber_gt"],th["ld_cap_pct_red_gt"],"AMBER")
    pv=risk.get("price_variation_clause",{});present=pv.get("present");lev="UNKNOWN" if present is None else "GREEN" if present else "RED" if (completion_months or 0)>th["long_completion_months"] else "AMBER"
    items.append({"risk":"price_variation_clause","value":present,"level":lev,"verified":verification.get("price_variation_clause",False),"page":pv.get("page"),"quote":pv.get("quote")})
    score("payment_terms_days",th["payment_days_amber_gt"],th["payment_days_red_gt"])
    score("performance_security_pct",th["performance_security_amber_gt"],th["performance_security_red_gt"])
    ma=risk.get("mobilisation_advance_pct",{});items.append({"risk":"mobilisation_advance_pct","value":ma.get("value"),"level":"AMBER" if not ma.get("found") or number(ma.get("value"))==0 else "GREEN","verified":verification.get("mobilisation_advance_pct",False),"page":ma.get("page"),"quote":ma.get("quote")})
    score("retention_pct",th["retention_amber_gt"],None)
    ar=risk.get("arbitration",{});present=ar.get("present");items.append({"risk":"arbitration","value":present,"level":"UNKNOWN" if present is None else "GREEN" if present else "AMBER","verified":verification.get("arbitration",False),"page":ar.get("page"),"quote":ar.get("quote")})
    levels=[x["level"] for x in items];overall="RED" if "RED" in levels else "AMBER" if levels.count("AMBER")>=2 or "UNKNOWN" in levels else "GREEN"
    return {"overall":overall,"items":items}
def route_case(case_id,rows,ec,ec_verified,risk,ai_failed=False,scanned=False,verification=None):
    verification=verification or {};fails=[r for r in rows if r["result"]=="FAIL" and r["verified"] and ec_verified]
    unknown=[r for r in rows if r["result"]=="UNKNOWN"];unverified=[r for r in rows if r["result"] in ("PASS","FAIL") and not r["verified"]]
    if scanned:route="NEEDS_HUMAN_REVIEW";reasons=["Scanned PDF: OCR unavailable; human review required."];roles=["bid_manager","director"]
    elif ai_failed:route="DEFERRED";reasons=["An AI step failed; outputs were not fabricated."];roles=["bid_manager","director"]
    elif fails:
        route="AUTO_NO_BID";reasons=["Verified PQ failure: "+", ".join(x["criterion"] for x in fails)];roles=["bid_manager","director"]
    elif ec is None or not ec_verified or unknown or unverified:route="NEEDS_HUMAN_REVIEW";reasons=["Estimated cost or PQ evidence is missing, unknown or unverified."];roles=["bid_manager","director"]
    elif risk and risk["overall"]=="RED":route="NEEDS_HUMAN_REVIEW";reasons=["Overall contract risk RED; director review required."];roles=["director"]
    else:route="COMMITTEE_REVIEW";reasons=["No verified automatic no-bid trigger; committee decision required."];roles=["bid_manager","director"] if ec<=100 else ["director"]
    audit="PENDING_AUDIT" if route=="AUTO_NO_BID" and int(hashlib.sha256(case_id.encode()).hexdigest(),16)%4==0 else "NOT_SELECTED" if route=="AUTO_NO_BID" else "NOT_APPLICABLE"
    return {"route":route,"reasons":reasons,"required_approver_roles":roles,"audit_status":audit}
def required_roles(route,ec,risk):
    if route=="COMMITTEE_REVIEW":return ["bid_manager","director"] if ec is not None and ec<=100 else ["director"]
    if route=="NEEDS_HUMAN_REVIEW":return ["director"] if risk and risk.get("overall")=="RED" else ["bid_manager","director"]
    if route=="AUTO_NO_BID":return ["bid_manager","director"]
    return []
def ledger_hash(entry):
    return hashlib.sha256(json.dumps({k:v for k,v in entry.items() if k!="hash"},sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
