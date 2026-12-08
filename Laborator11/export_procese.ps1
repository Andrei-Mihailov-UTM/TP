param([string]$Destinatie = 'local/procese.json')

$ErrorActionPreference = 'Stop'
$director = Split-Path -Parent $Destinatie
if ($director) {
    New-Item -ItemType Directory -Force -Path $director | Out-Null
}

$procese = @(Get-Process -IncludeUserName | ForEach-Object {
    $cale = [string]$_.Path
    $nume = if ($cale) { [System.IO.Path]::GetFileName($cale) } else { $_.ProcessName }
    [pscustomobject]@{
        pid = $_.Id
        nume = $nume
        user = [string]$_.UserName
        cale = $cale
    }
})
ConvertTo-Json -InputObject $procese -Depth 3 | Set-Content -LiteralPath $Destinatie -Encoding UTF8
Write-Output "Procese exportate: $($procese.Count)"
