"""Frozen data, dated signal, and transparent benchmark controls."""
import csv, hashlib, json, math
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from investment.prices import TICKERS, MONTHS, monthly_prices
ROOT=Path(__file__).resolve().parents[1]
SNAPSHOT=ROOT/"data"/"monthly_prices.csv"
META=ROOT/"data"/"snapshot.json"

def freeze():
    if SNAPSHOT.exists() or META.exists():
        raise ValueError("Snapshot already exists; preserve it rather than overwriting")
    series=[monthly_prices(t) for t in TICKERS]
    SNAPSHOT.parent.mkdir(exist_ok=True)
    with SNAPSHOT.open("x",newline="") as f:
        writer=csv.writer(f);writer.writerow(["month",*TICKERS])
        writer.writerows(zip(MONTHS,*series))
    META.write_text(json.dumps(dict(retrieved_utc=datetime.now(timezone.utc).isoformat(),source="Yahoo Finance chart adjusted close",currency="USD",sha256=hashlib.sha256(SNAPSHOT.read_bytes()).hexdigest(),historical_vintage_verified=False),indent=2))
    return load_snapshot()

def load_snapshot():
    meta=json.loads(META.read_text())
    if hashlib.sha256(SNAPSHOT.read_bytes()).hexdigest()!=meta["sha256"]:
        raise ValueError("Snapshot hash mismatch")
    with SNAPSHOT.open(newline="") as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=["month",*TICKERS]:raise ValueError("Wrong columns")
        rows=list(reader)
    if tuple(r["month"] for r in rows)!=MONTHS:raise ValueError("Invalid month sequence")
    series=tuple(tuple(float(r[t]) for r in rows) for t in TICKERS)
    if any(not math.isfinite(v) or v<=0 for s in series for v in s):raise ValueError("Invalid price")
    return series,meta

def signal(prices, observation_month, available_month):
    """12-month VT total-return proxy; usable only after the observed month ends.
    Retrospective unless a genuine historical vintage is independently available."""
    i=MONTHS.index(observation_month)
    if i<12 or available_month<=observation_month:raise ValueError("Insufficient history or premature signal")
    return prices[3][i]/prices[3][i-12]-1

if __name__=="__main__":
    _,meta=freeze()
    print(json.dumps(meta,indent=2))
