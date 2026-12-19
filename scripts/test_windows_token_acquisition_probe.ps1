$ErrorActionPreference = "Stop"
if (-not $IsWindows) { throw "HPR-02 token acquisition fixture must run on Windows." }

Add-Type -Path (Join-Path $PSScriptRoot "windows_token_acquisition_probe.cs")

# Real runner-thread acquisition: either thread impersonation or the exact ERROR_NO_TOKEN fallback.
$real = [Hpr02TokenAcquisitionProbe]::InspectCurrentThread() | ConvertFrom-Json
Write-Host ("HPR02_TOKEN_REAL_EVIDENCE=" + ($real | ConvertTo-Json -Depth 8 -Compress))
if ($real.status -ne "UNKNOWN") { throw "Token probe must remain UNKNOWN; got $($real.status)." }
if ($real.token_source -notin @("THREAD_IMPERSONATION", "PROCESS_FALLBACK_NO_THREAD_TOKEN")) {
    throw "Unexpected token source: $($real.token_source)"
}
if (-not $real.token_user_sid -or $real.token_user_sid -ne $real.evaluated_token_user_sid) {
    throw "The exact duplicated token identity was not verified."
}
if ($real.token_type -notin @("PRIMARY", "IMPERSONATION")) {
    throw "Token type was not classified from the selected Windows token: $($real.token_type)"
}
$levelEvidence = @($real.information_queries | Where-Object { $_.StartsWith("TOKEN_IMPERSONATION_LEVEL:") })
if ($real.token_type -eq "PRIMARY" -and
    ($real.impersonation_level -ne "NOT_APPLICABLE_PRIMARY_TOKEN" -or
     $levelEvidence -notcontains "TOKEN_IMPERSONATION_LEVEL:NOT_APPLICABLE_PRIMARY_TOKEN")) {
    throw "Primary token impersonation level must be explicitly marked not applicable."
}
if ($real.token_type -eq "IMPERSONATION" -and
    ($real.impersonation_level -notin @("SECURITY_ANONYMOUS", "SECURITY_IDENTIFICATION", "SECURITY_IMPERSONATION", "SECURITY_DELEGATION") -or
     -not ($levelEvidence -match "^TOKEN_IMPERSONATION_LEVEL:OK:"))) {
    throw "Impersonation token level was not successfully queried and classified."
}
foreach ($required in @("TOKEN_TYPE:", "TOKEN_IMPERSONATION_LEVEL:", "TOKEN_USER:", "TOKEN_GROUPS:", "TOKEN_RESTRICTED_SIDS:", "TOKEN_INTEGRITY_LEVEL:", "TOKEN_MANDATORY_POLICY:", "TOKEN_PRIVILEGES:")) {
    if (-not (@($real.information_queries) -match [regex]::Escape($required))) {
        throw "Required token information query missing: $required"
    }
}

# Deterministic seam: unexpected thread-token failure must not invoke process fallback.
$unexpected = [Hpr02TokenAcquisitionProbe]::ExerciseUnexpectedErrorNoFallback() | ConvertFrom-Json
Write-Host ("HPR02_TOKEN_UNEXPECTED_ERROR_SEAM=" + ($unexpected | ConvertTo-Json -Depth 8 -Compress))
if ($unexpected.process_fallback_called -ne $false) { throw "Unexpected thread-token error incorrectly fell back to process token." }
if ($unexpected.report.thread_token_error -ne 5 -or $unexpected.report.finding -ne "OPEN_THREAD_TOKEN_FAILED_NO_FALLBACK") {
    throw "Unexpected thread-token error was not preserved as UNKNOWN."
}

# Deterministic seam: only ERROR_NO_TOKEN may invoke process fallback.
$noToken = [Hpr02TokenAcquisitionProbe]::ExerciseNoTokenFallbackBranch() | ConvertFrom-Json
Write-Host ("HPR02_TOKEN_NO_TOKEN_SEAM=" + ($noToken | ConvertTo-Json -Depth 8 -Compress))
if ($noToken.process_fallback_called -ne $true) { throw "ERROR_NO_TOKEN did not take the process-token fallback branch." }
if ($noToken.report.token_source -ne "PROCESS_FALLBACK_NO_THREAD_TOKEN") { throw "Fallback source was not recorded." }
if ($noToken.report.process_token_error -ne 5) { throw "Process-token failure was not preserved." }

Write-Host "Test-only token acquisition branch checks executed; security gate intentionally remains UNKNOWN."
