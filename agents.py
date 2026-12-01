"""Official OpenAI SDK JSON wrapper and agents; SDK imported lazily."""
from __future__ import annotations
import hashlib,json,os,re,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
class LLMError(RuntimeError):pass
def _extract(text):
    try:return json.loads(text)
    except Exception:
        m=re.search(r"\{.*\}",text,re.S)
        if not m:raise ValueError("No JSON object in model response")
        return json.loads(m.group())
def _err(e):
    s=str(e)
    return f"LLM quota/rate-limit error: {s}" if "429" in s or "quota" in s.lower() else f"LLM request failed: {s}"
def call_llm_json(system_prompt,user_content,agent_name,api_key=None,base_url=None,model="gpt-4o-mini",counter=None):
    if len(user_content)>45000:raise LLMError("Tender context exceeds 45,000 characters per call.")
    key=api_key or os.getenv("OPENAI_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not key:raise LLMError("No API key supplied. Enter one in the sidebar.")
    try:
        from openai import OpenAI
        client=OpenAI(api_key=key,base_url=base_url or None,timeout=90)
    except Exception as e:raise LLMError(f"Could not initialise LLM client: {e}") from e
    def create(**kw):
        if counter is not None:
            counter["calls"]=counter.get("calls",0)+1
            if counter["calls"]>6:raise LLMError("Circuit breaker: maximum 6 LLM calls per case (retries included).")
        return client.chat.completions.create(**kw)
    start=time.time();messages=[{"role":"system","content":system_prompt+" Return JSON only."},{"role":"user","content":"Return a valid JSON object. JSON only.\n\n"+user_content}]
    response=None;content=""
    for attempt in range(2):
        try:
            kwargs={"model":model,"messages":messages,"temperature":0,"response_format":{"type":"json_object"}}
            if attempt:kwargs={"model":model,"messages":messages}
            response=create(**kwargs);content=response.choices[0].message.content or "";break
        except Exception as e:
            if attempt==0 and any(t in str(e).lower() for t in ("response_format","temperature","unsupported","not support","invalid parameter")):continue
            raise LLMError(_err(e)) from e
    try:obj=_extract(content)
    except Exception:
        messages.append({"role":"user","content":"Your last response was invalid. Return valid JSON only."})
        try:response=create(model=model,messages=messages);content=response.choices[0].message.content or "";obj=_extract(content)
        except Exception as e:raise LLMError(_err(e)) from e
    u=getattr(response,"usage",None)
    return obj,{"agent":agent_name,"model":model,"prompt_version":hashlib.sha256(system_prompt.encode()).hexdigest()[:8],"seconds":round(time.time()-start,2),"input_tokens":getattr(u,"prompt_tokens",None),"output_tokens":getattr(u,"completion_tokens",None)}
def _agent(name,context,**kw):
    prompt=(ROOT/"prompts"/name).read_text(encoding="utf-8")
    return call_llm_json(prompt,context,name.replace("_"," ").replace(".md",""),**kw)
def run_pq_agent(context,**kw):return _agent("pq_extractor.md",context,**kw)
def run_risk_agent(context,**kw):return _agent("risk_extractor.md",context,**kw)
def run_memo_agent(context,**kw):return _agent("memo_writer.md",context,**kw)
