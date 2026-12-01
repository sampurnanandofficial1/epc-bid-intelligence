from pathlib import Path
from rules import money_to_cr,months,verify_evidence,ledger_hash,route_case
from pipeline import run_pipeline,ROOT
def test_money_units():
    assert money_to_cr("1,00,00,000","rupees")==1
    assert money_to_cr(250,"lakh")==2.5
    assert months(90,"days")==3
def test_verifier():
    pages=[{"page":1,"text":"Estimated cost is 10 crore."}]
    assert verify_evidence({"found":True,"value":10,"unit":"crore","page":1,"quote":"Estimated cost is 10 crore"},pages)
    assert not verify_evidence({"found":True,"value":12,"unit":"crore","page":1,"quote":"Estimated cost is 12 crore"},pages)
def test_router_verified_fail():
    r=route_case("abc",[{"criterion":"Turnover","result":"FAIL","verified":True}],50,True,{"overall":"GREEN"})
    assert r["route"]=="AUTO_NO_BID"
def test_ledger_hash():
    e={"case_id":"c","prev_hash":""};assert ledger_hash(e)==ledger_hash(e)
def fake_llm(prompt,context,agent):
    def f(v,u,p,q):return {"value":v,"unit":u,"page":p,"quote":q,"found":True}
    if "Pre-Qualification" in prompt:
        return ({"tender_title":"Synthetic","tender_reference":"SYNTH-2026-001","issuing_authority":"Fictional PWD","estimated_cost":f(500000000,"rupees",1,"Estimated cost: Rs. 500000000 (rupees)"),"emd":f(10000000,"rupees",1,"Earnest Money Deposit (EMD): Rs. 10000000 (rupees)"),"bid_due_date":{"text":"30 December 2026","page":1,"quote":"Bid due date: 30 December 2026"},"completion_period":f(24,"months",1,"Completion period: 24 months"),"avg_annual_turnover":{"required_value":f(80,"crore",2,"average annual turnover of at least 80 crore"),"pct_of_estimated_cost":None,"years_considered":3,"page":2,"quote":"last three financial years"},"similar_works":{"category":"road","lookback_years":7,"page":2,"quote":"similar road work","options":[{"count":1,"min_pct_of_estimated_cost":50,"min_value":None}]},"net_worth":{"requirement":"positive","min_value":None,"page":2,"quote":"positive net worth"},"bid_capacity":{"applies":True,"multiplier_M":2.5,"page":2,"quote":"A x N x 2.5 - B"},"notes":"Synthetic test"},{"agent":agent,"model":"fake","seconds":0.01,"prompt_version":"test0001","input_tokens":10,"output_tokens":10})
    if "Contract Risk" in prompt:
        return ({"ld_cap_pct":f(10,"percent",3,"capped at 10 percent"),"price_variation_clause":{"present":False,"page":3,"quote":"No price variation or price adjustment shall be payable during the contract period."},"payment_terms_days":f(45,"days",3,"within 45 days of certification"),"mobilisation_advance_pct":f(0,"percent",3,"No mobilisation advance shall be paid."),"performance_security_pct":f(5,"percent",3,"Performance security shall be 5 percent of contract value."),"retention_pct":f(3,"percent",3,"Retention money shall be 3 percent of each running account bill."),"defect_liability_months":f(12,"months",3,"Defect liability period shall be 12 months."),"arbitration":{"present":True,"page":3,"quote":"Disputes shall be referred to arbitration under the applicable arbitration law."}},{"agent":agent,"model":"fake","seconds":0.01,"prompt_version":"test0001","input_tokens":10,"output_tokens":10})
    return ({"recommendation":"COMMITTEE_REVIEW","summary":"Synthetic test memo","key_reasons":["Synthetic only"],"risks":[],"open_questions":[],"memo_markdown":"# Bid/No-Bid Memo\n\nSynthetic test only."},{"agent":agent,"model":"fake","seconds":0.01,"prompt_version":"test0001","input_tokens":10,"output_tokens":10})
def test_end_to_end_synthetic(monkeypatch,tmp_path):
    import storage
    monkeypatch.setattr(storage,"CASES",tmp_path/"cases");monkeypatch.setattr(storage,"DATA",tmp_path)
    source=(ROOT/"samples/SYNTHETIC_test_tender.txt").read_bytes()
    c=run_pipeline(source,"SYNTHETIC_test_tender.txt",llm=fake_llm,original_bytes=source)
    assert c["route"]["route"] in {"COMMITTEE_REVIEW","NEEDS_HUMAN_REVIEW","AUTO_NO_BID"}
    assert c["llm_calls"] in (2,3)
    assert (tmp_path/"cases"/c["case_id"]/"case.json").exists()
