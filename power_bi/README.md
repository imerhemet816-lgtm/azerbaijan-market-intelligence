# Power BI Implementation Package

Everything needed to assemble the 6-page report in **Power BI Desktop**. A native `.pbix` could not be generated
in the build environment, so none is included. Previews of the target design are in [`../assets/dashboard_previews/`](../assets/dashboard_previews/).

| Item | File |
|---|---|
| Power BI-ready datasets (UTF-8 CSV) | [`datasets/`](datasets/) (11 files) |
| Power Query M (one query per table + parameter) | [`power_query/*.pq`](power_query/) |
| Data model and relationships | [`data_model/model_specification.md`](data_model/model_specification.md) |
| DAX measures, documented | [`dax_measures.md`](dax_measures.md) (45 measures + reconciliation targets) |
| DAX measures, copy-paste file | [`measures.dax`](measures.dax) |
| Theme | [`theme.json`](theme.json) |
| Page layouts (pixel coordinates, visuals, interactions) | [`dashboard/page_layouts.md`](dashboard/page_layouts.md) |
| HTML source of the previews | [`dashboard/html_preview/`](dashboard/html_preview/) |

## Assembly steps (≈ 2–3 hours)

1. **Locale:** *File › Options › Regional settings* → *English (United States)*. CSV decimals use `.`.
2. **Theme:** *View › Themes › Browse for themes* → `theme.json`.
3. **Parameter:** *Transform data › Manage parameters › New*: `DataFolder` (Text) = full path to this `datasets\` folder, ending with `\`.
4. **Queries:** for each file in `power_query/` (except `00_parameters.pq`): *New source › Blank query › Advanced editor*, paste, then rename the query to the file name (`dim_date`, `dim_indicator`, `fact_monthly_indicator`, `fact_eretail_annual`, `fact_macro_annual`, `fact_benchmark`, `dim_year`, `competitors`, `forecast`). *Close & Apply*.
5. **Model view:** create the relationships listed in `data_model/model_specification.md`:
   - `fact_monthly_indicator[date_key]` → `dim_date[date_key]` (many-to-one, single)
   - `fact_monthly_indicator[indicator_code]` → `dim_indicator[indicator_code]`
   - `dim_date[year]` → `dim_year[year]`; `fact_eretail_annual[year]` → `dim_year[year]`; `fact_macro_annual[year]` → `dim_year[year]`
6. **Date table:** select `dim_date` › *Mark as date table* › `month_start`. Sort `year_month` by `date_key`.
7. **Measures:** *Home › Enter data* → an empty table named `_Measures`. Then *New measure* for each block in `measures.dax` (or use Tabular Editor and paste the whole file).
8. **Pages:** build the six pages at canvas 1280 × 720 using the coordinates in `dashboard/page_layouts.md`. Match them to the previews.
9. **Validate:** add cards for the reconciliation targets in `dax_measures.md` §8. For example, Total Transaction Value 2025 = **150,813 mln AZN**, Cashless Share 2025 = **67.6%**, like-for-like YTD 2026 = **+7.0%**.
10. Save as `power_bi/dashboard/azerbaijan_market_intelligence.pbix`.

## Pages
1 Executive Market Overview · 2 Banking Sector Analysis · 3 Cashless Payments & Fintech ·
4 E-commerce Market Intelligence · 5 Regional & Competitive Intelligence · 6 Strategic Opportunities & Market Pulse

<p align="center"><img src="../assets/dashboard_previews/page2_banking_sector_analysis.png" width="49%"> <img src="../assets/dashboard_previews/page5_regional_competitive_intelligence.png" width="49%"></p>

## Notes
- Measures exist only for data that are available. Credit, deposit and banking-asset KPIs are not included, because those data were not among the source datasets.
- Stocks (cards, customers, terminal ratios) use end-of-period logic; flows are summed. Never sum the ratio indicators.
- The DAX and M code was written and reviewed against the SQL/Python results, but it has not been executed in Power BI Desktop. Run step 9 before you publish.
