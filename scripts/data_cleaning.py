"""
data_cleaning.py
================
Reproducible extraction and cleaning of the five official source workbooks.

* Reads the original files in data/raw/ (never modified).
* Parses the CBAR "year row + month rows" layout into a monthly time series.
* Keeps ONLY monthly observations; annual values are re-derived downstream
  (sum for flows, December value for stocks) because the annual rows in the
  source are not methodologically consistent (see DQ-03 in docs/data_audit.md).
* Writes one tidy, English-labelled CSV per dataset to data/clean/ plus a
  field translation map and a transformation log.

Run:  python scripts/data_cleaning.py
"""
from __future__ import annotations

import csv
import re
from datetime import datetime

import openpyxl
import pandas as pd
import xlrd

import etl_config as cfg

LOG: list[dict] = []
AZ_MONTHS = {
    "yanvar": 1, "fevral": 2, "mart": 3, "aprel": 4, "may": 5, "iyun": 6,
    "iyul": 7, "avqust": 8, "sentyabr": 9, "oktyabr": 10, "noyabr": 11, "dekabr": 12,
}


def log(dataset: str, step: str, detail: str, rows_affected: int | str = "") -> None:
    LOG.append({"timestamp": datetime.now().isoformat(timespec="seconds"), "dataset": dataset,
                "step": step, "detail": detail, "rows_affected": rows_affected})


def classify_date_cell(value) -> tuple[str, int | None]:
    """Return ('year', yyyy) | ('month', m) | ('other', None) for a column-A cell."""
    if value is None:
        return "other", None
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        v = int(value)
        if 1990 <= v <= 2100:
            return "year", v
        if 1 <= v <= 12:
            return "month", v
        return "other", None
    s = str(value).strip().lower().replace("*", "")
    if re.fullmatch(r"\d{4}", s):
        return "year", int(s)
    if re.fullmatch(r"\d{1,2}", s) and 1 <= int(s) <= 12:
        return "month", int(s)
    if s in AZ_MONTHS:
        return "month", AZ_MONTHS[s]
    return "other", None


def to_number(v):
    if v is None or (isinstance(v, str) and v.strip() in ("", "-", "–", "...")):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).replace(",", ".").replace(" ", ""))
    except ValueError:
        return None


def parse_cbar_monthly(spec: dict) -> pd.DataFrame:
    """Parse a CBAR workbook laid out as year header rows followed by month rows."""
    code = spec["dataset_code"]
    ws = openpyxl.load_workbook(cfg.RAW / spec["file"], data_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    log(code, "read", f"Read {len(rows)} worksheet rows from {spec['file']} ({spec['table']})", len(rows))

    current_year, records, skipped_annual, flagged = None, [], 0, []
    for i, row in enumerate(rows[spec["data_start_row"]:], start=spec["data_start_row"]):
        kind, val = classify_date_cell(row[0])
        if kind == "year":
            current_year = val
            if any(to_number(row[c]) is not None for c in spec["columns"]):
                skipped_annual += 1
            continue
        if kind != "month" or current_year is None:
            continue
        if str(row[0]).strip().endswith("*"):
            flagged.append(f"{current_year}-{val:02d}")
        rec = {"date": pd.Timestamp(year=current_year, month=val, day=1)}
        for c, (field, *_rest) in spec["columns"].items():
            rec[field] = to_number(row[c]) if c < len(row) else None
        records.append(rec)

    df = pd.DataFrame(records).sort_values("date").reset_index(drop=True)
    log(code, "parse", "Extracted monthly rows; year-header rows identified and excluded (annual values re-derived later)", len(df))
    log(code, "exclude_annual_rows", "Annual summary rows excluded from the monthly series", skipped_annual)
    if flagged:
        log(code, "footnote_flag", f"Rows marked with '*' in source (footnote): {', '.join(flagged)}", len(flagged))

    dup = df.duplicated("date").sum()
    if dup:
        df = df.drop_duplicates("date", keep="last")
    log(code, "duplicates", f"Duplicate month keys found and removed: {dup}", int(dup))

    value_cols = [c for c in df.columns if c != "date"]
    df = df.dropna(how="all", subset=value_cols)
    full = pd.date_range(df["date"].min(), df["date"].max(), freq="MS")
    gaps = full.difference(df["date"])
    log(code, "continuity", f"Monthly range {df['date'].min():%Y-%m} to {df['date'].max():%Y-%m}; missing months: {len(gaps)}", len(gaps))
    df.insert(1, "year", df["date"].dt.year)
    df.insert(2, "month", df["date"].dt.month)
    return df


def parse_eretail(spec: dict) -> pd.DataFrame:
    book = xlrd.open_workbook(cfg.RAW / spec["file"])
    sh = book.sheet_by_index(0)
    log("eretail", "read", f"Read {sh.nrows} rows x {sh.ncols} cols from {spec['file']} with xlrd (legacy .xls)", sh.nrows)
    recs = []
    for r in range(sh.nrows):
        vals = sh.row_values(r)
        y = to_number(vals[1]) if len(vals) > 1 else None
        if y and 1990 <= y <= 2100:
            recs.append({"year": int(y), "eretail_turnover": to_number(vals[2]),
                         "eretail_volume_index": to_number(vals[3]),
                         "eretail_share_of_retail": to_number(vals[4])})
    df = pd.DataFrame(recs).sort_values("year").reset_index(drop=True)
    log("eretail", "parse", f"Extracted annual observations {df.year.min()}-{df.year.max()}", len(df))
    return df


def write_translation_map(specs: list[dict]) -> None:
    out = cfg.CLEAN.parent / "field_translation_map.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["dataset_code", "source_table", "source_column_index", "field_name",
                    "english_label", "azerbaijani_label", "unit", "measure_type"])
        for s in specs:
            for idx, (field, en, az, unit, mtype) in s["columns"].items():
                w.writerow([s["dataset_code"], s["table"], idx, field, en, az, unit, mtype])


def main() -> None:
    cfg.CLEAN.mkdir(parents=True, exist_ok=True)
    specs = [cfg.CARD_TXN, cfg.TERMINALS, cfg.ACCOUNTS, cfg.EMONEY]
    outputs = {}
    for spec in specs:
        df = parse_cbar_monthly(spec)
        outputs[spec["dataset_code"]] = df

    # --- dataset-specific cleaning decisions -------------------------------
    acc = outputs["accounts"]
    # E-banking series start in 2022; earlier months are structurally empty, not zero.
    eb = ["internet_banking_count", "internet_banking_value", "mobile_banking_count", "mobile_banking_value"]
    n_pre = acc.loc[acc["date"] < "2022-01-01", eb].notna().sum().sum()
    log("accounts", "structural_missing", f"E-banking fields before 2022 are not collected (non-null cells found: {n_pre}); kept as NULL, never zero-filled")

    card = outputs["card_txn"]
    # Sub-components that start later are structurally missing before their start date.
    for col in ["dom_ecom_goods_value", "dom_noncash_selfservice_value", "dom_noncash_online_value", "cards_contactless"]:
        first = card.loc[card[col].notna(), "date"].min()
        log("card_txn", "series_start", f"{col} first reported in monthly data {first:%Y-%m}; earlier months left NULL (structurally missing)")

    outputs["card_txn"].to_csv(cfg.CLEAN / "card_transactions_monthly.csv", index=False, date_format="%Y-%m-%d")
    outputs["terminals"].to_csv(cfg.CLEAN / "cards_terminals_ratios_monthly.csv", index=False, date_format="%Y-%m-%d")
    outputs["accounts"].to_csv(cfg.CLEAN / "bank_accounts_ebanking_monthly.csv", index=False, date_format="%Y-%m-%d")
    outputs["emoney"].to_csv(cfg.CLEAN / "electronic_money_monthly.csv", index=False, date_format="%Y-%m-%d")

    er = parse_eretail(cfg.ERETAIL)
    er.to_csv(cfg.CLEAN / "electronic_retail_trade_annual.csv", index=False)

    for code, name in [("card_txn", "card_transactions_monthly.csv"), ("terminals", "cards_terminals_ratios_monthly.csv"),
                       ("accounts", "bank_accounts_ebanking_monthly.csv"), ("emoney", "electronic_money_monthly.csv")]:
        log(code, "write", f"Wrote data/clean/{name}", len(outputs[code]))
    log("eretail", "write", "Wrote data/clean/electronic_retail_trade_annual.csv", len(er))

    write_translation_map(specs + [cfg.ERETAIL])
    pd.DataFrame(LOG).to_csv(cfg.CLEAN.parent / "transformation_log.csv", index=False)
    print(f"Cleaning complete: {len(LOG)} log entries")
    for k, v in outputs.items():
        print(f"  {k:10s} {len(v):4d} months  {v['date'].min():%Y-%m} -> {v['date'].max():%Y-%m}")
    print(f"  eretail    {len(er):4d} years   {er.year.min()} -> {er.year.max()}")


if __name__ == "__main__":
    main()
