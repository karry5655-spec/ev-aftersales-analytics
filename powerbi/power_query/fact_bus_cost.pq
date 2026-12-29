let
    Input = Csv.Document(File.Contents(DataFolder & "/fact_bus_cost.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Input, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"depot", type text}, {"fleet", type text}, {"report_page", Int64.Type}, {"miles", type number}, {"parts_usd", type number}, {"labor_hours", type number}, {"labor_usd", type number}, {"standard_usd", type number}, {"per_bus", type number}, {"per_mile", type number}}, "en-US")
in
    Typed