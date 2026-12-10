#!/usr/bin/env bash
# Two-pass build: render, locate section pages in the PDF, rebuild with a static TOC, render again.
set -e
cd "$(dirname "$0")/.."
SOFFICE="${SOFFICE_PY:-python3 /root/.claude/skills/synced/c443c241-bf1c-460d-a918-57bcef737794_de068de2-9eeb-44f6-a142-4fb2c25cea12/docx/scripts/office/soffice.py}"
for pass in 1 2; do
  node scripts/build_report.js
  (cd reports && zip -d market_intelligence_report.docx '*/' >/dev/null 2>&1 || true; $SOFFICE --headless --convert-to pdf market_intelligence_report.docx >/dev/null 2>&1)
  python3 - <<'PY'
import json, subprocess, re
pdf = "reports/market_intelligence_report.pdf"
n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
items = ["1. Executive Summary","2. Business Context and Research Objectives","3. Data Sources and Methodology","4. Data Quality and Limitations",
 "5. Azerbaijan Banking Market Analysis","6. Cashless Payments and Fintech Analysis","7. E-commerce Market Analysis","8. Statistical Analysis and Findings",
 "9. International Benchmarking","10. Competitive Intelligence","11. Strategic Business Recommendations","12. Market Monitoring Framework","13. Conclusion","14. References","15. Appendices"]
found = {}
for pg in range(3, n + 1):
    txt = subprocess.run(["pdftotext", "-f", str(pg), "-l", str(pg), "-layout", pdf, "-"], capture_output=True, text=True).stdout
    for it in items:
        if it not in found and re.search(r"^\s*" + re.escape(it) + r"\s*$", txt, re.M):
            found[it] = pg
json.dump(found, open("reports/_build/toc.json", "w"), indent=1)
print("toc pages:", found)
PY
done
