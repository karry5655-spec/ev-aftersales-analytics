let
    Input = Csv.Document(File.Contents(DataFolder & "/fact_service_orders.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Input, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"order_key", Int64.Type}, {"unit_key", Int64.Type}, {"day", type date}, {"site", type text}, {"reason", type text}, {"start_at", type datetime}, {"end_at", type datetime}, {"minutes", type number}, {"has_delay", Int64.Type}, {"gap_days", type number}, {"next_days", type number}, {"long_flag", Int64.Type}}, "en-US")
in
    Typed