[CmdletBinding()]
param(
    [string]$BindHost = "127.0.0.1",
    [int]$Port = 8000,
    [int]$MongoPort = 27017
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "dev-common.ps1")

$backendStatus = Get-BackendStatus -BindHost $BindHost -Port $Port
$mongoPid = Get-ListeningProcessId -LocalPort $MongoPort
$mongoProcessName = if ($mongoPid) { Get-ProcessNameSafe -ProcessId $mongoPid } else { $null }

if ($backendStatus.IsHealthy) {
    Write-Host "Backend is running on http://$BindHost`:$Port (PID $($backendStatus.ProcessId), process $($backendStatus.ProcessName))."
    Write-Host "Health: $($backendStatus.HealthUrl)"
    Write-Host "Swagger UI: $($backendStatus.DocsUrl)"
}
elseif ($backendStatus.IsListening) {
    Write-Warning "Port $Port is in use by PID $($backendStatus.ProcessId) (process $($backendStatus.ProcessName)), but /health did not respond."
}
else {
    Write-Host "Backend is not running on http://$BindHost`:$Port."
    Write-Host "Start it with: .\start-dev.ps1"
}

if ($mongoPid) {
    Write-Host "MongoDB port $MongoPort is listening (PID $mongoPid, process $mongoProcessName)."
}
else {
    Write-Host "MongoDB is not listening on port $MongoPort."
}
