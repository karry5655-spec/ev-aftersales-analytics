let
    Input = Csv.Document(File.Contents(DataFolder & "/dim_unit.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Input, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"unit_key", Int64.Type}}, "en-US")
in
    Typed