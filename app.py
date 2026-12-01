from __future__ import annotations
import json, os, traceback
from pathlib import Path
import pandas as pd
import streamlit as st
from agents import call_llm_json
from pipeline import run_pipeline, ROOT
import storage
from rules import load_json, required_roles

st.set_page_config(page_title="Agentic Bid/No-Bid Desk",page_icon="🏗️",layout="wide")
st.title("Agentic Bid/No-Bid Desk — prototype (fictional company, public tenders)")
st.caption("Sahyadri Infraprojects Ltd is fictional. Public tender documents are analysed; human decision rights remain in force.")

def guarded(label, fn):
    try: fn()
    except Exception as e:
        st.error(f"{label} encountered an error: {e}")
        with st.expander("Technical traceback"): st.code(traceback.format_exc())

def render_steps(case):
    for s in case.get("steps",[]):
        icon="✅" if s["status"]=="SUCCESS" else "⏭️" if s["status"]=="SKIPPED" else "⚠️"
        st.write(f"{icon} **{s['name']}** · {s.get('seconds',0)}s · {s['what']}")
        with st.expander(f"Output — {s['name']}"): st.write(s.get("output"))

def show_case(case):
    route=case.get("route",{}).get("route","UNKNOWN")
    colors={"AUTO_NO_BID":"red","NEEDS_HUMAN_REVIEW":"orange","COMMITTEE_REVIEW":"blue","DEFERRED":"gray"}
    st.markdown(f"### Route: :{colors.get(route,'gray')}[{route}]")
    for reason in case.get("route",{}).get("reasons",[]): st.write("• "+reason)
    if case.get("eligibility_rows"):
        st.subheader("Pre-qualification eligibility")
        st.dataframe(pd.DataFrame(case["eligibility_rows"]),use_container_width=True,hide_index=True)
    if case.get("risk_result"):
        st.subheader("Contract risk")
        df=pd.DataFrame(case["risk_result"]["items"])
        st.dataframe(df,use_container_width=True,hide_index=True)
        st.metric("Overall risk",case["risk_result"]["overall"])
    v=case.get("verification",{})
    st.subheader("Evidence verification"); st.write(f"{sum(bool(x) for x in v.values())} verified / {len(v)} checked")
    if case.get("memo",{}).get("memo_markdown"): st.markdown(case["memo"]["memo_markdown"])
    else: st.info("Memo unavailable. The case is deferred.")
    if case.get("traces"): st.subheader("Agent trace"); st.dataframe(pd.DataFrame(case["traces"]),use_container_width=True,hide_index=True)

def sidebar():
    st.sidebar.header("LLM configuration")
    provider=st.sidebar.selectbox("Provider",["OpenAI","Google Gemini (OpenAI-compatible)","Custom"])
    defaults={"OpenAI":"","Google Gemini (OpenAI-compatible)":"https://generativelanguage.googleapis.com/v1beta/openai/","Custom":""}
    base=st.sidebar.text_input("Base URL",value=defaults[provider],disabled=provider=="OpenAI")
    envkey=os.getenv("GEMINI_API_KEY") if provider.startswith("Google") else os.getenv("OPENAI_API_KEY")
    key=st.sidebar.text_input("API key",value=envkey or "",type="password")
    if "available_models" not in st.session_state: st.session_state["available_models"]=[]
    if st.sidebar.button("Refresh available models") and key:
        try:
            from openai import OpenAI
            client=OpenAI(api_key=key,base_url=base or None,timeout=90)
            st.session_state["available_models"]=sorted({m.id for m in client.models.list().data if any(x in m.id.lower() for x in ("gpt","gemini","claude","llama","chat"))})
        except Exception as e: st.sidebar.warning(f"Model listing unavailable: {e}. Use manual model entry.")
    models=st.session_state["available_models"]
    if models:
        chosen_model=st.sidebar.selectbox("Available chat models",models)
        manual=st.sidebar.text_input("Or enter model ID",value="")
        model=manual.strip() or chosen_model
    else: model=st.sidebar.text_input("Model ID",value="gpt-4o-mini")
    if st.sidebar.button("Test connection"):
        try: call_llm_json("Return JSON with key status and value ok.","Return {""status"":""ok""}.","Connection test",api_key=key,base_url=base or None,model=model); st.sidebar.success("Connection successful.")
        except Exception as e: st.sidebar.error(str(e))
    users=load_json(ROOT/"config/decision_rights.json")["fictional_users"]
    name=st.sidebar.selectbox("Acting as",[u["name"] for u in users])
    user=next(u for u in users if u["name"]==name)
    st.sidebar.info(f"Role: **{user['title']}** (\`{user['role']}\`)")
    return {"api_key":key,"base_url":base or None,"model":model,"user":user}

cfg=sidebar()
tabs=st.tabs(["Screen a tender","Approvals","Dashboard","Audit trail","Policies & agent mandate"])

def tab_screen():
    st.subheader("Screen a public tender")
    uploaded=st.file_uploader("Upload tender PDF or TXT",type=["pdf","txt"])
    a,b=st.columns(2)
    with a:
        if st.button("Load SYNTHETIC test tender"):
            data=(ROOT/"samples/SYNTHETIC_test_tender.txt").read_bytes()
            st.session_state["pending_source"]=(data,"SYNTHETIC_test_tender.txt",True)
    if uploaded: st.session_state["pending_source"]=(uploaded.getvalue(),uploaded.name,False)
    pending=st.session_state.get("pending_source")
    if pending:
        data,name,synthetic=pending
        if synthetic: st.warning("SYNTHETIC TEST — this is not a real tender.")
        st.write("Selected: "+name)
        if st.button("Run agents",type="primary"):
            if not cfg["api_key"]: st.error("Enter an API key in the sidebar first.")
            else:
                with st.status("Running tender screening...",expanded=True) as status:
                    case=run_pipeline(data,filename=name,api_key=cfg["api_key"],base_url=cfg["base_url"],model=cfg["model"],original_bytes=data)
                    st.session_state["last_case"]=case
                    status.update(label=f"Screening completed: {case['route']['route']}",state="complete")
    case=st.session_state.get("last_case")
    if case: render_steps(case); show_case(case)
guarded("Screen a tender",tab_screen)

def tab_approvals():
    cases=storage.list_cases()
    if not cases: st.info("No cases screened yet."); return
    group=st.selectbox("Queue",["Committee review","Human review","Audit samples","Deferred"])
    routes={"Committee review":["COMMITTEE_REVIEW"],"Human review":["NEEDS_HUMAN_REVIEW"],"Audit samples":["AUTO_NO_BID"],"Deferred":["DEFERRED"]}
    choices=[c for c in cases if c["route"]["route"] in routes[group] and (group!="Audit samples" or c["route"].get("audit_status")=="PENDING_AUDIT")]
    if not choices: st.info("No cases in this queue."); return
    case=st.selectbox("Case",choices,format_func=lambda c:f"{c['filename']} — {c['route']['route']}")
    show_case(case)
    user=cfg["user"]; route=case["route"]["route"]; roles=required_roles(route,case.get("estimated_cost_cr"),case.get("risk_result"))
    st.info("Required approver role(s): "+", ".join(roles or ["None"]))
    reason=st.text_area("Decision reason (mandatory for differing decision)")
    def act(action,allowed,new_status,differs=False):
        if user["role"] not in allowed:
            msg=f"Permission denied: required role(s): {', '.join(allowed)}."
            storage.append_ledger(case["case_id"],user["name"],user["role"],"DENIED",route,msg); st.error(msg); return
        if differs and not reason.strip(): st.error("A reason is mandatory when changing the recommendation."); return
        case["human_decision"]=action; case["status"]=new_status; case["decision_actor"]=user["name"]; case["decision_reason"]=reason.strip()
        storage.update_case(case); storage.append_ledger(case["case_id"],user["name"],user["role"],action,route,reason.strip()); st.success("Decision recorded.")
    if group=="Audit samples":
        x,y=st.columns(2)
        if x.button("Confirm no-bid"): act("CONFIRM_NO_BID",["bid_manager","director"],"AUTO_NO_BID")
        if y.button("Override → committee"): act("OVERRIDE_TO_COMMITTEE",["bid_manager","director"],"COMMITTEE_REVIEW",True)
    else:
        x,y,z=st.columns(3)
        if x.button("Approve BID"): act("APPROVE_BID",roles,"BID_APPROVED",True)
        if y.button("Decide NO-BID"): act("DECIDE_NO_BID",roles,"NO_BID",True)
        if z.button("Request more info"): act("REQUEST_MORE_INFO",roles,"DEFERRED")
guarded("Approvals",tab_approvals)

def tab_dashboard():
    cases=storage.list_cases(); routes=["AUTO_NO_BID","COMMITTEE_REVIEW","NEEDS_HUMAN_REVIEW","DEFERRED"]
    decided=sum(c.get("human_decision") in ("APPROVE_BID","DECIDE_NO_BID","CONFIRM_NO_BID") for c in cases)
    overrides=sum(c.get("human_decision") in ("DECIDE_NO_BID","OVERRIDE_TO_COMMITTEE") for c in cases)
    c=st.columns(4)
    c[0].metric("Tenders screened",len(cases)); c[1].metric("Decided",decided); c[2].metric("Override rate",f"{overrides/max(1,decided):.0%}")
    c[3].metric("Avg processing seconds",f"{sum(x.get('processing_seconds',0) for x in cases)/max(1,len(cases)):.1f}")
    counts={r:sum(x["route"]["route"]==r for x in cases) for r in routes}
    st.bar_chart(pd.DataFrame({"Cases":counts}))
    st.write("Avg LLM calls",sum(x.get("llm_calls",0) for x in cases)/max(1,len(cases)))
    st.write("Audits pending",sum(x["route"].get("audit_status")=="PENDING_AUDIT" for x in cases))
    if cases: st.dataframe(pd.DataFrame([{"case_id":x["case_id"],"file":x["filename"],"route":x["route"]["route"],"decision":x.get("human_decision","Pending")} for x in cases]),use_container_width=True)
guarded("Dashboard",tab_dashboard)

def tab_audit():
    rows=storage.read_ledger()
    if rows: st.dataframe(pd.DataFrame(rows),use_container_width=True)
    else: st.info("Ledger empty.")
    if st.button("Verify ledger integrity"):
        ok,bad=storage.verify_chain()
        if ok: st.success("Ledger integrity OK.")
        else: st.error(f"Ledger integrity failed at line {bad}.")
guarded("Audit trail",tab_audit)

def tab_policies():
    st.info("Change only via a reviewed pull request.")
    for path in ["config/company_profile.json","config/risk_policy.json","config/decision_rights.json","prompts/pq_extractor.md","prompts/risk_extractor.md","prompts/memo_writer.md"]:
        with st.expander(path): st.code((ROOT/path).read_text(encoding="utf-8"))
    st.table(pd.DataFrame([["Reading & extraction","Autonomous with citations"],["Eligibility & risk maths","Deterministic code"],["Auto no-bid","Autonomous + 25% audit sample"],["Bid recommendation","Recommend only"],["Bid approval","Humans per decision rights"],["Pricing","Never"]],columns=["Activity","Mandate"]))
guarded("Policies",tab_policies)
