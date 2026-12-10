"""
ETL configuration: source files, column positions, English field names,
original Azerbaijani labels, units and measure types.

Column positions refer to the 0-based column index in the first worksheet of each
original CBAR workbook. They were verified manually against the bilingual
header rows during the data audit (see docs/data_audit.md).

measure_type:
    flow  - value recorded during the month (sum to get annual totals)
    stock - end-of-period level (take December / last month for annual values)
    ratio - CBAR-computed ratio or average (never summed)
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
PROCESSED = ROOT / "data" / "processed"
EXTERNAL = ROOT / "data" / "external"

ACCESS_DATE = "2026-12-09"

# ---------------------------------------------------------------------------
# Table 4.5 - Payment card transactions (CBAR)
# ---------------------------------------------------------------------------
CARD_TXN = {
    "file": "cbar_payment_card_transactions.xlsx",
    "table": "CBAR Table 4.5",
    "dataset_code": "card_txn",
    "data_start_row": 15,
    "columns": {
        # idx: (field, english_label, azerbaijani_label, unit, measure_type)
        1: ("cards_total", "Number of payment cards, total (end of period)", "Ödəniş kartlarının ümumi sayı", "thousand cards", "stock"),
        2: ("cards_contactless", "of which contactless cards", "ö cümlədən təmassız", "thousand cards", "stock"),
        3: ("debit_cards_social", "Debit cards - social", "Debet kartları - Sosial kartlar", "thousand cards", "stock"),
        4: ("debit_cards_salary", "Debit cards - salary", "Debet kartları - Əməkhaqqı kartları", "thousand cards", "stock"),
        5: ("debit_cards_other", "Debit cards - other", "Debet kartları - Digər", "thousand cards", "stock"),
        6: ("credit_cards", "Credit cards", "Kredit kartları", "thousand cards", "stock"),
        7: ("txn_all_count", "All card transactions - number", "Debet və kredit kartları ilə əməliyyatların sayı", "thousand transactions", "flow"),
        8: ("txn_all_value", "All card transactions - value", "Debet və kredit kartları ilə əməliyyatların həcmi", "million AZN", "flow"),
        9: ("dom_cash_atm_count", "Domestic cash withdrawals via ATM - number", "Ölkə daxili: nağd pulun çıxarılması - bankomat", "thousand transactions", "flow"),
        10: ("dom_cash_atm_value", "Domestic cash withdrawals via ATM - value", "Ölkə daxili: nağd pulun çıxarılması - bankomat", "million AZN", "flow"),
        11: ("dom_cash_pos_count", "Domestic cash withdrawals via POS - number", "Ölkə daxili: nağd pulun çıxarılması - POS", "thousand transactions", "flow"),
        12: ("dom_cash_pos_value", "Domestic cash withdrawals via POS - value", "Ölkə daxili: nağd pulun çıxarılması - POS", "million AZN", "flow"),
        13: ("dom_noncash_atm_count", "Domestic non-cash payments via ATM - number", "Ölkə daxili: nağdsız ödənişlər - bankomat", "thousand transactions", "flow"),
        14: ("dom_noncash_atm_value", "Domestic non-cash payments via ATM - value", "Ölkə daxili: nağdsız ödənişlər - bankomat", "million AZN", "flow"),
        15: ("dom_noncash_pos_count", "Domestic non-cash payments via POS - number", "Ölkə daxili: nağdsız ödənişlər - POS", "thousand transactions", "flow"),
        16: ("dom_noncash_pos_value", "Domestic non-cash payments via POS - value", "Ölkə daxili: nağdsız ödənişlər - POS", "million AZN", "flow"),
        17: ("dom_noncash_pos_contactless_count", "of which contactless POS - number", "o cümlədən təmassız POS", "thousand transactions", "flow"),
        18: ("dom_noncash_pos_contactless_value", "of which contactless POS - value", "o cümlədən təmassız POS", "million AZN", "flow"),
        19: ("dom_noncash_online_count", "Domestic payments via websites, mobile apps and other e-networks - number", "İnternet səhifə, mobil tətbiq və digər elektron şəbəkə", "thousand transactions", "flow"),
        20: ("dom_noncash_online_value", "Domestic payments via websites, mobile apps and other e-networks - value", "İnternet səhifə, mobil tətbiq və digər elektron şəbəkə", "million AZN", "flow"),
        21: ("dom_ecom_goods_count", "of which e-commerce payment for goods - number", "elektron ticarət vasitəsilə malın dəyərinin ödənilməsi", "thousand transactions", "flow"),
        22: ("dom_ecom_goods_value", "of which e-commerce payment for goods - value", "elektron ticarət vasitəsilə malın dəyərinin ödənilməsi", "million AZN", "flow"),
        23: ("dom_ecom_services_count", "of which e-commerce payment for works/services - number", "elektron ticarət vasitəsilə iş və ya xidmətlərin dəyərinin ödənilməsi", "thousand transactions", "flow"),
        24: ("dom_ecom_services_value", "of which e-commerce payment for works/services - value", "elektron ticarət vasitəsilə iş və ya xidmətlərin dəyərinin ödənilməsi", "million AZN", "flow"),
        25: ("dom_card_to_card_count", "of which transfers to another payment card - number", "digər ödəniş kartına vəsaitin köçürülməsi", "thousand transactions", "flow"),
        26: ("dom_card_to_card_value", "of which transfers to another payment card - value", "digər ödəniş kartına vəsaitin köçürülməsi", "million AZN", "flow"),
        27: ("dom_noncash_selfservice_count", "Domestic payments via self-service terminals - number", "Özünəxidmət terminalları vasitəsilə", "thousand transactions", "flow"),
        28: ("dom_noncash_selfservice_value", "Domestic payments via self-service terminals - value", "Özünəxidmət terminalları vasitəsilə", "million AZN", "flow"),
        29: ("abroad_total_count", "Transactions outside the country - number", "Ölkəxarici əməliyyatlar - cəmi", "thousand transactions", "flow"),
        30: ("abroad_total_value", "Transactions outside the country - value", "Ölkəxarici əməliyyatlar - cəmi", "million AZN", "flow"),
        31: ("abroad_cash_count", "Abroad cash withdrawals - number", "Ölkəxarici: nağd pulun çıxarılması", "thousand transactions", "flow"),
        32: ("abroad_cash_value", "Abroad cash withdrawals - value", "Ölkəxarici: nağd pulun çıxarılması", "million AZN", "flow"),
        33: ("abroad_noncash_count", "Abroad non-cash payments - number", "Ölkəxarici: nağdsız ödənişlər", "thousand transactions", "flow"),
        34: ("abroad_noncash_value", "Abroad non-cash payments - value", "Ölkəxarici: nağdsız ödənişlər", "million AZN", "flow"),
        35: ("debit_txn_count", "Debit card transactions - number", "Debet kartları ilə əməliyyatların sayı", "thousand transactions", "flow"),
        36: ("debit_txn_value", "Debit card transactions - value", "Debet kartları ilə əməliyyatların həcmi", "million AZN", "flow"),
        43: ("debit_dom_online_count", "Debit cards: domestic online/e-network payments - number", "Debet: İnternet, mobil tətbiq", "thousand transactions", "flow"),
        44: ("debit_dom_online_value", "Debit cards: domestic online/e-network payments - value", "Debet: İnternet, mobil tətbiq", "million AZN", "flow"),
        53: ("credit_txn_count", "Credit card transactions - number", "Kredit kartları ilə əməliyyatların sayı", "thousand transactions", "flow"),
        54: ("credit_txn_value", "Credit card transactions - value", "Kredit kartları ilə əməliyyatların həcmi", "million AZN", "flow"),
        61: ("credit_dom_online_count", "Credit cards: domestic online/e-network payments - number", "Kredit: İnternet, mobil tətbiq", "thousand transactions", "flow"),
        62: ("credit_dom_online_value", "Credit cards: domestic online/e-network payments - value", "Kredit: İnternet, mobil tətbiq", "million AZN", "flow"),
    },
}

# ---------------------------------------------------------------------------
# Table 4.6 - Payment cards and terminals usage ratios (CBAR)
# ---------------------------------------------------------------------------
TERMINALS = {
    "file": "cbar_payment_cards_terminals.xlsx",
    "table": "CBAR Table 4.6",
    "dataset_code": "terminals",
    "data_start_row": 9,
    "columns": {
        1: ("people_per_atm", "Population per ATM", "Bir terminala düşən əhalinin sayı - Bankomatlar", "thousand persons", "ratio"),
        2: ("people_per_pos", "Population per POS terminal", "Bir terminala düşən əhalinin sayı - POS-terminallar", "thousand persons", "ratio"),
        3: ("people_per_pos_trade", "Population per POS terminal in trade and services", "o c.: POS-terminallar ticarət və xidmətdə", "thousand persons", "ratio"),
        4: ("ops_per_1000_cards_count", "Monthly average operations per 1,000 cards - number", "1000 ödəniş kartına düşən əməliyyatların orta aylıq sayı", "transactions", "ratio"),
        5: ("ops_per_1000_cards_value", "Monthly average operations per 1,000 cards - value", "1000 ödəniş kartına düşən əməliyyatların orta aylıq həcmi", "AZN", "ratio"),
        6: ("ops_per_atm_count", "Monthly average operations per ATM - number", "Bir bankomata düşən əməliyyatların orta aylıq sayı", "transactions", "ratio"),
        7: ("ops_per_atm_value", "Monthly average operations per ATM - value", "Bir bankomata düşən əməliyyatların orta aylıq həcmi", "AZN", "ratio"),
        8: ("avg_atm_txn_value", "Average value of one ATM operation", "Bankomat üzrə bir əməliyyatın orta həcmi", "AZN", "ratio"),
        9: ("ops_per_pos_count", "Monthly average operations per POS terminal - number", "Bir POS-terminala düşən əməliyyatların orta aylıq sayı", "transactions", "ratio"),
        10: ("ops_per_pos_trade_count", "Monthly average operations per trade/service POS - number", "o c.: ticarət və xidmətdə - sayı", "transactions", "ratio"),
        # NOTE: the English header of column 11 says "thousand manat" but the
        # Azerbaijani header says "manat" and the arithmetic (ops x average value)
        # confirms AZN. Unit corrected to AZN - see data audit, issue DQ-04.
        11: ("value_per_pos", "Monthly average value per POS terminal", "Bir POS-terminala düşən əməliyyatların orta aylıq həcmi", "AZN", "ratio"),
        12: ("value_per_pos_trade", "Monthly average value per trade/service POS", "o c.: ticarət və xidmətdə - həcmi", "AZN", "ratio"),
        13: ("avg_pos_txn_value", "Average value of one POS operation", "POS-terminallar üzrə bir əməliyyatın orta həcmi", "AZN", "ratio"),
        14: ("avg_pos_trade_txn_value", "Average value of one trade/service POS operation", "o c.: ticarət və xidmətdə", "AZN", "ratio"),
    },
}

# ---------------------------------------------------------------------------
# Table 4.7 - Bank accounts and electronic banking (CBAR)
# ---------------------------------------------------------------------------
ACCOUNTS = {
    "file": "cbar_bank_accounts_ebanking.xlsx",
    "table": "CBAR Table 4.7",
    "dataset_code": "accounts",
    "data_start_row": 12,
    "columns": {
        1: ("customers_total", "Number of bank customers (end of period)", "Bank müştərilərinin sayı", "persons", "stock"),
        2: ("customers_individuals", "Customers - individuals", "fiziki şəxslər", "persons", "stock"),
        3: ("customers_entrepreneurs", "of which individual entrepreneurs", "ondan: sahibkarlıqla məşğul olanlar", "persons", "stock"),
        4: ("customers_legal_entities", "Customers - legal entities", "hüquqi şəxslər", "persons", "stock"),
        5: ("accounts_total", "Number of customer accounts (end of period)", "Müştəri hesablarının sayı", "accounts", "stock"),
        6: ("accounts_current", "Current (transaction) accounts", "cari hesablar", "accounts", "stock"),
        7: ("accounts_credit", "Credit accounts", "kredit hesabları", "accounts", "stock"),
        8: ("accounts_deposit", "Deposit accounts", "depozit hesabları", "accounts", "stock"),
        9: ("current_acc_individuals", "Current accounts - individuals", "cari hesablardan: fiziki şəxslər", "accounts", "stock"),
        10: ("current_acc_entrepreneurs", "Current accounts - individual entrepreneurs", "ondan: sahibkarlıqla məşğul olanlar", "accounts", "stock"),
        11: ("current_acc_legal", "Current accounts - legal entities", "hüquqi şəxslər", "accounts", "stock"),
        12: ("internet_banking_count", "Internet banking operations - number", "internet bankçılıq - sayı", "thousand transactions", "flow"),
        13: ("internet_banking_value", "Internet banking operations - value", "internet bankçılıq - həcmi", "million AZN", "flow"),
        14: ("mobile_banking_count", "Mobile banking operations - number", "mobil bankçılıq - sayı", "thousand transactions", "flow"),
        15: ("mobile_banking_value", "Mobile banking operations - value", "mobil bankçılıq - həcmi", "million AZN", "flow"),
    },
}

# ---------------------------------------------------------------------------
# Table 4.12 - Electronic money expenditure transactions (CBAR)
# ---------------------------------------------------------------------------
EMONEY = {
    "file": "cbar_electronic_money.xlsx",
    "table": "CBAR Table 4.12",
    "dataset_code": "emoney",
    "data_start_row": 14,
    "columns": {
        1: ("emoney_total_count", "E-money expenditure transactions - number", "Elektron pul vasitəsilə məxaric əməliyyatlarının sayı", "thousand transactions", "flow"),
        2: ("emoney_total_value", "E-money expenditure transactions - value", "Elektron pul vasitəsilə məxaric əməliyyatlarının həcmi", "million AZN", "flow"),
        3: ("emoney_cash_count", "E-money cash withdrawals - number", "nağd pulun çıxarılması - sayı", "thousand transactions", "flow"),
        4: ("emoney_cash_value", "E-money cash withdrawals - value", "nağd pulun çıxarılması - həcmi", "million AZN", "flow"),
        5: ("emoney_terminal_count", "E-money non-cash via ATM/POS/kiosk - number", "Bankomatlar, POS-terminal və özünəxidmət terminalları", "thousand transactions", "flow"),
        6: ("emoney_terminal_value", "E-money non-cash via ATM/POS/kiosk - value", "Bankomatlar, POS-terminal və özünəxidmət terminalları", "million AZN", "flow"),
        7: ("emoney_online_count", "E-money non-cash via web/mobile/e-networks - number", "İnternet səhifə, mobil tətbiq və digər elektron şəbəkə", "thousand transactions", "flow"),
        8: ("emoney_online_value", "E-money non-cash via web/mobile/e-networks - value", "İnternet səhifə, mobil tətbiq və digər elektron şəbəkə", "million AZN", "flow"),
        9: ("emoney_ecom_count", "of which e-commerce payment for goods/works/services - number", "elektron ticarət vasitəsilə mal, iş və ya xidmətlərin ödənilməsi", "thousand transactions", "flow"),
        10: ("emoney_ecom_value", "of which e-commerce payment for goods/works/services - value", "elektron ticarət vasitəsilə mal, iş və ya xidmətlərin ödənilməsi", "million AZN", "flow"),
        11: ("emoney_transfer_count", "of which transfers to payment accounts/instruments - number", "ödəniş hesablarına və ödəniş alətlərinə vəsaitin köçürülməsi", "thousand transactions", "flow"),
        12: ("emoney_transfer_value", "of which transfers to payment accounts/instruments - value", "ödəniş hesablarına və ödəniş alətlərinə vəsaitin köçürülməsi", "million AZN", "flow"),
        13: ("emoney_other_count", "of which other transactions - number", "digər əməliyyatlar", "thousand transactions", "flow"),
        14: ("emoney_other_value", "of which other transactions - value", "digər əməliyyatlar", "million AZN", "flow"),
    },
}

# ---------------------------------------------------------------------------
# Table 2.64 - Electronic retail trade (State Statistical Committee)
# ---------------------------------------------------------------------------
ERETAIL = {
    "file": "stat_002_64_electronic_retail_trade.xls",
    "table": "SSC Table 2.64",
    "dataset_code": "eretail",
    "columns": {
        1: ("year", "Year", "İl", "year", "key"),
        2: ("eretail_turnover", "Electronic retail trade turnover", "Elektron pərakəndə ticarət dövriyyəsi", "thousand AZN", "flow"),
        3: ("eretail_volume_index", "Physical volume index vs previous year", "Əvvəlki ilə nisbətən fiziki həcm indeksi", "percent (prev. year = 100)", "ratio"),
        4: ("eretail_share_of_retail", "Share in total retail trade turnover", "Pərakəndə ticarət dövriyyəsinin həcmində xüsusi çəkisi", "percent", "ratio"),
    },
}

SOURCES = {
    "card_txn": "https://uploads.cbar.az/assets/790aacbd78f4ad80287ff7360.xlsx",
    "terminals": "https://uploads.cbar.az/assets/9347497631ca6e8aa61eed6b9.xlsx",
    "emoney": "https://uploads.cbar.az/assets/3a5fbf1579b8f2290912fc7b5.xlsx",
    "accounts": "https://uploads.cbar.az/assets/638c462b7ed4901d9c7666d50.xlsx",
    "eretail": "https://stat.gov.az/source/trade/az/002_64.xls",
}

ANALYSIS_START = "2020-01-01"
