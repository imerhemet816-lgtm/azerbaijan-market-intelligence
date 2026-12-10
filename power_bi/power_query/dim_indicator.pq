// dim_indicator - indicator metadata (unit, measure type, category)
let
    Source   = Csv.Document(File.Contents(DataFolder & "dim_indicator.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed    = Table.TransformColumnTypes(Promoted, {
                   {"indicator_code", type text}, {"indicator_name", type text}, {"indicator_name_az", type text},
                   {"dataset_code", type text}, {"source_table", type text}, {"unit", type text},
                   {"measure_type", type text}, {"category", type text}})
in
    Typed
