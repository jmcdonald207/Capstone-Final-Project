"""Conditional FY2026 common-equity reconciliation; USD millions."""
CASH=10727.0
SHORT_DEBT=6596.0
CURRENT_DEBT=3542.0
LONG_DEBT=34624.0
FINANCE_LEASES=856.0+5905.0
OPERATING_LEASES=1631.0+13941.0
NCI=6270.0
REDEEMABLE_NCI=293.0
SHARES=7972.402501
DILUTED_SHARES=8022.0
MIN_CASH=8000.0
INDUSTRY_WACC=.9264*.0754+.0736*.038
def reconcile(ev):
    debt=SHORT_DEBT+CURRENT_DEBT+LONG_DEBT
    original=ev+CASH-debt
    adjusted=original-FINANCE_LEASES-NCI-REDEEMABLE_NCI
    return dict(enterprise=ev,cash=CASH,short_debt=SHORT_DEBT,current_debt=CURRENT_DEBT,
                long_debt=LONG_DEBT,funded_debt=debt,finance_leases=FINANCE_LEASES,
                operating_leases_not_deducted=OPERATING_LEASES,nci=NCI,redeemable_nci=REDEEMABLE_NCI,
                shares=SHARES,original_equity_proxy=original,adjusted_equity_proxy=adjusted,
                original_per_share=original/SHARES,adjusted_per_share=adjusted/SHARES,
                diluted_share_sensitivity=adjusted/DILUTED_SHARES,
                excess_cash_sensitivity=(adjusted-MIN_CASH)/SHARES,
                status="CONDITIONAL PROXY: lease FCFF consistency and market NCI unresolved")
