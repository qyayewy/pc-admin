$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPython = Join-Path $projectRoot "venv\Scripts\python.exe"

$pythonCandidates = @(
    $venvPython,
    (Join-Path $env:LOCALAPPDATA "Programs\Python\Python314\python.exe")
)

$postgresqlRoot = "C:\Program Files\PostgreSQL"
if (Test-Path -LiteralPath $postgresqlRoot) {
    $pythonCandidates += Get-ChildItem -LiteralPath $postgresqlRoot -Directory -ErrorAction SilentlyContinue |
        ForEach-Object { Join-Path $_.FullName "pgAdmin 4\python\python.exe" }
}

$python = $null
foreach ($candidate in $pythonCandidates) {
    try {
        $candidateExists = Test-Path -LiteralPath $candidate -ErrorAction Stop
    }
    catch {
        $candidateExists = $false
    }

    if (-not $candidateExists) {
        continue
    }

    $previousErrorActionPreference = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    & $candidate -c "import sys" 2>$null
    $candidateExitCode = $LASTEXITCODE
    $ErrorActionPreference = $previousErrorActionPreference

    if ($candidateExitCode -eq 0) {
        $python = $candidate
        break
    }
}

if (-not $python) {
    Write-Error "Python не найден. Установи Python 3.12+ или пересоздай venv."
    exit 1
}

Write-Host "Тесты запускаются через: $python"
& $python (Join-Path $projectRoot "run_tests.py")
exit $LASTEXITCODE
