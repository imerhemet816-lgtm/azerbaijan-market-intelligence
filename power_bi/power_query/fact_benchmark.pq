// fact_benchmark - Global Findex / WDI survey-wave indicators (never joined to monthly facts)
let
    Source   = Csv.Document(File.Contents(DataFolder & "benchmark_findex_wdi.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed    = Table.TransformColumnTypes(Promoted, {{"country", type text}, {"iso3", type text}, {"year", Int64.Type},
                   {"indicator_code", type text}, {"indicator_name", type text}, {"value_pct", type number}}, "en-US"),
    Pct      = Table.TransformColumns(Typed, {{"value_pct", each _ / 100, Percentage.Type}}),
    Removed  = Table.RemoveColumns(Pct, {"source", "source_url"})
in
    Removed
