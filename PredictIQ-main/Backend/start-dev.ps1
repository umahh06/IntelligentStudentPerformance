[CmdletBinding()]
param(
    [string]$BindHost = "127.0.0.1",
    [int]$Port = 8000,
    [int]$MongoPort = 27017,
    [string]$MongoExePath = "C:\Program Files\MongoDB\Server\8.0\bin\mongod.exe",
    [string]$MongoDataPath = "",
    [string]$MongoLogDir = "",
    [switch]$ForceRestart
)

$ErrorActionPreference = "Stop"
$scriptRoot = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }
. (Join-Path $scriptRoot "dev-common.ps1")

if (-not $MongoDataPath) {
    $MongoDataPath = Join-Path $scriptRoot ".mongo-data"
}

if (-not $MongoLogDir) {
    $MongoLogDir = Join-Path $scriptRoot ".mongo-log"
}

Set-Location $scriptRoot

$backendStatus = Get-BackendStatus -BindHost $BindHost -Port $Port

if ($backendStatus.IsListening) {
    if ($backendStatus.IsHealthy) {
        if (-not $ForceRestart) {
            Write-Host "Backend is already running at $($backendStatus.HealthUrl) (PID $($backendStatus.ProcessId))."
            Write-Host "Swagger UI: $($backendStatus.DocsUrl)"
            exit 0
        }

        if (-not (Test-IsBackendProcess -ProcessName $backendStatus.ProcessName)) {
            throw "Port $Port is in use by PID $($backendStatus.ProcessId) ($($backendStatus.ProcessName)). It does not look like the backend, so the script will not stop it."
        }

        Write-Host "Stopping healthy backend on port $Port (PID $($backendStatus.ProcessId)) before restart..."
        Stop-Process -Id $backendStatus.ProcessId -Force
        Start-Sleep -Seconds 1
    }
    else {
        if (-not $ForceRestart) {
            Write-Warning "Port $Port is already in use by PID $($backendStatus.ProcessId) (process $($backendStatus.ProcessName))."
            Write-Host "If that is a stale backend process, rerun this script with -ForceRestart."
            Write-Host "If you need another server instance, use -Port 8001."
            exit 1
        }

        if (-not $backendStatus.ProcessName -or -not (Test-IsBackendProcess -ProcessName $backendStatus.ProcessName)) {
            throw "Port $Port is in use by PID $($backendStatus.ProcessId) ($($backendStatus.ProcessName)). It does not look like the backend, so the script will not stop it."
        }

        Write-Host "Stopping backend-like process on occupied port $Port (PID $($backendStatus.ProcessId)) before restart..."
        Stop-Process -Id $backendStatus.ProcessId -Force
        Start-Sleep -Seconds 1
    }
}

if (-not (Test-Path -LiteralPath $MongoDataPath)) {
    New-Item -ItemType Directory -Path $MongoDataPath | Out-Null
}

if (-not (Test-Path -LiteralPath $MongoLogDir)) {
    New-Item -ItemType Directory -Path $MongoLogDir | Out-Null
}

$mongoLogPath = Join-Path $MongoLogDir "mongod.log"
$mongoPid = Get-ListeningProcessId -LocalPort $MongoPort

if ($mongoPid) {
    $mongoProcessName = Get-ProcessNameSafe -ProcessId $mongoPid
    Write-Host "MongoDB port $MongoPort is already in use (PID $mongoPid, process $mongoProcessName)."
}
else {
    if (-not (Test-Path -LiteralPath $MongoExePath)) {
        throw "MongoDB executable not found at '$MongoExePath'. Update -MongoExePath or install MongoDB."
    }

    Write-Host "Starting MongoDB on $BindHost`:$MongoPort ..."
    Start-Process -FilePath $MongoExePath -ArgumentList @(
        "--dbpath", $MongoDataPath,
        "--bind_ip", $BindHost,
        "--port", $MongoPort,
        "--logpath", $mongoLogPath,
        "--logappend"
    ) | Out-Null

    Start-Sleep -Seconds 2
}

$venvPython = Join-Path $scriptRoot ".venv\Scripts\python.exe"
$pythonCommand = if (Test-Path -LiteralPath $venvPython) { $venvPython } else { "python" }

Write-Host "Starting FastAPI on http://$BindHost`:$Port ..."
& $pythonCommand -m uvicorn main:app --host $BindHost --port $Port --reload
