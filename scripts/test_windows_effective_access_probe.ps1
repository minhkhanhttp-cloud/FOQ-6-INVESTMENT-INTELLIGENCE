$ErrorActionPreference = "Stop"

if (-not $IsWindows) { throw "Native AccessCheck spike must run on Windows." }

$root = Join-Path $env:TEMP ("foq6-accesscheck-spike-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $root | Out-Null
$file = Join-Path $root "probe-file.txt"
$directory = Join-Path $root "probe-directory"
New-Item -ItemType Directory -Path $directory | Out-Null
Set-Content -LiteralPath $file -Value "native-accesscheck-spike-sentinel"

try {
    $fileHashBefore = (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash
    $fileSddlBefore = (Get-Acl -LiteralPath $file).Sddl
    $directorySddlBefore = (Get-Acl -LiteralPath $directory).Sddl

    Add-Type -Path (Join-Path $PSScriptRoot "windows_effective_access_probe.cs")

    foreach ($target in @($file, $directory)) {
        $json = [WindowsEffectiveAccessProbe]::Inspect($target)
        $report = $json | ConvertFrom-Json
        Write-Host ("ACCESSCHECK_SPIKE_REPORT=" + ($report | ConvertTo-Json -Depth 10 -Compress))

        if ($report.status -ne "UNKNOWN") { throw "Prototype must remain UNKNOWN; got $($report.status)." }
        if ($report.assessment -ne "NATIVE_ACCESSCHECK_SPIKE_NOT_QUALIFIED") { throw "Unexpected native probe assessment." }
        if ($report.path -ne [IO.Path]::GetFullPath($target)) { throw "Probe reported an unexpected target path." }
        if (-not $report.identity_sid) { throw "Current token user SID was not reported." }
        if ($report.token_source -notin @("THREAD_IMPERSONATION", "PROCESS_FALLBACK_NO_THREAD_TOKEN")) {
            throw "Effective token source was not classified: $($report.token_source)"
        }
        if ($report.token_source -eq "PROCESS_FALLBACK_NO_THREAD_TOKEN" -and $report.thread_token_error -ne 1008) {
            throw "Process-token fallback was not caused by ERROR_NO_TOKEN: $($report.thread_token_error)"
        }
        if ($report.file_identity_before -ne $report.file_identity_after) { throw "Handle identity did not remain stable." }
        if ($report.reparse_point) { throw "Disposable fixture unexpectedly resolved as a reparse point." }
        if (@($report.operations).Count -lt 7) { throw "Native AccessCheck operation probes were not all emitted." }
        if (@($report.operations | Where-Object { -not $_.api_call_succeeded }).Count -gt 0) {
            throw "One or more filesystem-descriptor AccessCheck API calls failed; inspect the structured report."
        }
        if (@($report.baseline_accesscheck_operations).Count -ne 2) {
            throw "The independent baseline AccessCheck control did not emit both operations."
        }
        if (@($report.baseline_accesscheck_operations | Where-Object { -not $_.api_call_succeeded }).Count -gt 0) {
            throw "The independent baseline AccessCheck API calls failed; inspect token type and descriptor evidence."
        }
        $baselineRead = @($report.baseline_accesscheck_operations | Where-Object { $_.operation -eq "BASELINE_READ_DATA_EVERYONE" }) | Select-Object -First 1
        $baselineWrite = @($report.baseline_accesscheck_operations | Where-Object { $_.operation -eq "BASELINE_WRITE_DATA_DENIED" }) | Select-Object -First 1
        if ($null -eq $baselineRead -or -not $baselineRead.access_granted) {
            throw "Baseline AccessCheck did not grant the expected READ_DATA control."
        }
        if ($null -eq $baselineWrite -or $baselineWrite.access_granted) {
            throw "Baseline AccessCheck did not deny the expected WRITE_DATA control."
        }
    }

    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $fileHashBefore) {
        throw "Native AccessCheck probe modified fixture file contents."
    }
    if ((Get-Acl -LiteralPath $file).Sddl -ne $fileSddlBefore) {
        throw "Native AccessCheck probe modified fixture file ACL."
    }
    if ((Get-Acl -LiteralPath $directory).Sddl -ne $directorySddlBefore) {
        throw "Native AccessCheck probe modified fixture directory ACL."
    }
    Write-Host "Native AccessCheck prototype executed; gate intentionally remains UNKNOWN."
}
finally {
    # The entire fixture is uniquely created beneath the CI runner's disposable TEMP directory.
    Remove-Item -LiteralPath $root -Recurse -Force
}
