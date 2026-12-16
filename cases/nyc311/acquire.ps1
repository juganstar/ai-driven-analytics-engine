# Run from the repository root with PowerShell 7. Only the publisher receives requests.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$config = Get-Content -Raw -LiteralPath "$PSScriptRoot/config.json" | ConvertFrom-Json -AsHashtable -DateKind String
$root = 'https://data.cityofnewyork.us'
$endpoint = "$root/resource/erm2-nwe9.json"
$metadata = "$root/api/views/erm2-nwe9.json"
$fields = 'unique_key,created_date,closed_date,agency,agency_name,complaint_type,descriptor,status,due_date,resolution_action_updated_date,borough,open_data_channel_type'
$period = $config.period
$where = "created_date >= '$($period.start_inclusive)' AND created_date < '$($period.end_exclusive)'"
$base = $endpoint + '?$where=' + [uri]::EscapeDataString($where)
$countUrl = $base + '&$select=count%28%2A%29%20as%20total'
$limit = [int]$config.page_size
if ($config.endpoint -ne $endpoint -or $config.metadata_url -ne $metadata -or
    ($config.fields.Keys -join ',') -cne $fields -or $limit -le 0 -or $limit -gt 50000 -or
    $period.start_inclusive -ne '2025-01-01T00:00:00.000' -or
    $period.end_exclusive -ne '2025-02-01T00:00:00.000' -or
    $config.order -ne 'created_date ASC,unique_key ASC,:id ASC') { throw 'Review intake configuration.' }

$folder = Join-Path $PSScriptRoot '../../data/nyc311/2025-01'
if (Test-Path -LiteralPath $folder) { throw 'Snapshot directory exists. Verify it offline. Do not overwrite.' }
$started = [DateTimeOffset]::UtcNow.ToString('o')
$before = Invoke-RestMethod -Uri $metadata -TimeoutSec 90 -MaximumRedirection 0
if ($before.id -ne $config.dataset) { throw 'Dataset identity differs.' }
foreach ($field in $config.fields.Keys) {
    $col = $before.columns | Where-Object fieldName -CEQ $field
    if ($col.dataTypeName -cne $config.fields[$field]) { throw "Schema changed for $field" }
}
$count = [int](Invoke-RestMethod -Uri $countUrl -TimeoutSec 120 -MaximumRedirection 0).total
if ($count -lt 1) { throw 'Cannot establish source count.' }
$dataUrl = $base + '&$select=' + [uri]::EscapeDataString($fields) + '&$order=' +
    [uri]::EscapeDataString($config.order) + '&$limit=' + $limit
$stage = Join-Path (Split-Path -Parent $folder) ('intake-' + [guid]::NewGuid().ToString('N'))
New-Item -Path $stage -ItemType Directory | Out-Null
$pages = @()
for ($offset = 0; $offset -lt $count; $offset += $limit) {
    $name = 'page-{0:D6}.json' -f $offset
    $url = $dataUrl + '&$offset=' + $offset
    $path = Join-Path $stage $name
    $response = Invoke-WebRequest -Uri $url -OutFile $path -PassThru -TimeoutSec 240 -MaximumRedirection 0
    if ($response.StatusCode -ne 200) { throw 'Incomplete response.' }
    $item = [ordered]@{
        file = $name
        url = $url
        received_utc = [DateTimeOffset]::UtcNow.ToString('o')
        last_modified = ($response.Headers['Last-Modified'] -join '')
        bytes = (Get-Item -LiteralPath $path).Length
        sha256 = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
    }
    $pages += $item
    Write-Output "Received $name ($($item.bytes) bytes)"
}
$again = [int](Invoke-RestMethod -Uri $countUrl -TimeoutSec 120 -MaximumRedirection 0).total
$after = Invoke-RestMethod -Uri $metadata -TimeoutSec 90 -MaximumRedirection 0
if ($count -ne $again -or $before.rowsUpdatedAt -ne $after.rowsUpdatedAt) { throw 'Source changed during intake.' }
$manifest = [ordered]@{
    dataset = $before.id
    title = $before.name
    provider = $before.attribution
    metadata = $metadata
    source_rows_updated_utc = [DateTimeOffset]::FromUnixTimeSeconds($before.rowsUpdatedAt).ToString('o')
    source_rows_updated_utc_after = [DateTimeOffset]::FromUnixTimeSeconds($after.rowsUpdatedAt).ToString('o')
    start_utc = $started
    end_utc = [DateTimeOffset]::UtcNow.ToString('o')
    count_url = $countUrl
    count_before = $count
    count_after = $again
    pages = $pages
}
$manifest | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $stage 'receipt.json') -Encoding utf8
Write-Output "Staged at $stage. Verify the receipt and pin before use."
