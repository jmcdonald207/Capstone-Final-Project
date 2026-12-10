import json, threading
import streamlit as st
from engine import evaluate,TICKERS
from investment.evidence import SNAPSHOT, META, freeze, load_snapshot
from ai_review import prompt,guard,call_ai
st.set_page_config(page_title="Walmart × Portfolio | Capstone",layout="wide")
@st.cache_resource
def lock(): return threading.Lock()
st.title("Walmart × Meridian portfolio research")
st.caption("AI-assisted development using ChatGPT. Education, not investment advice. Research demonstration.")
st.warning("Walmart EV downside is a hypothetical stress input, not a forecast of VT returns. Historical mode uses frozen adjusted closes; synthetic mode is for demonstration only.")
with st.sidebar:
    ready=SNAPSHOT.exists() and META.exists()
    market=st.checkbox("Use frozen historical price snapshot",value=ready)
    if ready:
        st.caption("Saved historical snapshot found.")
    elif st.button("Download and freeze actual historical prices"):
        try:
            with st.spinner("Retrieving SGOV, IEF, BND and VT adjusted prices..."):
                freeze()
            st.session_state["historical_download_complete"]=True
            st.rerun()
        except Exception as e:
            st.error("Historical download failed: "+str(e))
    else:
        st.caption("Download once to enable actual historical inputs.")
    if st.session_state.get("historical_download_complete"):
        st.success("Historical snapshot saved.")
    months=st.selectbox("Monthly return window",[60,36])
    wacc=st.slider("WACC (%)",4.0,15.0,7.5,.5)/100
    g=st.slider("Terminal growth (%)",0.,3.5,2.5,.5)/100
    exposure=st.slider("Hypothetical VT exposure (%)",0.,5.,1.,.25)/100
    cost=st.slider("Annual cost (basis points)",0,100,0,10)/10000
    buffer=st.slider("Annual estimation buffer (basis points)",0,200,50,10)/10000
    eligible=st.checkbox("SGOV eligible for reserves (assumption)",True)
with st.sidebar.expander("Actual mandate evidence"):
    st.caption("Use normalized, source-dated CSV records. Do not enter guessed holdings. See docs/mandate-evidence.md.")
    issuer_file=st.file_uploader("Complete issuer holdings CSV",type="csv",key="issuer")
    turnover_file=st.file_uploader("Actual starting portfolio and YTD turnover CSV",type="csv",key="turnover")
    liquidity_file=st.file_uploader("Position-size five-day liquidity CSV",type="csv",key="liquidity")
if market and not ready:
    st.info("Download the historical snapshot first using the sidebar button, or select synthetic demonstration mode.")
    st.stop()
try:
    with lock(): r=evaluate(wacc,g,exposure,cost,eligible,market,months,buffer,issuer_evidence=issuer_file.getvalue() if issuer_file else None,turnover_record=turnover_file.getvalue() if turnover_file else None,liquidity_record=liquidity_file.getvalue() if liquidity_file else None)
except Exception as e:
    st.error("Evidence insufficient: "+str(e)); st.stop()
a,b,c=st.columns(3)
a.metric("Base EV (USD millions)",f"{r['base_ev']:,.0f}")
b.metric("Downside EV (USD millions)",f"{r['low_ev']:,.0f}")
c.metric("VT scenario drag (bp)",f"{r['vt_drag']*10000:.2f}")
st.write("Input basis:",r["mode"]," | Walmart fiscal base: Jan 31, 2026; forecast FY2027–31.")
st.subheader("WACC and common-equity reconciliation")
st.caption("January 2026 industry WACC: general retail 7.27%; grocery/food 7.24%. Default 7.50% includes an analyst-selected premium, not Walmart-specific WACC.")
st.markdown("[WACC rationale](https://github.com/jmcdonald207/Capstone-Final-Project/blob/main/docs/wacc-justification.md) | [Equity bridge](https://github.com/jmcdonald207/Capstone-Final-Project/blob/main/docs/equity-reconciliation.md)")
st.warning("Conditional proxies only: lease cash flow consistency and market NCI remain unresolved. Portfolio stress uses EV.")
st.dataframe([{"Scenario":k,"EV ($m)":round(v["enterprise"],2),"Cash ($m)":v["cash"],"Funded debt ($m)":v["funded_debt"],"Finance leases ($m)":v["finance_leases"],"NCI ($m)":v["nci"]+v["redeemable_nci"],"Adjusted equity ($m)":round(v["adjusted_equity_proxy"],2),"Original $/share":round(v["original_per_share"],2),"Adjusted $/share":round(v["adjusted_per_share"],2),"Diluted sensitivity":round(v["diluted_share_sensitivity"],2),"Excess cash sensitivity":round(v["excess_cash_sensitivity"],2)} for k,v in r["equity_bridges"].items()],hide_index=True)
for label,key in [("Unstressed mandate","baseline"),("Integrated stress","stressed")]:
    st.subheader(label)
    v=r[key]
    if v is None: st.error("FAIL — no qualifying grid allocation")
    else:
        st.success("PASS — modeled hurdle and reserve only")
        st.bar_chart(dict(zip(TICKERS,v["weights"])))
        st.write(f"Return {v['expected_return']:.2%} | Volatility {v['volatility']:.2%} | Reserve {v['reserve_eligible_weight']:.2%}")
st.subheader("Same-data comparisons (all under integrated stress and buffer)")
rows=[]
for label,v in [("Constrained",r["stressed"]),("Equal weight",r["benchmarks"]["equal_weight"]),("60/40",r["benchmarks"]["60_40"])]:
    if v:
        rows.append(dict(Portfolio=label,**{t:f"{w:.1%}" for t,w in zip(TICKERS,v["weights"])},Return=f"{v['expected_return']:.2%}",Volatility=f"{v['volatility']:.2%}",Reserve=f"{v['reserve_eligible_weight']:.2%}",Hurdle=v["expected_return"]>=.065-1e-12,Reserve_rule=v["reserve_eligible_weight"]>=.03-1e-12))
st.dataframe(rows,hide_index=True)
st.subheader("Original return/reserve candidate — "+r["full_mandate"])
st.dataframe([{"Requirement":k,"Status":v["verdict"],"Evidence / limitation":v.get("note","")} for k,v in r["mandate_checks"].items()],hide_index=True)
for k,v in r["mandate_checks"].items():
    with st.expander(k+" — evidence details"):
        if "issuers" in v:
            st.dataframe([{"Issuer":x["issuer"],"Portfolio exposure (%)":100*x["weight"]} for x in v["issuers"]],hide_index=True)
        st.json({a:b for a,b in v.items() if a!="issuers"})
st.caption("Evidence files are user-supplied; numerical checks are not independent authentication or actual committee approval.")
st.subheader("Simultaneous full-mandate optimization")
full=r["full_optimization"]
st.write("Status:",full["status"])
if full["portfolio"]:
    v=full["portfolio"]
    st.dataframe([{"ETF":t,"Weight (%)":100*w} for t,w in zip(TICKERS,v["weights"])],hide_index=True)
    st.write(f"Net modeled return {v['expected_return']:.2%} | Volatility {v['volatility']:.2%} | Reserves {v['reserve_eligible_weight']:.2%}")
    st.write("Binding constraints:",", ".join(full["binding"]) or "None within tolerance")
    st.dataframe([{"Constraint":k,"Slack (percentage points)":100*v} for k,v in full["constraint_slack"].items()],hide_index=True)
    st.write("Rechecked evidence:",r["full_optimization_status"])
    with st.expander("Full-optimized issuer, turnover and liquidity details"):
        for k,v in r["full_optimization_checks"].items():
            st.write(k)
            if "issuers" in v: st.dataframe(v["issuers"],hide_index=True)
            st.json({a:b for a,b in v.items() if a!="issuers"})
else:
    st.warning(full.get("reason","Missing: "+", ".join(full.get("missing",[]))))
if "maximum_return" in full: st.write(f"Maximum modeled return under non-return constraints: {full['maximum_return']:.2%}")
if "grid_counts" in full: st.dataframe([{"Screen":k,"1% grid candidates":v} for k,v in full["grid_counts"].items()],hide_index=True)
if full.get("grid_best"): st.write("Independent 1% grid minimum volatility:",f"{full['grid_best']['volatility']:.2%}")
st.caption("Grid counts are individual screens except all_pass. Continuous result is conditional; no live approval. Liquidity fractions must be valid across candidate sizes.")
if r["signal_12m"] is not None:
    st.write(f"VT trailing 12-month signal through October 2026: {r['signal_12m']:.2%}; retrospective, not verified historical vintage.")
    st.json(r["snapshot"])
    st.download_button("Download frozen price CSV",SNAPSHOT.read_bytes(),"monthly_prices.csv","text/csv")
    st.download_button("Download snapshot metadata",META.read_bytes(),"snapshot.json","application/json")
st.subheader("Decision")
st.write(r["action"]," | System:",r["system"])
st.download_button("Download scenario JSON",json.dumps(r,indent=2),"scenario.json")
st.subheader("Generative AI challenge")
st.code(prompt(r),language=None)
if st.button("Request AI challenge"):
    try:
        raw,obj=call_ai(r);st.session_state["raw"]=raw
    except Exception as e: st.error("API unavailable or rejected; use exact prompt and manual protocol. "+type(e).__name__)
raw=st.text_area("Paste exact AI response (manual fallback)",value=st.session_state.get("raw",""))
if raw:
    try:
        obj=guard(raw);st.json(obj)
        note=st.text_area("Independent verification / correction (human-authored)")
        st.download_button("Download challenge record",json.dumps({"prompt":prompt(r),"raw":raw,"guarded":obj,"human_verification":note},indent=2),"ai-challenge.json")
        st.info("Schema pass is not factual validation. No AI output changes portfolio weights.")
    except (ValueError,TypeError) as e: st.error("AI output rejected: "+str(e))
