# From the repository root run .\playground.ps1 or .\playground.ps1 -Stop
param([switch]$Stop)
$ErrorActionPreference = "Stop"
$services = @(
    @{Port=8001; App='ml_service.app.main:app'; Env='.venv-ml'; Probe='ready'},
    @{Port=8765; App='ml_service.playground.server:app'; Env='.venv'; Probe='status'}
)
$logs = Join-Path $PSScriptRoot '.hf_cache'
$env:HF_HUB_OFFLINE = '1'
$env:TOKENIZERS_PARALLELISM = 'false'
foreach ($service in $services) {
    $port = $service.Port
    $python = Join-Path $PSScriptRoot "$($service.Env)\Scripts\python.exe"
    $url = "http://127.0.0.1:$port/$($service.Probe)"
    $listener = Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($listener) {
        $process = Get-CimInstance Win32_Process -Filter "ProcessId=$($listener.OwningProcess)"
        if ($process.CommandLine -notlike "*$python*uvicorn $($service.App) --host 127.0.0.1 --port $port*") {
            throw "Port $port is in use by another process. It was left untouched."
        }
        if ($Stop) {
            Stop-Process -Id $process.ProcessId
            Write-Output "Stopped $($service.App)"
            continue
        }
    } elseif ($Stop) {
        continue
    } else {
        if (!(Test-Path -LiteralPath $python)) { throw "Missing environment at $python" }
        New-Item -ItemType Directory -Path $logs -Force | Out-Null
        $started = Start-Process -FilePath $python -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru -ArgumentList @(
            '-m','uvicorn',$service.App,'--host','127.0.0.1','--port',"$port",'--no-access-log'
        ) -RedirectStandardError (Join-Path $logs "play-$port.log")
    }
    $ready = $false
    for ($attempt=0; $attempt -lt 90; $attempt++) {
        try {
            $response = Invoke-RestMethod -Uri $url -TimeoutSec 3
            $ready = $response.status -eq 'ready' -or $response.ready -eq $true
            if ($ready) { break }
        } catch {
            if (!$listener -and $started.HasExited) { break }
        }
        Start-Sleep -Seconds 1
    }
    if (!$ready) { throw "Service on port $port did not become ready. Check $logs and model preparation." }
}
if (!$Stop) { Write-Output 'Open http://127.0.0.1:8765/' }
