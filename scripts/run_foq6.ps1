param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Arguments
)

$ErrorActionPreference = "Stop"
$python = Join-Path $PSScriptRoot "..\.venv\Scripts\python.exe"
$python = [System.IO.Path]::GetFullPath($python)
if (-not (Test-Path $python)) {
    throw "FOQ-6 local environment not found. Run scripts\setup_windows.ps1 first."
}

& $python -m foq6 @Arguments
exit $LASTEXITCODE
