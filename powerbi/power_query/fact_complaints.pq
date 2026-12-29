let
    Input = Csv.Document(File.Contents(DataFolder & "/fact_complaints.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Input, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"event_id", type text}, {"day", type date}, {"model_key", Int64.Type}, {"component_key", Int64.Type}}, "en-US")
in
    Typed