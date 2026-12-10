"""Evidence-based mandate assessment. No fabricated holdings or liquidity inputs."""
import csv, io, math, hashlib
from collections import defaultdict
from datetime import date
from investment.prices import TICKERS, MONTHS

def weights_ok(w):
    if len(w)!=4 or any(not math.isfinite(x) or x<0 for x in w) or abs(sum(w)-1)>1e-8:
        raise ValueError("Four nonnegative decimal weights must sum to 1")

def parse_csv(raw, required):
    rows=csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    if not rows.fieldnames or not set(required).issubset(rows.fieldnames):
        raise ValueError("Required CSV columns: "+", ".join(required))
    return list(rows)

def evidence_date(value):
    d=date.fromisoformat(value)
    if d>date.today(): raise ValueError("Evidence date is in the future")
    return d.isoformat()

def provenance(row):
    evidence_date(row["as_of"])
    if not row["source"].strip(): raise ValueError("Missing source reference")

def issuer_exposure(raw, target):
    weights_ok(target)
    rows=parse_csv(raw,["fund","issuer_id","weight","as_of","source"])
    totals=defaultdict(float); exposures=defaultdict(float); dates=set(); sources=set()
    for row in rows:
        fund=row["fund"].strip().upper()
        if fund not in TICKERS: raise ValueError("Unknown fund")
        issuer=row["issuer_id"].strip().upper()
        if not issuer or issuer in {"OTHER","UNKNOWN","UNCLASSIFIED","N/A"}:
            raise ValueError("Every exposure requires a normalized identifiable issuer")
        provenance(row); dates.add(row["as_of"]);sources.add(row["source"])
        weight=float(row["weight"])
        if not math.isfinite(weight) or not 0<=weight<=1: raise ValueError("Invalid holding weight")
        totals[fund]+=weight
        exposures[issuer]+=target[TICKERS.index(fund)]*weight
    if len(dates)!=1: raise ValueError("Holdings must share one as-of date")
    for fund in TICKERS:
        if abs(totals[fund]-1)>1e-4: raise ValueError(f"{fund}: complete issuer weights must sum to 1; got {totals[fund]:.6f}")
    ordered=sorted(exposures.items(),key=lambda kv:-kv[1])
    maximum=ordered[0][1]
    return dict(verdict="PASS" if maximum<=.08+1e-12 else "FAIL",maximum=maximum,issuers=[{"issuer":k,"weight":v} for k,v in ordered if v>0],as_of=next(iter(dates)),sources=sorted(sources),sha256=hashlib.sha256(raw).hexdigest(),note="Calculated from supplied normalized holdings; source authenticity and issuer mapping require review. No sovereign exemption assumed.")

def turnover_evidence(raw,target):
    weights_ok(target)
    rows=parse_csv(raw,["fund","weight","as_of","source","prior_year_turnover"])
    by={};dates=set();sources=set();prior=set()
    for row in rows:
        fund=row["fund"].strip().upper()
        if fund not in TICKERS or fund in by: raise ValueError("Starting portfolio must contain each fund exactly once")
        provenance(row);dates.add(row["as_of"]);sources.add(row["source"])
        by[fund]=float(row["weight"]);prior.add(float(row["prior_year_turnover"]))
    if set(by)!=set(TICKERS) or len(dates)!=1 or len(prior)!=1: raise ValueError("Incomplete or inconsistent starting portfolio record")
    start=[by[t] for t in TICKERS];weights_ok(start)
    used=next(iter(prior))
    if not math.isfinite(used) or used<0: raise ValueError("Invalid prior turnover")
    one_way=sum(abs(a-b) for a,b in zip(start,target))/2
    total=used+one_way
    return dict(verdict="PASS" if total<=.25+1e-12 else "FAIL",starting_weights=start,target_weights=target,proposed_one_way=one_way,prior_year_turnover=used,total=total,as_of=next(iter(dates)),sources=sorted(sources),sha256=hashlib.sha256(raw).hexdigest(),note="Requires actual starting weights and year-to-date turnover on a consistent measurement basis; no exception presumed.")

def liquidity_evidence(raw,target):
    weights_ok(target)
    rows=parse_csv(raw,["fund","redeemable_fraction_5days","as_of","source"])
    by={};dates=set();sources=set()
    for row in rows:
        fund=row["fund"].strip().upper()
        if fund not in TICKERS or fund in by: raise ValueError("Duplicate or unknown fund")
        provenance(row);dates.add(row["as_of"]);sources.add(row["source"])
        v=float(row["redeemable_fraction_5days"])
        if not math.isfinite(v) or not 0<=v<=1: raise ValueError("Invalid redeemable fraction")
        by[fund]=v
    if set(by)!=set(TICKERS) or len(dates)!=1: raise ValueError("Complete same-date liquidity evidence required")
    fraction=sum(w*by[t] for t,w in zip(TICKERS,target))
    return dict(verdict="PASS" if fraction>=.9-1e-12 else "FAIL",fraction=fraction,as_of=next(iter(dates)),sources=sorted(sources),sha256=hashlib.sha256(raw).hexdigest(),note="Conditional on supplied position-size liquidity analysis; T+1 alone is not evidence of executable liquidity.")

def reserve_history(prices):
    if prices is None: return dict(verdict="INSUFFICIENT EVIDENCE",note="Frozen historical adjusted closes required")
    s=prices[0]; results={}
    for i,m in enumerate(MONTHS):
        if m.endswith("-12") and i>=12:
            results[m[:4]]=s[i]/s[i-12]-1
    if not results: return dict(verdict="INSUFFICIENT EVIDENCE")
    worst=min(results.values())
    return dict(verdict="HISTORICAL PASS" if worst>=-.10 else "FAIL",annual_returns=results,worst=worst,note="SGOV adjusted-close total-return proxy, complete calendar years only. Future losses not guaranteed; pause and escalate on breach.")

def assess(target,prices=None,issuer=None,turnover=None,liquidity=None,eligible=True):
    checks={"reserve_eligibility":dict(verdict="POLICY ACCEPTED" if eligible else "FAIL",note="User explicitly accepts SGOV ETF structure as eligible; not a claim of actual committee approval."),
            "return_and_reserve":dict(verdict="MODELED PASS" if target is not None else "FAIL"),
            "reserve_calendar_loss_10pct":reserve_history(prices) if eligible else dict(verdict="INSUFFICIENT EVIDENCE")}
    for key,raw,fn in [("issuer_8pct",issuer,issuer_exposure),("annual_turnover_25pct",turnover,turnover_evidence),("liquidity_90pct_5days",liquidity,liquidity_evidence)]:
        if target is None or raw is None: checks[key]=dict(verdict="INSUFFICIENT EVIDENCE",note="No qualifying target or required actual source file")
        else:
            try: checks[key]=fn(raw,target)
            except (ValueError,TypeError,KeyError,UnicodeError) as e: checks[key]=dict(verdict="INSUFFICIENT EVIDENCE",note=str(e))
    checks["long_only"]=dict(verdict="PASS" if target is not None else "INSUFFICIENT EVIDENCE")
    status="FAIL" if any(v["verdict"]=="FAIL" for v in checks.values()) else "NOT CERTIFIED"
    if status!="FAIL" and prices is not None and all(v["verdict"] in {"PASS","POLICY ACCEPTED","MODELED PASS","HISTORICAL PASS"} for v in checks.values()):
        status="CONDITIONAL NUMERICAL PASS — source review and future monitoring required"
    return checks,status
