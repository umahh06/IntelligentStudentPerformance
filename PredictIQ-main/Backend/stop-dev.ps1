[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [int]$Port = 8000,
    [switch]$StopMongo,
    [int]$MongoPort = 27017
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "dev-common.ps1")

$backendPid = Get-ListeningProcessId -LocalPort $Port

if (-not $backendPid) {
    Write-Host "No backend process is listening on port $Port."
}
else {
    $backendProcessName = Get-ProcessNameSafe -ProcessId $backendPid

    if (-not $backendProcessName -or -not (Test-IsBackendProcess -ProcessName $backendProcessName)) {
        Write-Warning "Port $Port is owned by PID $backendPid (process $backendProcessName)."
        Write-Host "This does not look like the FastAPI backend, so it was not stopped."
    }
    elseif ($PSCmdlet.ShouldProcess("PID $backendPid on port $Port", "Stop backend")) {
        Stop-Process -Id $backendPid -Force
        Write-Host "Stopped backend process PID $backendPid."
    }
}

if ($StopMongo) {
    $mongoPid = Get-ListeningProcessId -LocalPort $MongoPort

    if (-not $mongoPid) {
        Write-Host "No MongoDB process is listening on port $MongoPort."
    }
    else {
        $mongoProcessName = Get-ProcessNameSafe -ProcessId $mongoPid

        if (-not $mongoProcessName -or -not (Test-IsMongoProcess -ProcessName $mongoProcessName)) {
            Write-Warning "Port $MongoPort is owned by PID $mongoPid (process $mongoProcessName)."
            Write-Host "This does not look like MongoDB, so it was not stopped."
        }
        elseif ($PSCmdlet.ShouldProcess("PID $mongoPid on port $MongoPort", "Stop MongoDB")) {
            Stop-Process -Id $mongoPid -Force
            Write-Host "Stopped MongoDB process PID $mongoPid."
        }
    }
}
