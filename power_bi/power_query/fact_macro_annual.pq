// fact_macro_annual - World Bank WDI (GDP, CPI, population, internet)
let
    Source   = Csv.Document(File.Contents(DataFolder & "macro_azerbaijan_annual.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed    = Table.TransformColumnTypes(Promoted, {{"year", Int64.Type}, {"gdp_nominal_mln_azn", type number},
                   {"gdp_real_growth_pct", type number}, {"cpi_inflation_pct", type number},
                   {"population", Int64.Type}, {"internet_users_pct", type number}}, "en-US")
in
    Typed
