"""Integrated decision engine; educational scenario, not a return forecast."""
import math
from investment.portfolio import covariance_matrix, portfolio_volatility, expected_return
from investment.evidence import load_snapshot, signal
from corporate import walmart_project1 as w
from investment.portfolio import search_portfolio, SLEEVES, CORRELATIONS

TICKERS=("SGOV","IEF","BND","VT")
OBJECTIVE=.065
RESERVE=.03

def evaluate(wacc=.075, terminal_g=.025, exposure=.01, cost=0., eligible=True, market=False, months=60, buffer=.005, current_weights=None):
    if not 0<=buffer<=.05 or months not in (36,60): raise ValueError('Invalid buffer or window')
    if not all(math.isfinite(x) for x in (wacc,terminal_g,exposure,cost)) or not 0<=exposure<=.05 or not 0<=cost<=.05:
        raise ValueError("Invalid scenario inputs")
    if not .03<=wacc<=.20 or not 0<=terminal_g<wacc:
        raise ValueError("Invalid discount assumptions")
    # The upstream module mutates globals during projection; serialize calls in app.
    base=w.dcf(w.fcff_by_year(w.project("base")),wacc,terminal_g)
    low=w.dcf(w.fcff_by_year(w.project("low")),wacc,terminal_g)
    if base["enterprise"]<=0: raise ValueError("Nonpositive base EV")
    # EV, not unresolved equity bridge. Relative operating downside, not stock return.
    severity=max(0.,min(1.,1-low["enterprise"]/base["enterprise"]))
    drag=exposure*severity
    if market:
        from investment.run import evaluate as historical
        # Re-estimate actual inputs directly; no dependence on a saved allocation.
        
        from statistics import mean,stdev,correlation
        prices,meta=load_snapshot()
        returns=[[y/x-1 for x,y in zip(s,s[1:])][-months:] for s in prices]
        sleeves=[dict(name=t,expected_return=12*mean(r),volatility=math.sqrt(12)*stdev(r)) for t,r in zip(TICKERS,returns)]
        corr=[[1. if i==j else correlation(returns[min(i,j)],returns[max(i,j)]) for j in range(4)] for i in range(4)]
    else:
        sleeves=[dict(s,name=t) for s,t in zip(SLEEVES,TICKERS)]
        corr=CORRELATIONS
    adjusted=[dict(s,expected_return=s["expected_return"]-cost-buffer-(drag if i==3 else 0)) for i,s in enumerate(sleeves)]
    flags=(eligible,False,False,False)
    baseline=search_portfolio([dict(s,expected_return=s["expected_return"]-cost-buffer) for s in sleeves],corr,OBJECTIVE,RESERVE,flags)
    stressed=search_portfolio(adjusted,corr,OBJECTIVE,RESERVE,flags)
    cov=covariance_matrix([s["volatility"] for s in sleeves],corr)
    def measures(weights):
        ret=expected_return(weights,[s["expected_return"] for s in adjusted])
        reserve=weights[0] if eligible else 0
        return dict(weights=weights,expected_return=ret,volatility=portfolio_volatility(weights,cov),reserve_eligible_weight=reserve,hurdle_pass=ret>=OBJECTIVE-1e-12,reserve_pass=reserve>=RESERVE-1e-12)
    benchmarks={"equal_weight":measures([.25]*4),"60_40":measures([0,0,.4,.6])}
    checks={"long_only":"PASS","return_and_reserve":"PASS (modeled only)" if stressed else "FAIL","issuer_8pct":"UNVERIFIED — requires look-through issuer holdings and interpretation","liquidity_90pct_5days":"UNVERIFIED — requires redemption evidence","reserve_calendar_loss_10pct":"UNVERIFIED — prospective loss cannot be guaranteed","annual_turnover_25pct":"UNVERIFIED — starting holdings absent"}
    if current_weights is not None and stressed:
        if len(current_weights)!=4 or any(not math.isfinite(x) or x<0 for x in current_weights) or abs(sum(current_weights)-1)>1e-8:raise ValueError("Invalid starting weights")
        turnover=sum(abs(a-b) for a,b in zip(current_weights,stressed["weights"]))/2
        checks["annual_turnover_25pct"]={"value":turnover,"verdict":"PASS" if turnover<=.25 else "FAIL"}
    return dict(benchmarks=benchmarks,mandate_checks=checks,full_mandate="NOT CERTIFIED",buffer=buffer,signal_12m=signal(prices,"2026-10","2026-11") if market else None,snapshot=meta if market else None,base_ev=base["enterprise"],low_ev=low["enterprise"],severity=severity,exposure=exposure,vt_drag=drag,vt_before=sleeves[3]["expected_return"],vt_after=adjusted[3]["expected_return"],baseline=baseline,stressed=stressed,mode="historical adjusted closes" if market else "course synthetic training inputs",months=months if market else None,action="Research only; defer live allocation",system="REVISE" if stressed is not None else "DEFER",wacc=wacc,terminal_g=terminal_g,cost=cost,eligible=eligible)

if __name__=="__main__":
    import argparse,json
    p=argparse.ArgumentParser()
    p.add_argument("--wacc",type=float,default=.075)
    p.add_argument("--exposure",type=float,default=.01)
    p.add_argument("--buffer",type=float,default=.005)
    p.add_argument("--market",action="store_true")
    p.add_argument("--months",type=int,choices=[36,60],default=60)
    p.add_argument("--no-reserve",action="store_true")
    a=p.parse_args()
    print(json.dumps(evaluate(wacc=a.wacc,exposure=a.exposure,market=a.market,months=a.months,buffer=a.buffer,eligible=not a.no_reserve),indent=2))
