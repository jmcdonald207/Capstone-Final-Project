"""Simultaneous constrained minimum variance; no substitute evidence.
Continuous convex QP (SLSQP) with LP feasibility and independent 1% grid check.
"""
from investment.compliance import issuer_exposure, turnover_evidence, liquidity_evidence, reserve_history

def optimize_full(returns,cov,prices,issuer,turnover,liquidity,eligible,objective=.065,reserve=.03):
    missing=[name for name,value in (("historical prices",prices),("issuer holdings",issuer),("starting holdings and YTD turnover",turnover),("five-day liquidity",liquidity)) if value is None]
    if missing: return dict(status="INSUFFICIENT EVIDENCE",missing=missing,portfolio=None)
    import numpy as np
    from scipy.optimize import linprog,minimize,LinearConstraint
    try:
        basis=np.eye(4).tolist()
        holdings=[issuer_exposure(issuer,w) for w in basis]
        liquidity_rows=[liquidity_evidence(liquidity,w) for w in basis]
        turn=turnover_evidence(turnover,basis[0])
        dates={turn["as_of"],holdings[0]["as_of"],liquidity_rows[0]["as_of"]}
        if len(dates)!=1: raise ValueError("Holdings, turnover and liquidity must share the same decision-date snapshot.")
        if next(iter(dates)) < "2026-10-31": raise ValueError("Mandate evidence predates the historical estimation cutoff.")
        names=sorted({v["issuer"] for r in holdings for v in r["issuers"]})
        maps=[{v["issuer"]:v["weight"] for v in r["issuers"]} for r in holdings]
        H=np.array([[m.get(n,0.) for m in maps] for n in names])
        # Rows below cap in every fund cannot breach in any convex combination.
        H=H[np.max(H,axis=1)>.08]
        L=np.array([r["fraction"] for r in liquidity_rows])
        start=np.array(turn["starting_weights"]); used=turn["prior_year_turnover"]
        history=reserve_history(prices)
        mu=np.asarray(returns,dtype=float); C=np.asarray(cov,dtype=float)
        if mu.shape!=(4,) or C.shape!=(4,4) or not np.isfinite(mu).all() or not np.isfinite(C).all() or not np.allclose(C,C.T) or np.linalg.eigvalsh(C).min() < -1e-10:
            raise ValueError("Invalid returns or covariance")
    except (ValueError,TypeError,KeyError,UnicodeError) as e:
        return dict(status="INSUFFICIENT EVIDENCE",missing=[str(e)],portfolio=None)
    if not eligible or history["verdict"]!="HISTORICAL PASS" or used>.25:
        return dict(status="INFEASIBLE",reason="Reserve eligibility, historical loss screen or already-incurred turnover fails.",portfolio=None)
    # Variables x=(four weights, four absolute-trade auxiliaries).
    # LP and QP share linear inequalities A x <= b.
    A=[]; b=[]
    def add(w,aux,limit): A.append([*w,*aux]); b.append(limit)
    z=[0.]*4
    add([-1,0,0,0],z,-reserve)
    add(-L,z,-.90)
    for row in H: add(row,z,.08)
    for i in range(4):
        e=np.eye(4)[i]
        add(e,-e,start[i]);add(-e,-e,-start[i])
    add(z,[1]*4,2*(.25-used))
    A0=np.array(A); b0=np.array(b)
    eq=np.array([[1,1,1,1,0,0,0,0.]])
    bounds=[(0,1)]*8
    def lp(c,A,b): return linprog(c,A_ub=A,b_ub=b,A_eq=eq,b_eq=[1.],bounds=bounds,method="highs")
    maxret=lp(np.r_[-mu,np.zeros(4)],A0,b0)
    if maxret.status==2: return dict(status="INFEASIBLE",reason="Issuer, reserve, liquidity and turnover constraints conflict even without return hurdle.",portfolio=None)
    if not maxret.success: return dict(status="SOLVER ERROR",reason=maxret.message,portfolio=None)
    highest=float(mu@maxret.x[:4])
    add(-mu,z,-objective)
    A=np.array(A); b=np.array(b)
    feasible=lp(np.zeros(8),A,b)
    if feasible.status==2: return dict(status="INFEASIBLE",reason="Return hurdle exceeds feasible return under remaining constraints.",maximum_return=highest,portfolio=None)
    if not feasible.success: return dict(status="SOLVER ERROR",reason=feasible.message,portfolio=None)
    # Independent 1% grid search; avoid materializing all issuer cross-products.
    grid_best=None; counts=dict(total=0,return_pass=0,reserve_pass=0,turnover_pass=0,liquidity_pass=0,issuer_pass=0,all_pass=0)
    for i in range(101):
        G=np.array([(i,j,k,100-i-j-k) for j in range(101-i) for k in range(101-i-j)],dtype=float)/100
        counts["total"]+=len(G)
        r=G@mu>=objective-1e-10; s=G[:,0]>=reserve-1e-10
        t=np.abs(G-start).sum(axis=1)/2+used<=.25+1e-10
        l=G@L>=.90-1e-10
        q=np.ones(len(G),dtype=bool)
        for row in H: q &= G@row<=.08+1e-10
        for key,mask in [("return_pass",r),("reserve_pass",s),("turnover_pass",t),("liquidity_pass",l),("issuer_pass",q)]: counts[key]+=int(mask.sum())
        G=G[r&s&t&l&q]; counts["all_pass"]+=len(G)
        if len(G):
            variances=np.einsum("ij,jk,ik->i",G,C,G)
            idx=int(np.argmin(variances)); v=float(variances[idx])
            if grid_best is None or v<grid_best[0]: grid_best=(v,G[idx])
    result=minimize(lambda x: float(x[:4]@C@x[:4]),feasible.x,jac=lambda x: np.r_[2*C@x[:4],np.zeros(4)],method="SLSQP",bounds=bounds,constraints=[LinearConstraint(eq,1.,1.),LinearConstraint(A,-np.inf,b)],options={"ftol":1e-12,"maxiter":1000})
    if not result.success or np.max(A@result.x-b)>1e-8 or abs(sum(result.x[:4])-1)>1e-8:
        return dict(status="SOLVER ERROR",reason=result.message,maximum_return=highest,grid_counts=counts,portfolio=None)
    w=result.x[:4].tolist()
    # Recheck original evidence functions with final weights, rather than trusting solver flags.
    checks=[issuer_exposure(issuer,w),turnover_evidence(turnover,w),liquidity_evidence(liquidity,w)]
    if any(c["verdict"]!="PASS" for c in checks) or mu@w<objective-1e-10 or w[0]<reserve-1e-10:
        return dict(status="SOLVER ERROR",reason="Final strict independent evidence check failed (possible numerical boundary).",grid_counts=counts,portfolio=None)
    variance=float(np.asarray(w)@C@np.asarray(w))
    if grid_best is not None and variance>grid_best[0]+1e-8:
        return dict(status="SOLVER ERROR",reason="Continuous solution worse than independent grid.",grid_counts=counts,portfolio=None)
    slacks={"return":float(mu@w-objective),"reserve":w[0]-reserve,"issuer":.08-checks[0]["maximum"],"turnover":.25-checks[1]["total"],"liquidity":checks[2]["fraction"]-.90}
    return dict(status="CONDITIONAL NUMERICAL PASS",portfolio=dict(weights=w,expected_return=float(mu@w),volatility=float(np.sqrt(max(0,variance))),reserve_eligible_weight=w[0]),maximum_return=highest,grid_counts=counts,grid_best=None if grid_best is None else dict(weights=grid_best[1].tolist(),volatility=float(np.sqrt(max(0,grid_best[0])))),constraint_slack=slacks,binding=[k for k,v in slacks.items() if abs(v)<1e-6],evidence_as_of=next(iter(dates)),note="Conditional on source authenticity, issuer mapping, and liquidity evidence valid for every candidate size; historical loss screen is not a guarantee.")
