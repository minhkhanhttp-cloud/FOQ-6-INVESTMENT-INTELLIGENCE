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
        return $Identity.Translate([System.Security.Principal.SecurityIdentifier]).Value
    } catch {
        return $null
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
    [System.Security.AccessControl.FileSystemRights]::Modify -bor
    [System.Security.AccessControl.FileSystemRights]::FullControl
)

$requested = [System.IO.Path]::GetFullPath($Path)
$item = Get-Item -LiteralPath $requested -Force
$chain = New-Object System.Collections.Generic.List[System.IO.FileSystemInfo]
$current = $item
while ($null -ne $current) {
    $chain.Add($current)
    $parent = $current.Directory
    if ($null -eq $parent) { break }
    $current = $parent
}

$entries = New-Object System.Collections.Generic.List[object]
$issues = New-Object System.Collections.Generic.List[string]
$blocking = New-Object System.Collections.Generic.List[string]

foreach ($node in $chain) {
    if (($node.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
        $issues.Add("REPARSE_POINT:$($node.FullName)")
        continue
    }
    try {
        $acl = Get-Acl -LiteralPath $node.FullName
        foreach ($ace in $acl.Access) {
            $sid = Convert-ToSidString -Identity $ace.IdentityReference
            $rights = [int]$ace.FileSystemRights
            $writeCapable = (($rights -band $writeMask) -ne 0)
            $entry = [pscustomobject]@{
                Path = $node.FullName
                Owner = $acl.Owner
                Identity = [string]$ace.IdentityReference
                Sid = $sid
                Type = [string]$ace.AccessControlType
                Rights = [string]$ace.FileSystemRights
                IsInherited = [bool]$ace.IsInherited
                InheritanceFlags = [string]$ace.InheritanceFlags
                PropagationFlags = [string]$ace.PropagationFlags
                WriteCapableMask = $writeCapable
            }
            $entries.Add($entry)

            if ($null -eq $sid) {
                $issues.Add("UNRESOLVED_SID:$($node.FullName):$($ace.IdentityReference)")
            } elseif ($ace.AccessControlType -eq [System.Security.AccessControl.AccessControlType]::Allow -and $writeCapable) {
                if (($broadPrincipals -contains $sid) -or (($allowedSids -notcontains $sid) -and ($sid -notlike "S-1-5-21-*"))) {
                    # Broad well-known principals are immediately flagged.
                    # Other non-trusted SIDs are reported for review, not assumed harmless.
                    $blocking.Add("WRITE_ACE:$($node.FullName):$sid:$($ace.FileSystemRights)")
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

[pscustomobject]@{
    schema_version = "0.1"
    status = $status
    assessment = "READ_ONLY_ACL_INVENTORY_NOT_EFFECTIVE_ACCESS"
    requested_path = $requested
    inspected_paths = @($chain | ForEach-Object { $_.FullName })
    expected_trusted_sid = $trustedSid
    approved_builtin_sids = $trustedBuiltins
    entries = @($entries)
    blocking_findings = @($blocking)
    unknown_findings = @($issues)
    limitations = @(
        "This is an ACL inventory, not a Windows Authz effective-access calculation.",
        "No PASS result is possible from this script.",
        "A clean inventory does not close concurrent path-replacement races.",
        "No ACL, owner, file, directory, or recovery artifact is modified."
    )
} | ConvertTo-Json -Depth 8
