"""
build_metadata.py - writes data/data_dictionary.csv and data/source_register.csv.

The data dictionary covers every column of every clean and processed analytical
file: name, file, description, unit, type (source / derived / external), and the
derivation formula for derived fields.
"""
from pathlib import Path

import pandas as pd

import etl_config as cfg

ROOT = cfg.ROOT

DERIVED = {
    "card_cash_value": ("Domestic card cash withdrawals (ATM + POS)", "million AZN", "dom_cash_atm_value + dom_cash_pos_value"),
    "card_cash_count": ("Domestic card cash withdrawal operations", "thousand transactions", "dom_cash_atm_count + dom_cash_pos_count"),
    "card_noncash_value": ("Domestic non-cash card payments", "million AZN", "dom_noncash_atm + dom_noncash_pos + dom_noncash_online + dom_noncash_selfservice (values)"),
    "card_noncash_count": ("Domestic non-cash card operations", "thousand transactions", "same components as card_noncash_value (counts)"),
    "cashless_share_value_pct": ("Cashless share of domestic card value", "percent", "100 * card_noncash_value / (card_noncash_value + card_cash_value)"),
    "cashless_share_count_pct": ("Cashless share of domestic card operations", "percent", "100 * card_noncash_count / (card_noncash_count + card_cash_count)"),
    "card_purchase_value": ("Card purchases excluding P2P transfers (from 2022)", "million AZN", "noncash ATM + POS + e-com goods + e-com services + self-service"),
    "card_purchase_count": ("Card purchase operations excluding P2P (from 2022)", "thousand transactions", "as card_purchase_value, counts"),
    "purchase_to_cash_ratio_value": ("Card purchases per AZN of cash withdrawn", "ratio", "card_purchase_value / card_cash_value"),
    "pos_payment_to_cash_ratio_value": ("POS payments per AZN of cash withdrawn", "ratio", "dom_noncash_pos_value / card_cash_value"),
    "p2p_share_of_noncash_value_pct": ("Card-to-card transfers share of non-cash value", "percent", "100 * dom_card_to_card_value / card_noncash_value"),
    "card_ecom_value": ("Card e-commerce payments (goods + services, from 2022)", "million AZN", "dom_ecom_goods_value + dom_ecom_services_value"),
    "card_ecom_count": ("Card e-commerce operations (from 2022)", "thousand transactions", "dom_ecom_goods_count + dom_ecom_services_count"),
    "contactless_share_pos_count_pct": ("Contactless share of POS payments", "percent", "100 * dom_noncash_pos_contactless_count / dom_noncash_pos_count"),
    "contactless_card_share_pct": ("Contactless share of the card base", "percent", "100 * cards_contactless / cards_total"),
    "avg_cash_withdrawal_azn": ("Average cash withdrawal", "AZN", "1000 * card_cash_value / card_cash_count"),
    "avg_pos_payment_azn": ("Average POS payment", "AZN", "1000 * dom_noncash_pos_value / dom_noncash_pos_count"),
    "avg_ecom_payment_azn": ("Average card e-commerce payment", "AZN", "1000 * card_ecom_value / card_ecom_count"),
    "population_est": ("Population, monthly interpolation of WB mid-year values (ESTIMATE)", "persons", "linear interpolation of SP.POP.TOTL; held flat after 2025"),
    "atm_count_est_ops": ("ATM count, transaction-based ESTIMATE", "terminals", "(dom_cash_atm_count + dom_noncash_atm_count) * 1000 / ops_per_atm_count"),
    "pos_count_est_ops": ("POS count, transaction-based ESTIMATE", "terminals", "(dom_cash_pos_count + dom_noncash_pos_count) * 1000 / ops_per_pos_count"),
    "atm_count_est_pop": ("ATM count, population-based ESTIMATE", "terminals", "population_est / (people_per_atm * 1000)"),
    "pos_count_est_pop": ("POS count, population-based ESTIMATE", "terminals", "population_est / (people_per_pos * 1000)"),
    "atm_per_100k": ("ATMs per 100,000 people", "terminals", "100 / people_per_atm"),
    "pos_per_10k": ("POS terminals per 10,000 people", "terminals", "10 / people_per_pos"),
    "cards_per_capita": ("Payment cards per person", "cards", "cards_total * 1000 / population_est"),
    "credit_card_share_pct": ("Credit cards share of card base", "percent", "100 * credit_cards / cards_total"),
    "accounts_per_customer": ("Customer accounts per bank customer", "ratio", "accounts_total / customers_total"),
    "ebanking_value": ("Internet + mobile banking value", "million AZN", "internet_banking_value + mobile_banking_value"),
    "ebanking_count": ("Internet + mobile banking operations", "thousand transactions", "internet_banking_count + mobile_banking_count"),
    "mobile_share_ebanking_count_pct": ("Mobile share of e-banking operations", "percent", "100 * mobile_banking_count / ebanking_count"),
    "mobile_share_ebanking_value_pct": ("Mobile share of e-banking value", "percent", "100 * mobile_banking_value / ebanking_value"),
    "avg_mobile_txn_azn": ("Average mobile banking operation", "AZN", "1000 * mobile_banking_value / mobile_banking_count"),
    "avg_internet_txn_azn": ("Average internet banking operation", "AZN", "1000 * internet_banking_value / internet_banking_count"),
    "emoney_ecom_share_value_pct": ("E-commerce share of e-money spending", "percent", "100 * emoney_ecom_value / emoney_total_value"),
    "emoney_transfer_share_value_pct": ("Transfer share of e-money spending", "percent", "100 * emoney_transfer_value / emoney_total_value"),
    "retail_turnover_derived_mln": ("Total retail trade turnover, DERIVED ESTIMATE", "million AZN", "eretail_turnover / 1000 / (eretail_share_of_retail / 100)"),
    "retail_derivation_rel_error_pct": ("Max relative error of derived retail turnover from share rounding", "percent", "100 * 0.005 / eretail_share_of_retail"),
    "eretail_real_growth_pct": ("E-retail real growth", "percent", "eretail_volume_index - 100"),
    "eretail_nominal_growth_pct": ("E-retail nominal growth", "percent", "pct change of eretail_turnover"),
    "implied_eretail_deflator_pct": ("Implied e-retail price change", "percent", "(1+nominal)/(volume index/100) - 1"),
    "card_ecom_goods_to_eretail_ratio": ("Card e-com goods / official e-retail", "ratio", "dom_ecom_goods_value / eretail_turnover_mln"),
    "cpi_index_2020": ("CPI index, 2020 = 100 (annual average)", "index", "chained from FP.CPI.TOTL.ZG"),
    "card_noncash_value_real2020": ("Non-cash card value at 2020 prices", "million AZN (2020)", "card_noncash_value / cpi_index_2020 * 100"),
    "card_value_to_gdp_pct": ("Card turnover relative to nominal GDP (intensity, not a share)", "percent", "100 * txn_all_value / gdp_nominal_mln_azn"),
    "noncash_value_to_gdp_pct": ("Non-cash card value relative to nominal GDP", "percent", "100 * card_noncash_value / gdp_nominal_mln_azn"),
    "txn_all_value_real2020": ("Card turnover at 2020 prices", "million AZN (2020)", "txn_all_value / cpi_index_2020 * 100"),
    "eretail_turnover_mln": ("Electronic retail trade turnover", "million AZN", "eretail_turnover / 1000"),
    "eretail_per_capita_azn": ("E-retail turnover per person", "AZN", "eretail_turnover * 1000 / population"),
    "eretail_to_gdp_pct": ("E-retail turnover relative to GDP", "percent", "100 * eretail_turnover_mln / gdp_nominal_mln_azn"),
    "months_available": ("Number of monthly observations in the year", "months", "count of months"),
    "gdp_nominal_mln_azn": ("GDP, current prices (World Bank NY.GDP.MKTP.CN)", "million AZN", "external"),
    "gdp_real_growth_pct": ("Real GDP growth (NY.GDP.MKTP.KD.ZG)", "percent", "external"),
    "cpi_inflation_pct": ("CPI inflation, annual average (FP.CPI.TOTL.ZG)", "percent", "external"),
    "population": ("Population, total (SP.POP.TOTL)", "persons", "external"),
    "internet_users_pct": ("Internet users, % of population (IT.NET.USER.ZS)", "percent", "external"),
    "complete_year": ("Year has 12 monthly observations", "boolean", "months_available == 12"),
}


def main():
    rows = []
    tmap = pd.read_csv(ROOT / "data" / "field_translation_map.csv")
    src = {r.field_name: r for r in tmap.itertuples()}
    files = sorted((ROOT / "data" / "clean").glob("*.csv")) + sorted((ROOT / "data" / "processed").glob("*.csv"))
    for f in files:
        cols = pd.read_csv(f, nrows=2).columns
        for c in cols:
            base = c
            suffix = ""
            for sfx in ["_mom_pct", "_yoy_pct", "_roll3"]:
                if c.endswith(sfx):
                    base, suffix = c[: -len(sfx)], sfx
            if base in src and not suffix:
                r = src[base]
                rows.append([f.name, c, r.english_label, r.unit, "source", r.source_table, ""])
            elif base in DERIVED and not suffix:
                d = DERIVED[base]
                rows.append([f.name, c, d[0], d[1], "derived", "", d[2]])
            elif suffix:
                label = {"_mom_pct": "month-over-month % change", "_yoy_pct": "year-over-year % change",
                         "_roll3": "3-month rolling mean"}[suffix]
                rows.append([f.name, c, f"{base}: {label}", "percent" if "pct" in suffix else "as base", "derived", "", f"{label} of {base}"])
            else:
                rows.append([f.name, c, c.replace("_", " "), "", "key/other", "", ""])
    pd.DataFrame(rows, columns=["file", "field", "description", "unit", "field_type", "source_table", "derivation"]) \
        .to_csv(ROOT / "data" / "data_dictionary.csv", index=False)

    reg = [
        ("S01", "CBAR Table 4.5 - Payment card transactions", "Central Bank of the Republic of Azerbaijan", cfg.SOURCES["card_txn"], "Official primary", "monthly", "2008-2026-10", "data/raw/cbar_payment_card_transactions.xlsx"),
        ("S02", "CBAR Table 4.6 - Payment cards and terminals", "Central Bank of the Republic of Azerbaijan", cfg.SOURCES["terminals"], "Official primary", "monthly", "2009-2026-10", "data/raw/cbar_payment_cards_terminals.xlsx"),
        ("S03", "CBAR Table 4.12 - Electronic money transactions", "Central Bank of the Republic of Azerbaijan", cfg.SOURCES["emoney"], "Official primary", "monthly", "2026-01-2026-10", "data/raw/cbar_electronic_money.xlsx"),
        ("S04", "CBAR Table 4.7 - Bank accounts and electronic banking", "Central Bank of the Republic of Azerbaijan", cfg.SOURCES["accounts"], "Official primary", "monthly", "2009-12-2026-10", "data/raw/cbar_bank_accounts_ebanking.xlsx"),
        ("S05", "SSC Table 2.64 - Electronic retail trade", "State Statistical Committee of Azerbaijan", cfg.SOURCES["eretail"], "Official primary", "annual", "2013-2025", "data/raw/stat_002_64_electronic_retail_trade.xls"),
        ("S06", "World Bank WDI - GDP (NY.GDP.MKTP.CN), real growth (NY.GDP.MKTP.KD.ZG), CPI inflation (FP.CPI.TOTL.ZG), population (SP.POP.TOTL), internet users (IT.NET.USER.ZS)", "World Bank", "https://api.worldbank.org/v2/country/AZE/indicator/", "Official international", "annual", "2015-2025", "data/external/macro_azerbaijan_annual.csv"),
        ("S07", "World Bank Global Findex 2025 - account ownership (FX.OWN.TOTL.ZS), debit card ownership (fin2.t.d)", "World Bank", "https://api.worldbank.org/v2/country/AZE;GEO;KAZ;TUR/indicator/", "Official international survey", "survey waves", "2011-2024", "data/external/benchmark_findex_wdi.csv"),
        ("S08", "Cash in circulation M0 (CBAR data reported by news agencies)", "Trend, Report.az, Trading Economics (citing CBAR)", "see data/external/cash_m0_secondary.csv", "Secondary report of official data", "point values", "2025-10-2026-10", "data/external/cash_m0_secondary.csv"),
        ("S09", "Company websites, press releases, app stores, news (competitive intelligence)", "Various", "see data/external/competitive_intelligence.csv", "Public company / press", "point-in-time", "2025-2026", "data/external/competitive_intelligence.csv"),
        ("S10", "Vacancy: Data Analyst (Ecosystem Analytics), Bir", "hellojob.az copy of careers.bir.az/vacancies/9189", "https://www.hellojob.az/vakansiya/data-analyst-ecosystem-analytics-7890", "Job posting", "-", "posted 2026-07-17", "docs/vacancy_alignment.md"),
    ]
    pd.DataFrame(reg, columns=["source_id", "dataset", "publisher", "url", "source_type", "frequency", "coverage", "local_file"]) \
        .assign(access_date=cfg.ACCESS_DATE) \
        .to_csv(ROOT / "data" / "source_register.csv", index=False)
    print(f"data dictionary: {len(rows)} fields; source register: {len(reg)} sources")


if __name__ == "__main__":
    main()
