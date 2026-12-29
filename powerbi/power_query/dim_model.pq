let
    Input = Csv.Document(File.Contents(DataFolder & "/dim_model.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Input, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"make", type text}, {"model", type text}, {"model_year", Int64.Type}, {"model_key", Int64.Type}}, "en-US")
in
    Typed