[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Path,

    [Parameter(Mandatory = $true)]
    [string]$ExpectedTrustedSid
)

# Read-only ACL inventory. This script deliberately never returns PASS:
# it does not implement Windows' complete effective-access algorithm.
$ErrorActionPreference = "Stop"

function Convert-ToSidString {
    param([System.Security.Principal.IdentityReference]$Identity)
    try {
        if ($Identity -is [System.Security.Principal.SecurityIdentifier]) {
            return $Identity.Value
        }
        return $Identity.Translate([System.Security.Principal.SecurityIdentifier]).Value
    } catch {
        return $null
    }
}

function Convert-OwnerToSidString {
    param([string]$Owner)
    if ([string]::IsNullOrWhiteSpace($Owner)) { return $null }
    try {
        return ([System.Security.Principal.SecurityIdentifier]$Owner).Value
    } catch {
        try {
            return ([System.Security.Principal.NTAccount]$Owner).Translate([System.Security.Principal.SecurityIdentifier]).Value
        } catch {
            return $null
        }
    }
}

$trustedSid = $null
try {
    $trustedSid = ([System.Security.Principal.SecurityIdentifier]$ExpectedTrustedSid).Value
} catch {
    throw "ExpectedTrustedSid must be a valid SID (for example, S-1-5-21-...)."
}

$trustedBuiltins = @("S-1-5-18", "S-1-5-32-544") # SYSTEM, local Administrators
$broadPrincipals = @(
    "S-1-1-0",      # Everyone
    "S-1-5-11",     # Authenticated Users
    "S-1-5-32-545", # BUILTIN\Users
    "S-1-5-4",      # Interactive
    "S-1-5-2"       # Network
)
$allowedSids = @($trustedSid) + $trustedBuiltins
$writeMask = [int](
    [System.Security.AccessControl.FileSystemRights]::WriteData -bor
    [System.Security.AccessControl.FileSystemRights]::AppendData -bor
    [System.Security.AccessControl.FileSystemRights]::CreateFiles -bor
    [System.Security.AccessControl.FileSystemRights]::CreateDirectories -bor
    [System.Security.AccessControl.FileSystemRights]::WriteAttributes -bor
    [System.Security.AccessControl.FileSystemRights]::WriteExtendedAttributes -bor
    [System.Security.AccessControl.FileSystemRights]::Delete -bor
    [System.Security.AccessControl.FileSystemRights]::DeleteSubdirectoriesAndFiles -bor
    [System.Security.AccessControl.FileSystemRights]::ChangePermissions -bor
    [System.Security.AccessControl.FileSystemRights]::TakeOwnership -bor
    [System.Security.AccessControl.FileSystemRights]::Write
)

$identity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
$currentGroupSids = @()
$tokenGroupIssues = New-Object System.Collections.Generic.List[string]
foreach ($group in $identity.Groups) {
    $groupSid = Convert-ToSidString -Identity $group
    if ($null -eq $groupSid) {
        $tokenGroupIssues.Add("TOKEN_GROUP_SID_UNRESOLVED:$([string]$group)")
    } else {
        $currentGroupSids += $groupSid
    }
}
$currentIdentitySid = $null
if ($null -ne $identity.User) { $currentIdentitySid = $identity.User.Value }
$requested = [System.IO.Path]::GetFullPath($Path)
try {
    $item = Get-Item -LiteralPath $requested -Force -ErrorAction Stop
} catch {
    [ordered]@{
        schema_version = "0.2"
        status = "UNKNOWN"
        assessment = "READ_ONLY_ACL_INVENTORY_NOT_EFFECTIVE_ACCESS"
        requested_path = $requested
        inspected_paths = @()
        expected_trusted_sid = $trustedSid
        current_identity_name = $identity.Name
        current_identity_sid = $currentIdentitySid
        current_group_sids = @($currentGroupSids)
        path_records = @()
        entries = @()
        blocking_findings = @()
        unknown_findings = @("TARGET_PATH_UNAVAILABLE:$($_.Exception.Message)") + $tokenGroupIssues.ToArray()
        limitations = @("Target path could not be opened for inspection; no PASS is possible.")
    } | ConvertTo-Json -Depth 8
    return
}
$chain = New-Object System.Collections.Generic.List[System.IO.FileSystemInfo]
$current = $item
while ($null -ne $current) {
    $chain.Add($current)
    $parent = $current.Directory
    if ($null -eq $parent) { break }
    $current = $parent
}

$entries = New-Object System.Collections.Generic.List[object]
$pathRecords = New-Object System.Collections.Generic.List[object]
$issues = New-Object System.Collections.Generic.List[string]
foreach ($tokenIssue in $tokenGroupIssues) { $issues.Add($tokenIssue) }
$blocking = New-Object System.Collections.Generic.List[string]

foreach ($node in $chain) {
    if (($node.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
        $issues.Add("REPARSE_POINT:$($node.FullName)")
        continue
    }
    try {
        $acl = Get-Acl -LiteralPath $node.FullName
        $pathRecords.Add([ordered]@{
            Path = $node.FullName
            Owner = $acl.Owner
            OwnerSid = (Convert-OwnerToSidString -Owner ([string]$acl.Owner))
            AreAccessRulesProtected = [bool]$acl.AreAccessRulesProtected
            AreAccessRulesCanonical = [bool]$acl.AreAccessRulesCanonical
            Sddl = [string]$acl.Sddl
        })
        foreach ($ace in $acl.Access) {
            $sid = Convert-ToSidString -Identity $ace.IdentityReference
            $rights = [int]$ace.FileSystemRights
            $writeCapable = (($rights -band $writeMask) -ne 0)
            $entry = [ordered]@{
                Path = $node.FullName
                Owner = $acl.Owner
                OwnerSid = (Convert-OwnerToSidString -Owner ([string]$acl.Owner))
                AreAccessRulesProtected = [bool]$acl.AreAccessRulesProtected
                AreAccessRulesCanonical = [bool]$acl.AreAccessRulesCanonical
                Identity = [string]$ace.IdentityReference
                Sid = $sid
                Type = [string]$ace.AccessControlType
                Rights = [string]$ace.FileSystemRights
                IsInherited = [bool]$ace.IsInherited
                InheritanceFlags = [string]$ace.InheritanceFlags
                PropagationFlags = [string]$ace.PropagationFlags
                ReadCapableMask = (($rights -band [int]([System.Security.AccessControl.FileSystemRights]::ReadData -bor [System.Security.AccessControl.FileSystemRights]::ListDirectory -bor [System.Security.AccessControl.FileSystemRights]::ReadAttributes -bor [System.Security.AccessControl.FileSystemRights]::ReadExtendedAttributes -bor [System.Security.AccessControl.FileSystemRights]::ReadPermissions)) -ne 0)
                WriteCapableMask = $writeCapable
            }
            $entries.Add($entry)

            # A SID-form identity reference is not necessarily resolvable to an account.
            # Preserve the SID for diagnostics, but independently test account translation.
            $sidResolvable = $false
            if ($null -ne $sid) {
                try {
                    $sidObject = New-Object System.Security.Principal.SecurityIdentifier($sid)
                    [void]$sidObject.Translate([System.Security.Principal.NTAccount])
                    $sidResolvable = $true
                } catch {
                    $sidResolvable = $false
                }
            }

            if ($null -eq $sid -or -not $sidResolvable) {
                $issues.Add("UNRESOLVED_SID:$($node.FullName):$($ace.IdentityReference)")
            }
            if ($null -ne $sid -and $ace.AccessControlType -eq [System.Security.AccessControl.AccessControlType]::Allow -and $writeCapable) {
                if (($broadPrincipals -contains $sid) -or ($allowedSids -notcontains $sid)) {
                    # Broad well-known principals are immediately flagged.
                    # Other non-trusted SIDs are reported for review, not assumed harmless.
                    $blocking.Add("WRITE_ACE:$($node.FullName):${sid}:$($ace.FileSystemRights)")
                }
            }
        }
    } catch {
        $issues.Add("ACL_READ_FAILED:$($node.FullName):$($_.Exception.Message)")
    }
}

if ($blocking.Count -gt 0) {
    $status = "BLOCKED"
} else {
    # Absence of an obvious broad ACE is not proof of effective access safety.
    $status = "UNKNOWN"
}
if ($issues.Count -gt 0 -and $status -ne "BLOCKED") {
    $status = "UNKNOWN"
}

$inspectedPaths = New-Object System.Collections.Generic.List[string]
foreach ($chainNode in $chain) {
    [void]$inspectedPaths.Add([string]$chainNode.FullName)
}

[ordered]@{
    schema_version = "0.2"
    status = $status
    assessment = "READ_ONLY_ACL_INVENTORY_NOT_EFFECTIVE_ACCESS"
    requested_path = $requested
    inspected_paths = @($inspectedPaths.ToArray())
    expected_trusted_sid = $trustedSid
    current_identity_name = $identity.Name
    current_identity_sid = $currentIdentitySid
    current_group_sids = @($currentGroupSids)
    approved_builtin_sids = $trustedBuiltins
    path_records = $pathRecords.ToArray()
    entries = $entries.ToArray()
    blocking_findings = $blocking.ToArray()
    unknown_findings = $issues.ToArray()
    limitations = @(
        "This is an ACL inventory, not a Windows Authz effective-access calculation.",
        "No PASS result is possible from this script.",
        "A clean inventory does not close concurrent path-replacement races.",
        "No ACL, owner, file, directory, or recovery artifact is modified."
    )
} | ConvertTo-Json -Depth 8
