"""Guarded AI challenge: AI proposes a qualitative failure hypothesis, never weights."""
import json, os
ALLOWED={"source_vintage","exposure_assumption","reserve_eligibility","model_scope","annualization"}
def prompt(result):
    return "You are a skeptical model-risk reviewer. Given the following educational scenario, identify one non-obvious shared dependency or contradiction. Return JSON only with keys category (one of "+", ".join(sorted(ALLOWED))+"), hypothesis (text), verification (concrete independent check). Do not give allocation advice or numeric estimates. Evidence: "+json.dumps(result,allow_nan=False)
def guard(raw):
    obj=json.loads(raw)
    if not isinstance(obj,dict) or set(obj)!={"category","hypothesis","verification"} or obj["category"] not in ALLOWED:
        raise ValueError("Rejected AI schema/category")
    for k in ("hypothesis","verification"):
        if not isinstance(obj[k],str) or not 12<=len(obj[k])<=800:
            raise ValueError("Rejected AI text")
    return obj
def call_ai(result):
    from openai import OpenAI
    client=OpenAI(api_key=os.environ["GENAI_API_KEY"],base_url=os.environ["GENAI_BASE_URL"],timeout=30,max_retries=0)
    response=client.chat.completions.create(model=os.environ["GENAI_MODEL"],messages=[{"role":"user","content":prompt(result)}],temperature=0)
    raw=response.choices[0].message.content
    return raw,guard(raw)
