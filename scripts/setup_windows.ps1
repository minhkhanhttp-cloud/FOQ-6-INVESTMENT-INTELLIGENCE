$ErrorActionPreference = "Stop"

Write-Host "FOQ-6 lightweight Windows setup (Python 3.12)"
$pythonLauncher = Get-Command py -ErrorAction SilentlyContinue
if (-not $pythonLauncher) {
    throw "Python Launcher (py.exe) was not found. Install CPython 3.12 and enable the Python Launcher, then rerun."
}

py -3.12 --version
if ($LASTEXITCODE -ne 0) {
    throw "CPython 3.12 is required. No data or provider packages will be downloaded."
}

$venvPython = Join-Path $PSScriptRoot "..\.venv\Scripts\python.exe"
$venvPython = [System.IO.Path]::GetFullPath($venvPython)
if (-not (Test-Path $venvPython)) {
    py -3.12 -m venv (Join-Path $PSScriptRoot "..\.venv")
    if ($LASTEXITCODE -ne 0) { throw "Could not create the local virtual environment." }
}

& $venvPython -m pip install -r (Join-Path $PSScriptRoot "..\requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "Could not install the minimal runtime dependency." }

$dataDirectory = Join-Path $env:LOCALAPPDATA "FOQ-6\data"
& $venvPython (Join-Path $PSScriptRoot "check_local_environment.py") --data-directory $dataDirectory --minimum-free-mb 512
if ($LASTEXITCODE -ne 0) { throw "Local environment preflight failed. Review the report above." }

& $venvPython -m unittest discover -s (Join-Path $PSScriptRoot "..\tests") -p "test_*.py" -v
if ($LASTEXITCODE -ne 0) { throw "FOQ-6 regression tests failed." }

& $venvPython -m foq6 doctor --data-directory $dataDirectory --database (Join-Path $dataDirectory "foq6.sqlite3")
if ($LASTEXITCODE -ne 0) { throw "FOQ-6 runtime doctor reported a failed preflight check." }

Write-Host "Setup and offline self-tests completed. Start the local utility with: .\scripts\run_foq6.ps1 doctor"
Write-Host "No provider connection or market-data download was performed."
