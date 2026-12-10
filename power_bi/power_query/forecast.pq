// forecast - Holt-Winters card turnover forecast with 80%/95% intervals (from scripts/generate_visuals.py)
let
    Source   = Csv.Document(File.Contents(DataFolder & "forecast_card_turnover.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed    = Table.TransformColumnTypes(Promoted, {{"date", type date}, {"forecast", type number}, {"lo80", type number},
                   {"hi80", type number}, {"lo95", type number}, {"hi95", type number}}, "en-US")
in
    Typed
