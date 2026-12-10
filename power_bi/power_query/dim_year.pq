// dim_year - bridge for annual facts (e-retail, macro) and dim_date[year]
let
    Years = List.Numbers(2009, 18),
    Tbl   = Table.FromList(Years, Splitter.SplitByNothing(), {"year"}),
    Typed = Table.TransformColumnTypes(Tbl, {{"year", Int64.Type}})
in
    Typed
