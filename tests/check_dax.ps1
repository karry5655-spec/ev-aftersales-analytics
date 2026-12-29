param([Parameter(Mandatory=$true)][int]$Port)
$ErrorActionPreference = "Stop"
$lib=Join-Path $env:ProgramFiles 'Microsoft Power BI Desktop\bin\Microsoft.PowerBI.AdomdClient.dll'
[void][Reflection.Assembly]::LoadFrom($lib)
$conn=[Microsoft.AnalysisServices.AdomdClient.AdomdConnection]::new("Data Source=localhost:$Port")
$conn.Open()
try {
    $bim=Get-Content powerbi/EV_Aftersales_Dashboard.SemanticModel/model.bim -Raw -Encoding utf8 | ConvertFrom-Json
    $ms=($bim.model.tables | Where-Object name -eq 'fact_service_orders').measures
    $cols=($ms | ForEach-Object { '"'+$_.name+'",['+$_.name+']' }) -join ','
    foreach ($scope in @('all','dec2025')) {
        $q=$conn.CreateCommand()
        $q.CommandText="EVALUATE ROW($cols)"
        if ($scope -eq 'dec2025') {$q.CommandText='EVALUATE CALCULATETABLE(ROW('+$cols+'),dim_date[mo]="2025-12")'}
        $r=$q.ExecuteReader()
        $null=$r.Read()
        $record=[ordered]@{}
        for($i=0;$i -lt $r.FieldCount;$i++){$record[$r.GetName($i)]=$r.GetValue($i)}
        $r.Close()
        [pscustomobject]$record | Export-Csv "reports/dax_$scope.csv" -NoTypeInformation -Encoding utf8
        [pscustomobject]$record | Format-List
    }
} finally { $conn.Close() }
