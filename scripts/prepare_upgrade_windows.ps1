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

# An uninitialized installation has no user database to back up. Still refuse
# to proceed if a FOQ-6 runtime currently holds the lifecycle lease.
if (-not (Test-Path $database -PathType Leaf)) {
    & $launcher storage assert-runtime-stopped --data-directory $data
    if ($LASTEXITCODE -eq 3) {
        throw "FOQ-6 runtime is active. Close it and retry; no upgrade preparation was performed."
    }
    if ($LASTEXITCODE -ne 0) {
        throw "Could not verify that the FOQ-6 runtime is stopped."
    }
    Write-Host "No initialized database exists; no backup was created and no data files were changed."
    return
}

# One process holds the OS lifecycle lease for path validation, health checks,
# backup creation and independent backup verification. No check-then-backup gap.
& $launcher storage prepare-upgrade --database $database --data-directory $data --backup $backup --repository $repositoryRoot
if ($LASTEXITCODE -eq 3) {
    throw "FOQ-6 runtime is active. Close it and retry; no upgrade preparation was performed."
}
if ($LASTEXITCODE -ne 0) {
    throw "Pre-upgrade preparation or backup verification failed. Do not replace application files."
}

Write-Host "Pre-upgrade backup preparation completed."
Write-Host "The command held the FOQ-6 lifecycle lease during validation and backup."
Write-Host "IMPORTANT: this script does not replace application files. The installer must acquire the same lifecycle lease during its own replacement phase; until then a restart race remains."
