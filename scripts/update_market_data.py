"""
update_market_data.py
=====================
One-command refresh after a new CBAR / SSC release.

    python scripts/update_market_data.py              # full refresh from data/raw/
    python scripts/update_market_data.py --download   # try to download raw files first
    python scripts/update_market_data.py --findex     # print the World Bank API calls to refresh benchmarks

Steps: (download) -> clean -> validate -> analytical layer -> metadata -> charts & statistics
-> Market Pulse PDF -> dashboard previews -> PostgreSQL reload (if `psql` and PG* env vars are
available) -> pytest.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable

FINDEX_INDICATORS = {
    "FX.OWN.TOTL.ZS": "Account ownership (% age 15+)",
    "fin2.t.d": "Owns a debit card (% age 15+)",
    "IT.NET.USER.ZS": "Individuals using the Internet (% of population)",
}


def run(cmd, cwd=ROOT, optional=False):
    print(f"\n>>> {' '.join(map(str, cmd))}")
    r = subprocess.run(cmd, cwd=cwd)
    if r.returncode != 0 and not optional:
        sys.exit(f"Step failed: {cmd}")
    return r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--findex", action="store_true")
    ap.add_argument("--skip-db", action="store_true")
    a = ap.parse_args()

    if a.findex:
        print("Refresh benchmark data with these World Bank API calls (JSON), then update data/external/benchmark_findex_wdi.csv:")
        for code in FINDEX_INDICATORS:
            src = "&source=28" if "." in code and code.islower() else ""
            print(f"  https://api.worldbank.org/v2/country/AZE;GEO;KAZ;TUR/indicator/{code}?format=json&per_page=200{src}")
        print("Also consider adding Findex digital-payment indicators (made or received a digital payment; "
              "digital merchant payment) from https://www.worldbank.org/en/publication/globalfindex/download-data")
        return

    s = ROOT / "scripts"
    if a.download:
        run([PY, s / "data_extraction.py", "--force"], optional=True)
    run([PY, s / "data_cleaning.py"], cwd=s)
    run([PY, s / "build_analytical_datasets.py"], cwd=s)
    run([PY, s / "data_validation.py"], cwd=s)
    run([PY, s / "build_metadata.py"], cwd=s)
    run([PY, s / "generate_visuals.py"])
    run([PY, s / "build_market_pulse.py"])
    run([PY, s / "build_dashboard_previews.py"])
    for f in ["dim_date", "dim_indicator", "fact_monthly_indicator", "analytical_monthly_panel", "annual_summary",
              "ecommerce_annual", "forecast_card_turnover", "ytd_comparison"]:
        shutil.copy(ROOT / "data" / "processed" / f"{f}.csv", ROOT / "power_bi" / "datasets")

    if not a.skip_db and shutil.which("psql") and os.environ.get("PGDATABASE"):
        for f in ["database_schema.sql", "data_import.sql", "data_validation.sql"]:
            run(["psql", "-v", "ON_ERROR_STOP=1", "-q", "-f", f"sql/{f}"])
        with open(ROOT / "sql" / "query_results" / "market_analysis_output.txt", "w") as fh:
            subprocess.run(["psql", "-q", "-f", "sql/market_analysis.sql"], cwd=ROOT, stdout=fh)
    else:
        print("\n(PostgreSQL reload skipped: set PGDATABASE/PGHOST/PGUSER/PGPASSWORD to enable)")

    run([PY, "-m", "pytest", "-q", "tests"], optional=True)
    print("\nRefresh complete. Review reports/market_pulse_report.pdf and docs/market_monitoring.md triggers.")


if __name__ == "__main__":
    main()
