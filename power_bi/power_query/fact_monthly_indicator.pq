// fact_monthly_indicator - long fact table (date x indicator)
let
    Source   = Csv.Document(File.Contents(DataFolder & "fact_monthly_indicator.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed    = Table.TransformColumnTypes(Promoted, {{"date", type date}, {"indicator_code", type text}, {"value", type number}}, "en-US"),
    DateKey  = Table.AddColumn(Typed, "date_key", each Date.Year([date]) * 100 + Date.Month([date]), Int64.Type),
    Removed  = Table.RemoveColumns(DateKey, {"date"}),
    NoNulls  = Table.SelectRows(Removed, each [value] <> null)
in
    NoNulls
