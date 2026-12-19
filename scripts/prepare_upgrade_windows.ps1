param(
    [Parameter(Mandatory = $true)]
    [string]$BackupPath,

    [string]$DatabasePath = (Join-Path $env:LOCALAPPDATA "FOQ-6\data\foq6.sqlite3"),

    [string]$DataDirectory = (Join-Path $env:LOCALAPPDATA "FOQ-6\data")
)

$ErrorActionPreference = "Stop"
$launcher = Join-Path $PSScriptRoot "run_foq6.ps1"
$database = [System.IO.Path]::GetFullPath($DatabasePath)
$backup = [System.IO.Path]::GetFullPath($BackupPath)
$data = [System.IO.Path]::GetFullPath($DataDirectory)
$repositoryRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot ".."))

if (-not (Test-Path $launcher -PathType Leaf)) {
    throw "FOQ-6 launcher not found. Run scripts\setup_windows.ps1 first."
}
if (Test-Path $backup) {
    throw "Backup destination already exists. Choose a new, empty backup filename; existing backups are never overwritten."
}

# Python realpath resolves existing symlink/junction components. GetFullPath alone
# is lexical and can incorrectly classify an alias to a protected directory as external.
& $launcher storage validate-backup-path --backup $backup --repository $repositoryRoot --data-directory $data --database $database
if ($LASTEXITCODE -ne 0) {
    throw "Backup path validation failed. Do not continue with the upgrade."
}

# This is effective only when every long-lived FOQ-6 runtime entry point
# acquires the same RuntimeProcessLock lease for its entire lifetime.
& $launcher storage assert-runtime-stopped --data-directory $data
if ($LASTEXITCODE -ne 0) {
    throw "FOQ-6 runtime is active or its process lock cannot be acquired. Close FOQ-6 and retry."
}

& $launcher doctor --data-directory $data --database $database
if ($LASTEXITCODE -ne 0) {
    throw "FOQ-6 pre-upgrade health check failed. Do not replace the application files."
}

if (-not (Test-Path $database -PathType Leaf)) {
    Write-Host "No existing FOQ-6 database found; no backup was needed."
    Write-Host "Pre-upgrade checks passed. No database or backup file was changed; the health check may create the data directory."
    exit 0
}

if ((Get-Item $database).Length -eq 0) {
    throw "An empty database file exists. Treat it as an invalid/corrupt database; preserve it and investigate before upgrading."
}

& $launcher storage check --database $database
if ($LASTEXITCODE -ne 0) {
    throw "Existing database integrity check failed. Preserve it and recover separately before upgrading."
}

& $launcher storage backup --database $database --destination $backup
if ($LASTEXITCODE -ne 0) {
    throw "Backup operation failed. The existing database was not changed."
}
if (-not (Test-Path $backup -PathType Leaf) -or (Get-Item $backup).Length -eq 0) {
    throw "Backup file is missing or empty. Do not continue with the upgrade."
}

& $launcher storage check --database $backup
if ($LASTEXITCODE -ne 0) {
    throw "Backup verification failed. Do not continue with the upgrade."
}

Write-Host "Pre-upgrade backup verified: $backup"
Write-Host "The live database was not modified. Continue only after retaining this backup."
