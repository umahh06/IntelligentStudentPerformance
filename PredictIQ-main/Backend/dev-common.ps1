$script:DevScriptRoot = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }

function Get-ListeningProcessId {
    param(
        [Parameter(Mandatory = $true)]
        [int]$LocalPort
    )

    $matches = netstat -ano -p tcp | Select-String -Pattern "LISTENING"

    foreach ($match in $matches) {
        $columns = ($match.Line -split "\s+") | Where-Object { $_ }

        if ($columns.Count -lt 5) {
            continue
        }

        $localAddress = $columns[1]
        $state = $columns[3]
        $processId = $columns[4]

        if ($state -eq "LISTENING" -and $localAddress -match ":$LocalPort$") {
            return [int]$processId
        }
    }

    return $null
}

function Get-ProcessNameSafe {
    param(
        [Parameter(Mandatory = $true)]
        [int]$ProcessId
    )

    $process = Get-Process -Id $ProcessId -ErrorAction SilentlyContinue
    if ($null -eq $process) {
        return $null
    }

    return $process.ProcessName
}

function Test-UrlAvailable {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Url
    )

    try {
        $response = Invoke-WebRequest -UseBasicParsing -Uri $Url -TimeoutSec 2
        return $response.StatusCode -ge 200 -and $response.StatusCode -lt 500
    }
    catch {
        return $false
    }
}

function Get-BackendStatus {
    param(
        [string]$BindHost = "127.0.0.1",
        [int]$Port = 8000
    )

    $healthUrl = "http://$BindHost`:$Port/health"
    $docsUrl = "http://$BindHost`:$Port/docs"
    $processId = Get-ListeningProcessId -LocalPort $Port
    $processName = if ($processId) { Get-ProcessNameSafe -ProcessId $processId } else { $null }
    $isHealthy = if ($processId) { Test-UrlAvailable -Url $healthUrl } else { $false }

    [pscustomobject]@{
        BindHost    = $BindHost
        Port        = $Port
        ProcessId   = $processId
        ProcessName = $processName
        HealthUrl   = $healthUrl
        DocsUrl     = $docsUrl
        IsListening = [bool]$processId
        IsHealthy   = $isHealthy
    }
}

function Test-IsBackendProcess {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ProcessName
    )

    return $ProcessName -in @("python", "pythonw", "py")
}

function Test-IsMongoProcess {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ProcessName
    )

    return $ProcessName -eq "mongod"
}
