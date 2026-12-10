"""
data_validation.py
==================
Python-side validation of the clean and processed layers (mirrors sql/data_validation.sql).
Prints PASS / WARN / FAIL per check and exits non-zero on any FAIL.

Run:  python scripts/data_validation.py
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

import etl_config as cfg

C, P = cfg.CLEAN, cfg.PROCESSED
results = []


def check(cid, name, failing, warn_ok=False, detail=""):
    status = "PASS" if failing == 0 else ("WARN" if warn_ok else "FAIL")
    results.append((cid, name, failing, status, detail))


def main() -> int:
    card = pd.read_csv(C / "card_transactions_monthly.csv", parse_dates=["date"])
    term = pd.read_csv(C / "cards_terminals_ratios_monthly.csv", parse_dates=["date"])
    acc = pd.read_csv(C / "bank_accounts_ebanking_monthly.csv", parse_dates=["date"])
    em = pd.read_csv(C / "electronic_money_monthly.csv", parse_dates=["date"])
    er = pd.read_csv(C / "electronic_retail_trade_annual.csv")
    panel = pd.read_csv(P / "analytical_monthly_panel.csv", parse_dates=["date"])

    for name, df in [("card", card), ("terminals", term), ("accounts", acc), ("emoney", em)]:
        full = pd.date_range(df.date.min(), df.date.max(), freq="MS")
        check(f"P01-{name}", f"{name}: continuous monthly index, no duplicates",
              int(len(full.difference(df.date)) + df.date.duplicated().sum()))

    flows = [c for c in card.columns if c.endswith(("_value", "_count"))]
    check("P02", "card flows non-negative", int((card[flows] < 0).sum().sum()))

    c = card[card.date >= "2016-01-01"].fillna(0)
    parts = c[["dom_cash_atm_value", "dom_cash_pos_value", "dom_noncash_atm_value", "dom_noncash_pos_value",
               "dom_noncash_online_value", "dom_noncash_selfservice_value", "abroad_total_value"]].sum(axis=1)
    check("P03", "card value identity within 0.01%", int(((c.txn_all_value - parts).abs() > 1e-4 * c.txn_all_value).sum()))

    on = card[card.date >= "2022-01-01"]
    gap = (on.dom_noncash_online_count - on[["dom_ecom_goods_count", "dom_ecom_services_count", "dom_card_to_card_count"]].sum(axis=1)).abs()
    check("P04", "online = goods + services + card-to-card (|gap| <= 1 thousand)", int((gap > 1).sum()))

    check("P05", "contactless POS <= POS", int((card.dom_noncash_pos_contactless_count > card.dom_noncash_pos_count).sum()))

    emp = (em.emoney_total_value - em[["emoney_cash_value", "emoney_terminal_value", "emoney_online_value"]].sum(axis=1)).abs()
    check("P06", "e-money components = total", int((emp > 0.01).sum()))

    cs = panel.cashless_share_value_pct
    check("P07", "cashless share within 0-100", int(((cs < 0) | (cs > 100)).sum()))

    rel = (panel.atm_count_est_pop / panel.atm_count_est_ops - 1).abs()
    check("P08", "ATM estimates agree within 5% (two derivations)", int((rel > 0.05).sum()), warn_ok=True,
          detail=f"max gap {rel.max():.1%}")

    check("P09", "e-retail share in range and turnover positive",
          int(((er.eretail_share_of_retail <= 0) | (er.eretail_share_of_retail > 100) | (er.eretail_turnover <= 0)).sum()))

    ann = pd.read_csv(P / "annual_summary.csv")
    check("P10", "2026 not flagged as a complete year", int(ann.loc[ann.year == 2026, "complete_year"].any()))

    eb = acc.loc[acc.date < "2022-01-01", ["internet_banking_value", "mobile_banking_value"]]
    check("P11", "no zero-filled e-banking values before 2022", int((eb == 0).sum().sum()))

    w = max(len(r[1]) for r in results)
    for cid, name, f, st, d in results:
        print(f"{cid:14s} {name:<{w}}  failing={f:<4d} {st}  {d}")
    fails = sum(r[3] == "FAIL" for r in results)
    print(f"\n{len(results)} checks: {sum(r[3]=='PASS' for r in results)} PASS, "
          f"{sum(r[3]=='WARN' for r in results)} WARN, {fails} FAIL")
    pd.DataFrame(results, columns=["check_id", "check", "failing", "status", "detail"]).to_csv(
        cfg.ROOT / "tests" / "python_validation_results.csv", index=False)
    return 1 if fails else 0


if __name__ == "__main__":
    np.seterr(all="ignore")
    sys.exit(main())
