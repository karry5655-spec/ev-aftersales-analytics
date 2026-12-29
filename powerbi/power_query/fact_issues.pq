let
    Input = Csv.Document(File.Contents(DataFolder & "/fact_issues.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Input, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"day", type date}, {"site", type text}, {"stock_issue_value", Int64.Type}, {"special_order_issue_value", Int64.Type}, {"total_issue_value", Int64.Type}, {"total_issue_quantity", Int64.Type}, {"part_delay_count", Int64.Type}, {"part_delay_hours", Int64.Type}, {"delta", Int64.Type}, {"flag", Int64.Type}}, "en-US")
in
    Typed