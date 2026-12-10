// dim_date - monthly calendar (mark as date table on month_start)
let
    Source   = Csv.Document(File.Contents(DataFolder & "dim_date.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Renamed  = Table.RenameColumns(Promoted, {{"date", "month_start"}}),
    Typed    = Table.TransformColumnTypes(Renamed, {
                   {"month_start", type date}, {"date_key", Int64.Type}, {"year", Int64.Type},
                   {"quarter", Int64.Type}, {"month", Int64.Type}, {"month_name", type text},
                   {"year_month", type text}, {"is_q4", type logical}}, "en-US"),
    AddedQ   = Table.AddColumn(Typed, "year_quarter", each Text.From([year]) & " Q" & Text.From([quarter]), type text)
in
    AddedQ
