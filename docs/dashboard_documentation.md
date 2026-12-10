# Power BI Dashboard Documentation

> **Status:** Power BI Desktop is not available in the build environment, so **no `.pbix` file is included**
> and none is claimed. The repository contains a complete implementation package, plus six **design previews**
> rendered from the project data with Python/HTML. Each preview carries a "DESIGN PREVIEW" label.

## Package contents
| Item | Location |
|---|---|
| Power BI-ready datasets (CSV, UTF-8) | `power_bi/datasets/` |
| Power Query M (one query per table + `DataFolder` parameter) | `power_bi/power_query/*.pq` |
| Star-schema model and relationships | `power_bi/data_model/model_specification.md` |
| DAX measures (≈45) with reconciliation targets | `power_bi/dax_measures.md` |
| Report theme | `power_bi/theme.json` |
| Exact page layouts (x, y, w, h per visual; interactions) | `power_bi/dashboard/page_layouts.md` |
| HTML source of previews | `power_bi/dashboard/html_preview/` |
| Preview images | `assets/dashboard_previews/page1…page6.png` |

## Build steps (about 2–3 hours)
1. Power BI Desktop → *File > Options > Regional settings*: set locale *English (United States)*.
2. *View > Themes > Browse for themes* → `power_bi/theme.json`.
3. Create the parameter `DataFolder` (Text) = absolute path to `power_bi/datasets\`.
4. *Transform data > New source > Blank query > Advanced editor*: paste each `.pq` file and name the query after the file.
5. Model view: create the relationships in `model_specification.md`; mark `dim_date` as the date table (`month_start`); hide technical columns.
6. Create the table `_Measures` and paste the measures from `dax_measures.md`.
7. Build the six pages using the coordinates in `page_layouts.md` (canvas 1280 × 720).
8. Validate the reconciliation targets (section 8 of `dax_measures.md`) with card visuals.

## Pages
1. **Executive Market Overview**: headline KPIs, turnover + cashless share, cash vs non-cash, channel mix, insights.
2. **Banking Sector Analysis**: customers/accounts, card base, ATM/POS network, POS productivity.
3. **Cashless Payments & Fintech**: cash vs non-cash, e-banking, contactless, e-money.
4. **E-commerce Market Intelligence**: official e-retail, measurement gap, monthly card e-commerce, H2 result.
5. **Regional & Competitive Intelligence**: Findex benchmark, catch-up trend, competitor matrix.
6. **Strategic Opportunities & Market Pulse**: prioritised opportunities, forecast band, watch-list.

## Scope notes
Credit/deposit KPIs are listed in the master brief for Page 2, but those data are not in the provided datasets, so
they are **not** built. Measures are only created for available data.
