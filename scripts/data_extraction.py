"""
data_extraction.py
==================
Downloads the five official source files into data/raw/ under the project's
standard file names. Requires internet access to uploads.cbar.az and stat.gov.az.

NOTE: In the original build environment these hosts were blocked by the network
policy, so the files were supplied manually by the author (verified copies of the
official downloads). This script is provided for reproducibility and has NOT been
executed successfully in that environment.

CBAR replaces file URLs when it republishes tables. If a URL returns 404, open
https://www.cbar.az/page-45/payment-cards and copy the new link for the table.

Usage:  python scripts/data_extraction.py [--force]
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import urllib.request

import etl_config as cfg

TARGETS = {
    "card_txn": "cbar_payment_card_transactions.xlsx",
    "terminals": "cbar_payment_cards_terminals.xlsx",
    "emoney": "cbar_electronic_money.xlsx",
    "accounts": "cbar_bank_accounts_ebanking.xlsx",
    "eretail": "stat_002_64_electronic_retail_trade.xls",
}


def sha256(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="overwrite existing files")
    args = ap.parse_args()
    cfg.RAW.mkdir(parents=True, exist_ok=True)
    failures = 0
    for code, fname in TARGETS.items():
        dest = cfg.RAW / fname
        if dest.exists() and not args.force:
            print(f"skip   {fname} (exists, sha256 {sha256(dest)})")
            continue
        url = cfg.SOURCES[code]
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research; portfolio project)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if len(data) < 5000:
                raise ValueError(f"suspiciously small download ({len(data)} bytes)")
            dest.write_bytes(data)
            print(f"ok     {fname} <- {url} ({len(data):,} bytes, sha256 {sha256(dest)})")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"FAILED {fname} <- {url}: {exc}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
