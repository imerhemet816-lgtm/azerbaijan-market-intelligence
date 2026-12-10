// fact_eretail_annual - SSC table 2.64 (annual grain; relate to dim_year, NOT dim_date)
let
    Source   = Csv.Document(File.Contents(DataFolder & "ecommerce_annual.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Selected = Table.SelectColumns(Promoted, {"year", "eretail_turnover", "eretail_volume_index", "eretail_share_of_retail",
                                              "retail_turnover_derived_mln", "eretail_real_growth_pct", "eretail_per_capita_azn"}),
    Renamed  = Table.RenameColumns(Selected, {{"eretail_turnover", "eretail_turnover_th_azn"}, {"eretail_volume_index", "volume_index_pct"},
                                              {"eretail_share_of_retail", "share_of_retail_pct"}}),
    Typed    = Table.TransformColumnTypes(Renamed, {{"year", Int64.Type}, {"eretail_turnover_th_azn", type number},
                   {"volume_index_pct", type number}, {"share_of_retail_pct", type number}, {"retail_turnover_derived_mln", type number},
                   {"eretail_real_growth_pct", type number}, {"eretail_per_capita_azn", type number}}, "en-US")
in
    Typed
