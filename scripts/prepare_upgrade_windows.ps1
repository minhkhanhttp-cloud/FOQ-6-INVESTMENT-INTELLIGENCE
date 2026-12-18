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

function Test-PathWithinDirectory {
    param([string]$Candidate, [string]$Directory)
    $candidateFull = [System.IO.Path]::GetFullPath($Candidate)
    $directoryFull = [System.IO.Path]::GetFullPath($Directory).TrimEnd([char[]]@([System.IO.Path]::DirectorySeparatorChar, [System.IO.Path]::AltDirectorySeparatorChar))
    $directoryPrefix = $directoryFull + [System.IO.Path]::DirectorySeparatorChar
    return $candidateFull.Equals($directoryFull, [System.StringComparison]::OrdinalIgnoreCase) -or
        $candidateFull.StartsWith($directoryPrefix, [System.StringComparison]::OrdinalIgnoreCase)
}

if (Test-PathWithinDirectory -Candidate $backup -Directory $repositoryRoot) {
    throw "Backup destination must be outside the repository folder so replacing application files cannot remove the backup."
}
if (Test-PathWithinDirectory -Candidate $backup -Directory $data) {
    throw "Backup destination must be outside the live data directory."
}

if (-not (Test-Path $launcher -PathType Leaf)) {
    throw "FOQ-6 launcher not found. Run scripts\setup_windows.ps1 first."
}
if ($database -eq $backup) {
    throw "BackupPath must differ from DatabasePath."
}
if (Test-Path $backup) {
    throw "Backup destination already exists. Choose a new, empty backup filename; existing backups are never overwritten."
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
