let
    Input = Csv.Document(File.Contents(DataFolder & "/dim_site.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Input, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"site", type text}, {"label", type text}}, "en-US")
in
    Typed