import json, threading
import streamlit as st
from engine import evaluate,TICKERS
from ai_review import prompt,guard,call_ai
st.set_page_config(page_title="Walmart × Portfolio | Capstone",layout="wide")
@st.cache_resource
def lock(): return threading.Lock()
st.title("Walmart × Meridian portfolio research")
st.caption("AI-assisted development using ChatGPT. Education, not investment advice. Student approval pending.")
st.warning("Walmart EV downside is a hypothetical stress input, not a forecast of VT returns. Default inputs are synthetic course values.")
with st.sidebar:
    market=st.checkbox("Use historical Yahoo adjusted closes (network required)")
    months=st.selectbox("Monthly return window",[60,36])
    wacc=st.slider("WACC (%)",4.0,15.0,7.5,.5)/100
    g=st.slider("Terminal growth (%)",0.,3.5,2.5,.5)/100
    exposure=st.slider("Hypothetical VT exposure (%)",0.,5.,1.,.25)/100
    cost=st.slider("Annual cost (basis points)",0,100,0,10)/10000
    eligible=st.checkbox("SGOV eligible for reserves (assumption)",True)
try:
    with lock(): r=evaluate(wacc,g,exposure,cost,eligible,market,months)
except Exception as e:
    st.error("Evidence insufficient: "+str(e)); st.stop()
a,b,c=st.columns(3)
a.metric("Base EV (USD millions)",f"{r['base_ev']:,.0f}")
b.metric("Downside EV (USD millions)",f"{r['low_ev']:,.0f}")
c.metric("VT scenario drag (bp)",f"{r['vt_drag']*10000:.2f}")
st.write("Input basis:",r["mode"]," | Walmart fiscal base: Jan 31, 2026; forecast FY2027–31.")
for label,key in [("Unstressed mandate","baseline"),("Integrated stress","stressed")]:
    st.subheader(label)
    v=r[key]
    if v is None: st.error("FAIL — no qualifying grid allocation")
    else:
        st.success("PASS — modeled hurdle and reserve only")
        st.bar_chart(dict(zip(TICKERS,v["weights"])))
        st.write(f"Return {v['expected_return']:.2%} | Volatility {v['volatility']:.2%} | Reserve {v['reserve_eligible_weight']:.2%}")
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
