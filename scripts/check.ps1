$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
Push-Location $projectRoot
try {
    & "$PSScriptRoot\backend.ps1" test
    npm.cmd run build
    if ($LASTEXITCODE -ne 0) { throw 'Frontend build failed' }
    npm.cmd test
    if ($LASTEXITCODE -ne 0) { throw 'Frontend tests failed' }
    $python = if (Test-Path '.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
    & $python -m unittest evaluation.test_scorer -v
    if ($LASTEXITCODE -ne 0) { throw 'Evaluation checks failed' }
    & $python scripts\check_protocol.py
    if ($LASTEXITCODE -ne 0) { throw 'Reservation checks failed' }
    Write-Host 'PASS: Java/PostgreSQL, frontend build/tests and evaluation protocol'
} finally { Pop-Location }
