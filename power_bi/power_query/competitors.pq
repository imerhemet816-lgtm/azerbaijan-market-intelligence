// competitors - verified public competitive-intelligence matrix (text table for Page 5)
let
    Source   = Csv.Document(File.Contents(DataFolder & "competitive_intelligence.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true])
in
    Promoted
