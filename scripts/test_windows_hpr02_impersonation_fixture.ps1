$ErrorActionPreference = "Stop"
if (-not $IsWindows) { throw "HPR-02 impersonation fixture must run on Windows." }
if (-not (Get-Command New-LocalUser -ErrorAction SilentlyContinue)) { throw "New-LocalUser is unavailable; a fabricated token is not an acceptable substitute." }

$root = Join-Path $env:TEMP ("foq6-hpr02-impersonation-" + [guid]::NewGuid().ToString("N"))
$userName = "foq6imp" + [guid]::NewGuid().ToString("N").Substring(0, 11)
$plainPassword = [Convert]::ToBase64String([Security.Cryptography.RandomNumberGenerator]::GetBytes(36)) + "aA1!"
$securePassword = ConvertTo-SecureString $plainPassword -AsPlainText -Force
$userCreated = $false

function Set-FixtureAcl([string]$Path, [System.Security.Principal.SecurityIdentifier]$ProcessSid, [System.Security.Principal.SecurityIdentifier]$FixtureSid, [bool]$IsDirectory) {
    $acl = Get-Acl -LiteralPath $Path
    $acl.SetAccessRuleProtection($true, $false)
    foreach ($existing in @($acl.Access)) { [void]$acl.RemoveAccessRuleAll($existing) }
    $inheritance = if ($IsDirectory) { [System.Security.AccessControl.InheritanceFlags]::ContainerInherit -bor [System.Security.AccessControl.InheritanceFlags]::ObjectInherit } else { [System.Security.AccessControl.InheritanceFlags]::None }
    $propagation = [System.Security.AccessControl.PropagationFlags]::None
    $allow = [System.Security.AccessControl.AccessControlType]::Allow
    $acl.AddAccessRule([System.Security.AccessControl.FileSystemAccessRule]::new($ProcessSid, [System.Security.AccessControl.FileSystemRights]::FullControl, $inheritance, $propagation, $allow))
    $acl.AddAccessRule([System.Security.AccessControl.FileSystemAccessRule]::new($FixtureSid, [System.Security.AccessControl.FileSystemRights]::ReadAndExecute, $inheritance, $propagation, $allow))
    $systemSid = [System.Security.Principal.SecurityIdentifier]::new("S-1-5-18")
    $acl.AddAccessRule([System.Security.AccessControl.FileSystemAccessRule]::new($systemSid, [System.Security.AccessControl.FileSystemRights]::FullControl, $inheritance, $propagation, $allow))
    Set-Acl -LiteralPath $Path -AclObject $acl
}

try {
    New-LocalUser -Name $userName -Password $securePassword -AccountNeverExpires -PasswordNeverExpires -UserMayNotChangePassword | Out-Null
    $userCreated = $true
    $fixtureUser = Get-LocalUser -Name $userName
    $fixtureSid = [System.Security.Principal.SecurityIdentifier]::new($fixtureUser.Sid.Value)
    $processSid = [System.Security.Principal.WindowsIdentity]::GetCurrent().User

    New-Item -ItemType Directory -Path $root | Out-Null
    $file = Join-Path $root "permission-probe.txt"
    Set-Content -LiteralPath $file -Value "HPR-02 disposable impersonation ACL sentinel" -NoNewline
    Set-FixtureAcl -Path $root -ProcessSid $processSid -FixtureSid $fixtureSid -IsDirectory $true
    Set-FixtureAcl -Path $file -ProcessSid $processSid -FixtureSid $fixtureSid -IsDirectory $false

    Add-Type -Path @((Join-Path $PSScriptRoot "windows_token_acquisition_probe.cs"), (Join-Path $PSScriptRoot "windows_effective_access_probe.cs"), (Join-Path $PSScriptRoot "windows_hpr02_impersonation_fixture.cs"))
    $json = [Hpr02ImpersonationFixture]::Run($userName, $plainPassword, $file)
    $report = $json | ConvertFrom-Json
    Write-Host ("HPR02_IMPERSONATION_FIXTURE=" + ($report | ConvertTo-Json -Depth 12 -Compress))

    if ($report.status -ne "UNKNOWN") { throw "Impersonation fixture must remain UNKNOWN." }
    if ($report.token_source -ne "THREAD_IMPERSONATION") { throw "OpenThreadToken was not used." }
    if ($report.process_user_sid -eq $report.impersonated_user_sid) { throw "Fixture did not use a distinct user SID." }
    if ($report.selected_token_report.token_source -ne "THREAD_IMPERSONATION") { throw "Selected token report does not prove the thread-token branch." }
    if ($report.selected_token_report.token_user_sid -ne $report.impersonated_user_sid) { throw "Selected token SID mismatch." }
    if (-not $report.permissions.thread_read_allowed) { throw "Impersonated identity should be allowed to read the fixture." }
    if ($report.permissions.thread_write_allowed) { throw "Impersonated identity unexpectedly has write access." }
    if ($report.permissions.thread_write_error -ne 5) { throw "Expected ERROR_ACCESS_DENIED (5) for impersonated write; got $($report.permissions.thread_write_error)." }
    if (-not $report.permissions.process_write_after_revert_allowed) { throw "Process identity should regain write access after RevertToSelf." }
    Write-Host "Real impersonation identity selected by OpenThreadToken; differential ACL access observed. Overall ACL/HPR-02 status remains UNKNOWN/FAIL."

    $accessCheckJson = [Hpr02ImpersonationFixture]::InspectEffectiveAccess($userName, $plainPassword, $file)
    $accessCheck = $accessCheckJson | ConvertFrom-Json
    Write-Host ("HPR02_IMPERSONATED_ACCESSCHECK=" + ($accessCheck | ConvertTo-Json -Depth 12 -Compress))
    if ($accessCheck.status -ne "UNKNOWN") { throw "AccessCheck diagnostic must remain UNKNOWN." }
    $during = $accessCheck.during_impersonation
    $afterRevert = $accessCheck.after_revert_baseline
    if ($during.token_source -ne "THREAD_IMPERSONATION") { throw "During-impersonation AccessCheck did not evaluate the real thread token." }
    if ($during.identity_sid -ne $fixtureSid.Value) { throw "During-impersonation identity SID does not match fixture user." }
    if (@($during.operations | Where-Object { -not $_.api_call_succeeded }).Count -gt 0) {
        throw "AccessCheck API failed against the file descriptor after owner/group SID qualification."
    }
    $duringRead = @($during.operations | Where-Object { $_.operation -eq "READ_DATA" }) | Select-Object -First 1
    $duringWrite = @($during.operations | Where-Object { $_.operation -eq "WRITE_DATA" }) | Select-Object -First 1
    if ($null -eq $duringRead -or -not $duringRead.access_granted) { throw "Impersonated AccessCheck should grant fixture READ_DATA." }
    if ($null -eq $duringWrite -or $duringWrite.access_granted) { throw "Impersonated AccessCheck should deny fixture WRITE_DATA." }
    if ($afterRevert.assessment -ne "ACCESSCHECK_CALLER_CONTEXT_DIAGNOSTIC_ONLY") { throw "Missing after-RevertToSelf control result." }
    if (@($afterRevert.operations | Where-Object { -not $_.api_call_succeeded }).Count -gt 0) {
        throw "AccessCheck still fails with the retained impersonation token after RevertToSelf; caller-thread context is not yet isolated."
    }
    $readCheck = @($afterRevert.operations | Where-Object { $_.operation -eq "BASELINE_READ_DATA_EVERYONE" }) | Select-Object -First 1
    $writeCheck = @($afterRevert.operations | Where-Object { $_.operation -eq "BASELINE_WRITE_DATA_DENIED" }) | Select-Object -First 1
    if ($null -eq $readCheck -or -not $readCheck.access_granted) { throw "Post-revert AccessCheck should grant baseline READ_DATA." }
    if ($null -eq $writeCheck -or $writeCheck.access_granted) { throw "Post-revert AccessCheck should deny baseline WRITE_DATA." }
    $retained = $accessCheck.after_revert_retained_tokens
    if ($null -eq $retained) { throw "Missing post-RevertToSelf comparison for retained original and duplicate token handles." }
    if ($retained.assessment -ne "RETAINED_THREAD_TOKEN_VS_DUPLICATE_AFTER_REVERT_DIAGNOSTIC_ONLY") {
        throw "Unexpected retained-token comparison assessment."
    }
    if (-not $retained.target_identity_stable) { throw "Target file identity changed during retained-token comparison." }
    if (-not $retained.same_access_decisions) { throw "Original and duplicate token handles did not produce matching AccessCheck decisions after RevertToSelf." }
    if ($accessCheck.retained_original_token_sid -ne $fixtureSid.Value -or
        $accessCheck.retained_duplicate_token_sid -ne $fixtureSid.Value) {
        throw "Retained original/duplicate token SID does not match the fixture identity."
    }
    $originalRead = @($retained.original_thread_token_operations | Where-Object { $_.operation -eq "READ_DATA" }) | Select-Object -First 1
    $originalWrite = @($retained.original_thread_token_operations | Where-Object { $_.operation -eq "WRITE_DATA" }) | Select-Object -First 1
    $duplicateRead = @($retained.duplicate_thread_token_operations | Where-Object { $_.operation -eq "READ_DATA" }) | Select-Object -First 1
    $duplicateWrite = @($retained.duplicate_thread_token_operations | Where-Object { $_.operation -eq "WRITE_DATA" }) | Select-Object -First 1
    foreach ($operation in @($originalRead, $originalWrite, $duplicateRead, $duplicateWrite)) {
        if ($null -eq $operation -or -not $operation.api_call_succeeded) {
            throw "AccessCheck failed for one of the retained token handles after RevertToSelf."
        }
    }
    if (-not $originalRead.access_granted -or $originalWrite.access_granted -or
        -not $duplicateRead.access_granted -or $duplicateWrite.access_granted) {
        throw "Retained original/duplicate token handles did not preserve the fixture READ-allow / WRITE-deny result."
    }
    $metadata = $accessCheck.retained_token_metadata
    if ($null -eq $metadata) { throw "Missing parsed semantic token metadata comparison." }
    if ($metadata.assessment -ne "TOKEN_METADATA_SEMANTIC_COMPARISON_DIAGNOSTIC_ONLY") {
        throw "Token metadata comparison did not complete: $($metadata.error)"
    }
    if (-not $metadata.semantic_fields_match) { throw "Original and duplicate token semantic security metadata differ." }
    foreach ($token in @($metadata.original, $metadata.duplicate)) {
        if ($token.token_type -ne "IMPERSONATION" -or $token.impersonation_level -ne "SECURITY_IMPERSONATION") {
            throw "Retained token type/impersonation level does not match fixture expectation."
        }
        if ($token.user_sid -ne $fixtureSid.Value) { throw "Retained token user SID mismatch." }
        if ([string]::IsNullOrWhiteSpace($token.mandatory_policy) -or
            $null -eq $token.groups -or $null -eq $token.restricted_sids -or
            $null -eq $token.integrity_sid_and_attributes -or $null -eq $token.privileges) {
            throw "Token metadata comparison omitted a required semantic field."
        }
    }
    if (-not $metadata.instance_identifiers_are_separate) {
        throw "Token instance identifiers were not separated from semantic equality."
    }
    Write-Host ("HPR02_RETAINED_TOKEN_METADATA=" + ($metadata | ConvertTo-Json -Depth 16 -Compress))
    Write-Host "Original OpenThreadToken and its DuplicateToken copy remained usable after RevertToSelf and matched on the same filesystem descriptor; diagnostic only, HPR-02 remains UNKNOWN."

}
finally {
    $cleanupErrors = @()
    if (Test-Path -LiteralPath $root) {
        try { Remove-Item -LiteralPath $root -Recurse -Force -ErrorAction Stop } catch { $cleanupErrors += $_.Exception.Message }
    }
    if ($userCreated) {
        try { Remove-LocalUser -Name $userName -ErrorAction Stop } catch { $cleanupErrors += $_.Exception.Message }
    }
    $plainPassword = $null
    if ($securePassword) { $securePassword.Dispose() }
    if ($cleanupErrors.Count -gt 0) { throw ("Fixture cleanup failed: " + ($cleanupErrors -join "; ")) }
}