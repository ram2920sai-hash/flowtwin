param([switch]$OpenBrowser)

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

$port = if ($env:PORT) { [int]$env:PORT } else { 5055 }
if ($port -lt 1 -or $port -gt 65535) { throw 'PORT must be between 1 and 65535.' }
$url = "http://127.0.0.1:$port"
$studio = "$url/#/studio"

function Test-FlowTwin {
    try {
        $health = Invoke-RestMethod "$url/api/health" -TimeoutSec 2
        $session = Invoke-RestMethod "$url/api/session" -TimeoutSec 2
        return ($health.status -eq 'ok' -and $null -ne $session.defaults -and [bool]$session.csrf)
    } catch {
        return $false
    }
}

if ($OpenBrowser -and (Test-FlowTwin)) {
    Start-Process $studio
    return
}

$env:PYTHONDONTWRITEBYTECODE = '1'
if (-not (Test-Path -LiteralPath '.venv\Scripts\python.exe')) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Install Python 3.12 or newer and run this script again.' }
}
$python = (Resolve-Path -LiteralPath '.venv\Scripts\python.exe').Path
$dependencyCheck = Start-Process -FilePath $python -ArgumentList '-c "import flask, sqlalchemy"' -WindowStyle Hidden -Wait -PassThru
if ($dependencyCheck.ExitCode -ne 0) {
    & $python -m pip install 'Flask==3.1.3' 'SQLAlchemy==2.0.45'
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
}
& $python -m flask --app app init-db
if ($LASTEXITCODE -ne 0) { throw 'Database setup failed.' }

Write-Host "FlowTwin Studio $studio"
if (-not $OpenBrowser) {
    & $python app.py
    exit $LASTEXITCODE
}

$stdout = Join-Path $env:TEMP "flowtwin-$port-$PID.stdout.log"
$stderr = Join-Path $env:TEMP "flowtwin-$port-$PID.stderr.log"
$server = Start-Process -FilePath $python -ArgumentList 'app.py' -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -RedirectStandardOutput $stdout -RedirectStandardError $stderr -PassThru
$deadline = (Get-Date).AddSeconds(30)
try {
    do {
        $server.Refresh()
        if ($server.HasExited) { throw "FlowTwin exited during startup. See $stderr" }
        if (Test-FlowTwin) {
            Start-Process $studio
            return
        }
        Start-Sleep -Milliseconds 300
    } while ((Get-Date) -lt $deadline)
    throw "FlowTwin did not become ready at $url. See $stderr"
} catch {
    $server.Refresh()
    if (-not $server.HasExited) { Stop-Process -Id $server.Id }
    throw
}

