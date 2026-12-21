using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.IO;
using System.Runtime.InteropServices;
using System.Security.Principal;
using System.Text.Json;
using Microsoft.Win32.SafeHandles;

public static class WindowsEffectiveAccessProbe
{
    private const uint GENERIC_READ = 0x80000000;
    private const uint GENERIC_WRITE = 0x40000000;
    private const uint GENERIC_EXECUTE = 0x20000000;
    private const uint GENERIC_ALL = 0x10000000;
    private const uint FILE_READ_ATTRIBUTES = 0x00000080;
    private const uint READ_CONTROL = 0x00020000;
    private const uint OPEN_EXISTING = 3;
    private const uint FILE_SHARE_READ = 1;
    private const uint FILE_SHARE_WRITE = 2;
    private const uint FILE_SHARE_DELETE = 4;
    private const uint FILE_FLAG_BACKUP_SEMANTICS = 0x02000000;
    private const uint FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000;
    private const int FileAttributeTagInfo = 9;
    private const uint OWNER_SECURITY_INFORMATION = 0x00000001;
    private const uint GROUP_SECURITY_INFORMATION = 0x00000002;
    private const uint DACL_SECURITY_INFORMATION = 0x00000004;
    private const uint SE_FILE_OBJECT = 1;
    private const uint TOKEN_QUERY = 0x0008;
    private const uint TOKEN_DUPLICATE = 0x0002;
    private const int ERROR_NO_TOKEN = 1008;
    private const int ERROR_INSUFFICIENT_BUFFER = 122;
    private const ushort SE_SELF_RELATIVE = 0x8000;
    private const int SecurityImpersonation = 2;
    private const uint TokenPrimary = 1;
    private const uint TokenImpersonation = 2;

    [StructLayout(LayoutKind.Sequential)]
    private struct GENERIC_MAPPING
    {
        public uint GenericRead;
        public uint GenericWrite;
        public uint GenericExecute;
        public uint GenericAll;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct FILE_ATTRIBUTE_TAG_INFO
    {
        public uint FileAttributes;
        public uint ReparseTag;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct BY_HANDLE_FILE_INFORMATION
    {
        public uint FileAttributes;
        public System.Runtime.InteropServices.ComTypes.FILETIME CreationTime;
        public System.Runtime.InteropServices.ComTypes.FILETIME LastAccessTime;
        public System.Runtime.InteropServices.ComTypes.FILETIME LastWriteTime;
        public uint VolumeSerialNumber;
        public uint FileSizeHigh;
        public uint FileSizeLow;
        public uint NumberOfLinks;
        public uint FileIndexHigh;
        public uint FileIndexLow;
    }

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern SafeFileHandle CreateFile(
        string fileName, uint desiredAccess, uint shareMode, IntPtr securityAttributes,
        uint creationDisposition, uint flagsAndAttributes, IntPtr templateFile);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool GetFileInformationByHandle(
        SafeFileHandle handle, out BY_HANDLE_FILE_INFORMATION information);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool GetFileInformationByHandleEx(
        SafeFileHandle handle, int informationClass, out FILE_ATTRIBUTE_TAG_INFO information, uint bufferSize);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern uint GetSecurityInfo(
        SafeFileHandle handle, uint objectType, uint securityInfo,
        out IntPtr owner, out IntPtr group, out IntPtr dacl, out IntPtr sacl, out IntPtr securityDescriptor);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool OpenThreadToken(IntPtr threadHandle, uint desiredAccess, bool openAsSelf, out IntPtr tokenHandle);

    [DllImport("kernel32.dll")]
    private static extern IntPtr GetCurrentThread();

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool OpenProcessToken(IntPtr processHandle, uint desiredAccess, out IntPtr tokenHandle);

    [DllImport("kernel32.dll")]
    private static extern IntPtr GetCurrentProcess();

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool DuplicateToken(IntPtr existingToken, int impersonationLevel, out IntPtr duplicateTokenHandle);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool InitializeSecurityDescriptor(IntPtr securityDescriptor, uint revision);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool InitializeAcl(IntPtr acl, uint aclLength, uint aclRevision);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool AddAccessAllowedAce(IntPtr acl, uint aclRevision, uint accessMask, IntPtr sid);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool SetSecurityDescriptorDacl(IntPtr securityDescriptor, bool daclPresent, IntPtr dacl, bool daclDefaulted);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool SetSecurityDescriptorOwner(IntPtr securityDescriptor, IntPtr owner, bool ownerDefaulted);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool SetSecurityDescriptorGroup(IntPtr securityDescriptor, IntPtr group, bool groupDefaulted);

    [DllImport("advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern bool ConvertStringSidToSid(string stringSid, out IntPtr sid);

    [StructLayout(LayoutKind.Sequential)] private struct SID_AND_ATTRIBUTES { public IntPtr Sid; public uint Attributes; }
    [StructLayout(LayoutKind.Sequential)] private struct TOKEN_GROUPS_HEADER { public uint Count; public SID_AND_ATTRIBUTES First; }
    [StructLayout(LayoutKind.Sequential)] private struct LUID_AND_ATTRIBUTES { public uint Low; public int High; public uint Attributes; }
    [StructLayout(LayoutKind.Sequential)] private struct TOKEN_PRIVILEGES_HEADER { public uint Count; public LUID_AND_ATTRIBUTES First; }
    [DllImport("advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)] private static extern bool ConvertSidToStringSid(IntPtr sid, out IntPtr text);
    [DllImport("advapi32.dll", SetLastError = true)] private static extern bool GetTokenInformation(IntPtr token, int infoClass, IntPtr buffer, int length, out int returned);
    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool AccessCheck(
        IntPtr securityDescriptor, IntPtr clientToken, uint desiredAccess,
        ref GENERIC_MAPPING genericMapping, IntPtr privilegeSet, ref uint privilegeSetLength,
        out uint grantedAccess, out bool accessStatus);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool GetSecurityDescriptorControl(
        IntPtr securityDescriptor, out ushort control, out uint revision);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool IsValidSecurityDescriptor(IntPtr securityDescriptor);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool GetSecurityDescriptorDacl(
        IntPtr securityDescriptor, out bool daclPresent, out IntPtr dacl, out bool daclDefaulted);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool IsValidAcl(IntPtr acl);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool MakeAbsoluteSD(
        IntPtr selfRelativeSecurityDescriptor,
        IntPtr absoluteSecurityDescriptor, ref uint absoluteSecurityDescriptorSize,
        IntPtr dacl, ref uint daclSize, IntPtr sacl, ref uint saclSize,
        IntPtr owner, ref uint ownerSize, IntPtr primaryGroup, ref uint primaryGroupSize);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr handle);

    [DllImport("kernel32.dll")]
    private static extern IntPtr LocalFree(IntPtr memory);

    private sealed class ProbeResult
    {
        public string schema_version { get; set; }
        public string assessment { get; set; }
        public string status { get; set; }
        public string path { get; set; }
        public string identity_sid { get; set; }
        public string token_source { get; set; }
        public int thread_token_error { get; set; }
        public string object_type { get; set; }
        public string file_identity_before { get; set; }
        public string file_identity_after { get; set; }
        public bool reparse_point { get; set; }
        public string owner_sid { get; set; }
        public string dacl_state { get; set; }
        public string security_descriptor_format { get; set; }
        public List<OperationResult> operations { get; set; }
        public List<OperationResult> original_token_operations { get; set; }
        public List<OperationResult> duplicate_token_operations { get; set; }
        public List<OperationResult> baseline_accesscheck_operations { get; set; }
        public List<string> unknown_findings { get; set; }
        public List<string> limitations { get; set; }
    }

    private sealed class OperationResult
    {
        public string operation { get; set; }
        public uint requested_access { get; set; }
        public bool api_call_succeeded { get; set; }
        public bool access_granted { get; set; }
        public uint granted_access { get; set; }
        public int win32_error { get; set; }
        public int privilege_buffer_bytes { get; set; }
    }

    private static string Identity(BY_HANDLE_FILE_INFORMATION i)
    {
        return i.VolumeSerialNumber.ToString("X8") + ":" +
            i.FileIndexHigh.ToString("X8") + i.FileIndexLow.ToString("X8");
    }

    // A deliberately simple absolute descriptor provides a control for the AccessCheck
    // P/Invoke and token handle, independent of GetSecurityInfo/MakeAbsoluteSD output.
    private static List<OperationResult> CheckKnownGoodAbsoluteDescriptor(
        IntPtr token, GENERIC_MAPPING mapping, List<string> findings)
    {
        const uint ACL_REVISION = 2;
        const uint SECURITY_DESCRIPTOR_REVISION = 1;
        const uint FILE_READ_DATA = 0x00000001;
        const uint FILE_WRITE_DATA = 0x00000002;
        IntPtr securityDescriptor = Marshal.AllocHGlobal(64);
        IntPtr acl = Marshal.AllocHGlobal(1024);
        IntPtr everyoneSid = IntPtr.Zero;
        List<OperationResult> results = new List<OperationResult>();
        try
        {
            if (!ConvertStringSidToSid("S-1-1-0", out everyoneSid))
            {
                findings.Add("BASELINE_SID_CONVERSION_FAILED:" + Marshal.GetLastWin32Error());
                return results;
            }
            if (!InitializeSecurityDescriptor(securityDescriptor, SECURITY_DESCRIPTOR_REVISION))
            {
                findings.Add("BASELINE_SD_INITIALIZATION_FAILED:" + Marshal.GetLastWin32Error());
                return results;
            }
            if (!InitializeAcl(acl, 1024, ACL_REVISION))
            {
                findings.Add("BASELINE_ACL_INITIALIZATION_FAILED:" + Marshal.GetLastWin32Error());
                return results;
            }
            if (!AddAccessAllowedAce(acl, ACL_REVISION, FILE_READ_DATA, everyoneSid))
            {
                findings.Add("BASELINE_ACE_CREATION_FAILED:" + Marshal.GetLastWin32Error());
                return results;
            }
            if (!SetSecurityDescriptorDacl(securityDescriptor, true, acl, false))
            {
                findings.Add("BASELINE_DACL_ASSIGNMENT_FAILED:" + Marshal.GetLastWin32Error());
                return results;
            }
            // AccessCheck requires both owner and group SIDs in the descriptor.
            if (!SetSecurityDescriptorOwner(securityDescriptor, everyoneSid, false) ||
                !SetSecurityDescriptorGroup(securityDescriptor, everyoneSid, false))
            {
                findings.Add("BASELINE_OWNER_GROUP_ASSIGNMENT_FAILED:" + Marshal.GetLastWin32Error());
                return results;
            }
            bool sdValid = IsValidSecurityDescriptor(securityDescriptor);
            bool daclPresent, daclDefaulted;
            IntPtr daclPointer;
            bool daclQuery = GetSecurityDescriptorDacl(
                securityDescriptor, out daclPresent, out daclPointer, out daclDefaulted);
            bool aclValid = daclQuery && daclPresent && daclPointer != IntPtr.Zero && IsValidAcl(daclPointer);
            findings.Add("BASELINE_SD_VALIDATION:IS_VALID_SD=" + sdValid +
                ":DACL_QUERY_OK=" + daclQuery + ":DACL_PRESENT=" + daclPresent +
                ":DACL_VALID=" + aclValid);
            results.Add(Check(securityDescriptor, token, mapping, "BASELINE_READ_DATA_EVERYONE", FILE_READ_DATA));
            results.Add(Check(securityDescriptor, token, mapping, "BASELINE_WRITE_DATA_DENIED", FILE_WRITE_DATA));
            return results;
        }
        finally
        {
            if (everyoneSid != IntPtr.Zero) LocalFree(everyoneSid);
            Marshal.FreeHGlobal(acl);
            Marshal.FreeHGlobal(securityDescriptor);
        }
    }

    public static string CheckAccessCheckControl(IntPtr token)
    {
        List<string> findings = new List<string>();
        GENERIC_MAPPING mapping = new GENERIC_MAPPING();
        mapping.GenericRead = 0x00120089;
        mapping.GenericWrite = 0x00120116;
        mapping.GenericExecute = 0x001200A0;
        mapping.GenericAll = 0x001F01FF;
        List<OperationResult> operations = CheckKnownGoodAbsoluteDescriptor(token, mapping, findings);
        return JsonSerializer.Serialize(new {
            status = "UNKNOWN",
            assessment = "ACCESSCHECK_CALLER_CONTEXT_DIAGNOSTIC_ONLY",
            operations = operations,
            findings = findings
        });
    }

    private static OperationResult Check(
        IntPtr descriptor, IntPtr token, GENERIC_MAPPING mapping, string name, uint mask)
    {
        OperationResult result = new OperationResult();
        result.operation = name;
        result.requested_access = mask;
        uint length = 1024;
        IntPtr privilegeSet = Marshal.AllocHGlobal((int)length);
        try
        {
            uint granted;
            bool allowed;
            bool ok = AccessCheck(descriptor, token, mask, ref mapping, privilegeSet,
                ref length, out granted, out allowed);
            int error = ok ? 0 : Marshal.GetLastWin32Error();
            if (!ok && length > 0 && length <= 1024 * 1024)
            {
                Marshal.FreeHGlobal(privilegeSet);
                privilegeSet = Marshal.AllocHGlobal((int)length);
                ok = AccessCheck(descriptor, token, mask, ref mapping, privilegeSet,
                    ref length, out granted, out allowed);
                error = ok ? 0 : Marshal.GetLastWin32Error();
            }
            result.api_call_succeeded = ok;
            result.access_granted = ok && allowed;
            result.granted_access = ok ? granted : 0;
            result.win32_error = error;
            result.privilege_buffer_bytes = (int)length;
            return result;
        }
        finally
        {
            Marshal.FreeHGlobal(privilegeSet);
        }
    }

    public static string Inspect(string path)
    {
        ProbeResult report = new ProbeResult();
        report.schema_version = "0.1";
        report.assessment = "NATIVE_ACCESSCHECK_SPIKE_NOT_QUALIFIED";
        report.status = "UNKNOWN";
        report.path = Path.GetFullPath(path);
        report.operations = new List<OperationResult>();
        report.original_token_operations = new List<OperationResult>();
        report.duplicate_token_operations = new List<OperationResult>();
        report.baseline_accesscheck_operations = new List<OperationResult>();
        report.unknown_findings = new List<string>();
        report.limitations = new List<string>();
        report.limitations.Add("Prototype only: token group attributes, restricted SIDs, integrity level, privileges, AuthzAccessCheck comparison, and full race resistance are not yet qualified.");
        report.limitations.Add("No PASS status is possible from this probe. Do not use it as a production security gate.");

        IntPtr token = IntPtr.Zero;
        IntPtr impersonationToken = IntPtr.Zero;
        IntPtr owner = IntPtr.Zero, group = IntPtr.Zero, dacl = IntPtr.Zero, sacl = IntPtr.Zero, descriptor = IntPtr.Zero;
        IntPtr absoluteDescriptor = IntPtr.Zero, absoluteDacl = IntPtr.Zero, absoluteSacl = IntPtr.Zero, absoluteOwner = IntPtr.Zero, absoluteGroup = IntPtr.Zero;
        IntPtr accessDescriptor = IntPtr.Zero;

        using (SafeFileHandle handle = CreateFile(
            report.path, READ_CONTROL | FILE_READ_ATTRIBUTES,
            FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
            IntPtr.Zero, OPEN_EXISTING,
            FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, IntPtr.Zero))
        {
            if (handle == null || handle.IsInvalid)
            {
                report.unknown_findings.Add("TARGET_HANDLE_OPEN_FAILED:" + Marshal.GetLastWin32Error());
                return JsonSerializer.Serialize(report);
            }

            BY_HANDLE_FILE_INFORMATION before;
            FILE_ATTRIBUTE_TAG_INFO tag;
            if (!GetFileInformationByHandle(handle, out before) ||
                !GetFileInformationByHandleEx(handle, FileAttributeTagInfo, out tag,
                    (uint)Marshal.SizeOf(typeof(FILE_ATTRIBUTE_TAG_INFO))))
            {
                report.unknown_findings.Add("HANDLE_METADATA_QUERY_FAILED:" + Marshal.GetLastWin32Error());
                return JsonSerializer.Serialize(report);
            }

            report.file_identity_before = Identity(before);
            report.object_type = (tag.FileAttributes & 0x10) != 0 ? "DIRECTORY" : "FILE";
            report.reparse_point = (tag.FileAttributes & 0x400) != 0;

            try
            {
                using (WindowsIdentity current = WindowsIdentity.GetCurrent())
                {
                    report.identity_sid = current.User == null ? null : current.User.Value;
                }

                if (report.reparse_point)
                {
                    report.unknown_findings.Add("REPARSE_POINT_PRESENT");
                    return JsonSerializer.Serialize(report);
                }

                // Select the effective token exactly once: thread impersonation first,
                // with process-token fallback permitted only for ERROR_NO_TOKEN.
                if (OpenThreadToken(GetCurrentThread(), TOKEN_QUERY | TOKEN_DUPLICATE, true, out token))
                {
                    report.token_source = "THREAD_IMPERSONATION";
                    if (token == IntPtr.Zero)
                    {
                        report.unknown_findings.Add("OPEN_THREAD_TOKEN_RETURNED_NULL_HANDLE");
                        return JsonSerializer.Serialize(report);
                    }
                }
                else
                {
                    report.thread_token_error = Marshal.GetLastWin32Error();
                    if (report.thread_token_error != ERROR_NO_TOKEN)
                    {
                        report.unknown_findings.Add("OPEN_THREAD_TOKEN_FAILED_NO_FALLBACK:" + report.thread_token_error);
                        return JsonSerializer.Serialize(report);
                    }
                    report.token_source = "PROCESS_FALLBACK_NO_THREAD_TOKEN";
                    if (!OpenProcessToken(GetCurrentProcess(), TOKEN_QUERY | TOKEN_DUPLICATE, out token))
                    {
                        report.unknown_findings.Add("OPEN_PROCESS_TOKEN_FAILED:" + Marshal.GetLastWin32Error());
                        return JsonSerializer.Serialize(report);
                    }
                }
                if (!DuplicateToken(token, SecurityImpersonation, out impersonationToken))
                {
                    report.unknown_findings.Add("DUPLICATE_IMPERSONATION_TOKEN_FAILED:" + Marshal.GetLastWin32Error());
                    return JsonSerializer.Serialize(report);
                }

                uint status = GetSecurityInfo(handle, SE_FILE_OBJECT,
                    OWNER_SECURITY_INFORMATION | GROUP_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION,
                    out owner, out group, out dacl, out sacl, out descriptor);
                if (status != 0 || descriptor == IntPtr.Zero)
                {
                    report.unknown_findings.Add("GET_SECURITY_INFO_FAILED:" + status);
                    return JsonSerializer.Serialize(report);
                }

                if (dacl == IntPtr.Zero)
                {
                    report.dacl_state = "NULL_OR_ABSENT";
                    report.unknown_findings.Add("NULL_OR_ABSENT_DACL_UNQUALIFIED");
                    return JsonSerializer.Serialize(report);
                }
                report.dacl_state = "PRESENT";

                // GetSecurityInfo returns a self-relative security descriptor on Windows.
                // AccessCheck requires an absolute SECURITY_DESCRIPTOR; convert explicitly
                // and retain all backing buffers until every AccessCheck call has finished.
                ushort descriptorControl;
                uint descriptorRevision;
                if (!GetSecurityDescriptorControl(descriptor, out descriptorControl, out descriptorRevision))
                {
                    report.unknown_findings.Add("GET_SECURITY_DESCRIPTOR_CONTROL_FAILED:" + Marshal.GetLastWin32Error());
                    return JsonSerializer.Serialize(report);
                }
                if ((descriptorControl & SE_SELF_RELATIVE) != 0)
                {
                    report.security_descriptor_format = "SELF_RELATIVE_CONVERTED_TO_ABSOLUTE";
                    uint absoluteSize = 0, daclSize = 0, saclSize = 0, ownerSize = 0, groupSize = 0;
                    bool sizingResult = MakeAbsoluteSD(descriptor, IntPtr.Zero, ref absoluteSize,
                        IntPtr.Zero, ref daclSize, IntPtr.Zero, ref saclSize,
                        IntPtr.Zero, ref ownerSize, IntPtr.Zero, ref groupSize);
                    int sizingError = Marshal.GetLastWin32Error();
                    // Owner, group, and SACL components may legitimately be absent;
                    // MakeAbsoluteSD reports zero size for those components. A present
                    // DACL must have storage, while the absolute descriptor itself must
                    // always have a non-zero size.
                    if (sizingResult || sizingError != ERROR_INSUFFICIENT_BUFFER ||
                        absoluteSize == 0 || daclSize == 0)
                    {
                        report.unknown_findings.Add(
                            "MAKE_ABSOLUTE_SD_SIZE_QUERY_FAILED:" + sizingError +
                            ":ABS=" + absoluteSize + ":DACL=" + daclSize +
                            ":SACL=" + saclSize + ":OWNER=" + ownerSize +
                            ":GROUP=" + groupSize);
                        return JsonSerializer.Serialize(report);
                    }
                    absoluteDescriptor = Marshal.AllocHGlobal((int)absoluteSize);
                    if (daclSize > 0) absoluteDacl = Marshal.AllocHGlobal((int)daclSize);
                    if (saclSize > 0) absoluteSacl = Marshal.AllocHGlobal((int)saclSize);
                    if (ownerSize > 0) absoluteOwner = Marshal.AllocHGlobal((int)ownerSize);
                    if (groupSize > 0) absoluteGroup = Marshal.AllocHGlobal((int)groupSize);
                    if (!MakeAbsoluteSD(descriptor, absoluteDescriptor, ref absoluteSize,
                        absoluteDacl, ref daclSize, absoluteSacl, ref saclSize,
                        absoluteOwner, ref ownerSize, absoluteGroup, ref groupSize))
                    {
                        report.unknown_findings.Add("MAKE_ABSOLUTE_SD_FAILED:" + Marshal.GetLastWin32Error());
                        return JsonSerializer.Serialize(report);
                    }
                    accessDescriptor = absoluteDescriptor;
                }
                else
                {
                    report.security_descriptor_format = "ABSOLUTE";
                    accessDescriptor = descriptor;
                }

                // Validate the converted descriptor and its DACL independently before
                // calling AccessCheck. ERROR_INVALID_SECURITY_DESCR must not be
                // attributed to token selection without this structural evidence.
                bool absoluteDescriptorValid = IsValidSecurityDescriptor(accessDescriptor);
                bool absoluteDaclPresent = false, absoluteDaclDefaulted = false;
                IntPtr absoluteDaclPointer = IntPtr.Zero;
                bool absoluteDaclQueryOk = GetSecurityDescriptorDacl(
                    accessDescriptor, out absoluteDaclPresent, out absoluteDaclPointer,
                    out absoluteDaclDefaulted);
                bool absoluteDaclValid = absoluteDaclQueryOk &&
                    absoluteDaclPresent && absoluteDaclPointer != IntPtr.Zero &&
                    IsValidAcl(absoluteDaclPointer);
                report.unknown_findings.Add(
                    "SD_VALIDATION:IS_VALID_SD=" + absoluteDescriptorValid +
                    ":DACL_QUERY_OK=" + absoluteDaclQueryOk +
                    ":DACL_PRESENT=" + absoluteDaclPresent +
                    ":DACL_POINTER_NONZERO=" + (absoluteDaclPointer != IntPtr.Zero) +
                    ":DACL_VALID=" + absoluteDaclValid +
                    ":DACL_DEFAULTED=" + absoluteDaclDefaulted);

                GENERIC_MAPPING mapping = new GENERIC_MAPPING();
                mapping.GenericRead = 0x00120089;
                mapping.GenericWrite = 0x00120116;
                mapping.GenericExecute = 0x001200A0;
                mapping.GenericAll = 0x001F01FF;

                // First validate AccessCheck itself against a minimal, independently-built
                // absolute descriptor. If this succeeds while the filesystem descriptor fails,
                // focus the next investigation on GetSecurityInfo/MakeAbsoluteSD output.
                // AccessCheck requires an impersonation token. When the selected
                // effective token is a process primary token, use the duplicate
                // impersonation token created above for this baseline control.
                report.baseline_accesscheck_operations = CheckKnownGoodAbsoluteDescriptor(
                    impersonationToken, mapping, report.unknown_findings);

                // Differential experiment: same absolute descriptor, same desired-access masks,
                // first with the original OpenThreadToken handle, then with DuplicateToken output.
                // This is diagnostic evidence only; it does not upgrade the security gate.
                if (report.object_type == "FILE")
                {
                    report.original_token_operations.Add(Check(accessDescriptor, token, mapping, "READ_DATA", 0x00000001));
                    report.original_token_operations.Add(Check(accessDescriptor, token, mapping, "WRITE_DATA", 0x00000002));
                    report.original_token_operations.Add(Check(accessDescriptor, token, mapping, "APPEND_DATA", 0x00000004));
                    report.original_token_operations.Add(Check(accessDescriptor, token, mapping, "WRITE_ATTRIBUTES", 0x00000100));
                    report.original_token_operations.Add(Check(accessDescriptor, token, mapping, "DELETE", 0x00010000));
                    report.duplicate_token_operations.Add(Check(accessDescriptor, impersonationToken, mapping, "READ_DATA", 0x00000001));
                    report.duplicate_token_operations.Add(Check(accessDescriptor, impersonationToken, mapping, "WRITE_DATA", 0x00000002));
                    report.duplicate_token_operations.Add(Check(accessDescriptor, impersonationToken, mapping, "APPEND_DATA", 0x00000004));
                    report.duplicate_token_operations.Add(Check(accessDescriptor, impersonationToken, mapping, "WRITE_ATTRIBUTES", 0x00000100));
                    report.duplicate_token_operations.Add(Check(accessDescriptor, impersonationToken, mapping, "DELETE", 0x00010000));
                }
                else
                {
                    report.original_token_operations.Add(Check(accessDescriptor, token, mapping, "LIST_DIRECTORY", 0x00000001));
                    report.original_token_operations.Add(Check(accessDescriptor, token, mapping, "CREATE_FILE", 0x00000002));
                    report.original_token_operations.Add(Check(accessDescriptor, token, mapping, "CREATE_DIRECTORY", 0x00000004));
                    report.original_token_operations.Add(Check(accessDescriptor, token, mapping, "DELETE_CHILD", 0x00000040));
                    report.original_token_operations.Add(Check(accessDescriptor, token, mapping, "WRITE_ATTRIBUTES", 0x00000100));
                    report.original_token_operations.Add(Check(accessDescriptor, token, mapping, "DELETE", 0x00010000));
                    report.duplicate_token_operations.Add(Check(accessDescriptor, impersonationToken, mapping, "LIST_DIRECTORY", 0x00000001));
                    report.duplicate_token_operations.Add(Check(accessDescriptor, impersonationToken, mapping, "CREATE_FILE", 0x00000002));
                    report.duplicate_token_operations.Add(Check(accessDescriptor, impersonationToken, mapping, "CREATE_DIRECTORY", 0x00000004));
                    report.duplicate_token_operations.Add(Check(accessDescriptor, impersonationToken, mapping, "DELETE_CHILD", 0x00000040));
                    report.duplicate_token_operations.Add(Check(accessDescriptor, impersonationToken, mapping, "WRITE_ATTRIBUTES", 0x00000100));
                    report.duplicate_token_operations.Add(Check(accessDescriptor, impersonationToken, mapping, "DELETE", 0x00010000));
                }
                report.original_token_operations.Add(Check(accessDescriptor, token, mapping, "WRITE_DACL", 0x00040000));
                report.original_token_operations.Add(Check(accessDescriptor, token, mapping, "TAKE_OWNERSHIP", 0x00080000));
                report.duplicate_token_operations.Add(Check(accessDescriptor, impersonationToken, mapping, "WRITE_DACL", 0x00040000));
                report.duplicate_token_operations.Add(Check(accessDescriptor, impersonationToken, mapping, "TAKE_OWNERSHIP", 0x00080000));
                report.operations.AddRange(report.duplicate_token_operations);

                BY_HANDLE_FILE_INFORMATION after;
                if (!GetFileInformationByHandle(handle, out after))
                {
                    report.unknown_findings.Add("HANDLE_REVALIDATION_FAILED:" + Marshal.GetLastWin32Error());
                }
                else
                {
                    report.file_identity_after = Identity(after);
                    if (report.file_identity_before != report.file_identity_after)
                        report.unknown_findings.Add("HANDLE_IDENTITY_CHANGED");
                }

                foreach (OperationResult operation in report.operations)
                {
                    if (!operation.api_call_succeeded)
                        report.unknown_findings.Add("ACCESSCHECK_API_FAILED:" + operation.operation + ":" + operation.win32_error);
                }
            }
            catch (Exception ex)
            {
                report.unknown_findings.Add("PROBE_EXCEPTION:" + ex.GetType().FullName + ":" + ex.Message);
            }
            finally
            {
                if (absoluteGroup != IntPtr.Zero) Marshal.FreeHGlobal(absoluteGroup);
                if (absoluteOwner != IntPtr.Zero) Marshal.FreeHGlobal(absoluteOwner);
                if (absoluteSacl != IntPtr.Zero) Marshal.FreeHGlobal(absoluteSacl);
                if (absoluteDacl != IntPtr.Zero) Marshal.FreeHGlobal(absoluteDacl);
                if (absoluteDescriptor != IntPtr.Zero) Marshal.FreeHGlobal(absoluteDescriptor);
                if (descriptor != IntPtr.Zero) LocalFree(descriptor);
                if (impersonationToken != IntPtr.Zero) CloseHandle(impersonationToken);
                if (token != IntPtr.Zero) CloseHandle(token);
            }
        }
        return JsonSerializer.Serialize(report);
    }

    // Compare the exact retained OpenThreadToken handle with its DuplicateToken
    // copy after RevertToSelf, against the same real filesystem security descriptor.
    // This isolates token-handle semantics from the current thread impersonation state.
    public static string CompareRetainedTokensAfterRevert(
        string path, IntPtr originalThreadToken, IntPtr duplicateThreadToken)
    {
        IntPtr owner = IntPtr.Zero, group = IntPtr.Zero, dacl = IntPtr.Zero;
        IntPtr sacl = IntPtr.Zero, descriptor = IntPtr.Zero;
        IntPtr absoluteDescriptor = IntPtr.Zero, absoluteDacl = IntPtr.Zero;
        IntPtr absoluteSacl = IntPtr.Zero, absoluteOwner = IntPtr.Zero, absoluteGroup = IntPtr.Zero;
        SafeFileHandle handle = null;
        try
        {
            handle = CreateFile(
                Path.GetFullPath(path), READ_CONTROL | FILE_READ_ATTRIBUTES,
                FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                IntPtr.Zero, OPEN_EXISTING,
                FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, IntPtr.Zero);
            if (handle == null || handle.IsInvalid)
                throw new Win32Exception(Marshal.GetLastWin32Error(), "Retained-token descriptor target open failed.");

            BY_HANDLE_FILE_INFORMATION before;
            FILE_ATTRIBUTE_TAG_INFO tag;
            if (!GetFileInformationByHandle(handle, out before) ||
                !GetFileInformationByHandleEx(handle, FileAttributeTagInfo, out tag,
                    (uint)Marshal.SizeOf(typeof(FILE_ATTRIBUTE_TAG_INFO))))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "Retained-token target identity query failed.");
            if ((tag.FileAttributes & 0x400) != 0)
                throw new InvalidOperationException("Retained-token target became a reparse point.");

            uint status = GetSecurityInfo(handle, SE_FILE_OBJECT,
                OWNER_SECURITY_INFORMATION | GROUP_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION,
                out owner, out group, out dacl, out sacl, out descriptor);
            if (status != 0 || descriptor == IntPtr.Zero || dacl == IntPtr.Zero)
                throw new Win32Exception((int)status, "GetSecurityInfo failed for retained-token comparison.");

            ushort control;
            uint revision;
            if (!GetSecurityDescriptorControl(descriptor, out control, out revision))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "GetSecurityDescriptorControl failed.");
            IntPtr accessDescriptor = descriptor;
            if ((control & SE_SELF_RELATIVE) != 0)
            {
                uint absSize = 0, daclSize = 0, saclSize = 0, ownerSize = 0, groupSize = 0;
                bool sized = MakeAbsoluteSD(descriptor, IntPtr.Zero, ref absSize,
                    IntPtr.Zero, ref daclSize, IntPtr.Zero, ref saclSize,
                    IntPtr.Zero, ref ownerSize, IntPtr.Zero, ref groupSize);
                int sizingError = Marshal.GetLastWin32Error();
                if (sized || sizingError != ERROR_INSUFFICIENT_BUFFER || absSize == 0 || daclSize == 0)
                    throw new Win32Exception(sizingError, "MakeAbsoluteSD size query failed.");
                absoluteDescriptor = Marshal.AllocHGlobal((int)absSize);
                if (daclSize > 0) absoluteDacl = Marshal.AllocHGlobal((int)daclSize);
                if (saclSize > 0) absoluteSacl = Marshal.AllocHGlobal((int)saclSize);
                if (ownerSize > 0) absoluteOwner = Marshal.AllocHGlobal((int)ownerSize);
                if (groupSize > 0) absoluteGroup = Marshal.AllocHGlobal((int)groupSize);
                if (!MakeAbsoluteSD(descriptor, absoluteDescriptor, ref absSize,
                    absoluteDacl, ref daclSize, absoluteSacl, ref saclSize,
                    absoluteOwner, ref ownerSize, absoluteGroup, ref groupSize))
                    throw new Win32Exception(Marshal.GetLastWin32Error(), "MakeAbsoluteSD conversion failed.");
                accessDescriptor = absoluteDescriptor;
            }

            if (!IsValidSecurityDescriptor(accessDescriptor))
                throw new InvalidOperationException("Converted retained-token security descriptor is invalid.");
            GENERIC_MAPPING mapping = new GENERIC_MAPPING();
            mapping.GenericRead = 0x00120089;
            mapping.GenericWrite = 0x00120116;
            mapping.GenericExecute = 0x001200A0;
            mapping.GenericAll = 0x001F01FF;

            List<OperationResult> original = new List<OperationResult>();
            List<OperationResult> duplicate = new List<OperationResult>();
            foreach (uint mask in new uint[] { 0x00000001, 0x00000002 })
            {
                string name = mask == 1 ? "READ_DATA" : "WRITE_DATA";
                original.Add(Check(accessDescriptor, originalThreadToken, mapping, name, mask));
                duplicate.Add(Check(accessDescriptor, duplicateThreadToken, mapping, name, mask));
            }

            BY_HANDLE_FILE_INFORMATION after;
            if (!GetFileInformationByHandle(handle, out after))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "Retained-token target identity recheck failed.");
            string beforeIdentity = Identity(before);
            string afterIdentity = Identity(after);
            return JsonSerializer.Serialize(new {
                status = "UNKNOWN",
                assessment = "RETAINED_THREAD_TOKEN_VS_DUPLICATE_AFTER_REVERT_DIAGNOSTIC_ONLY",
                thread_context = "REVERTED_TO_SELF",
                target_identity_before = beforeIdentity,
                target_identity_after = afterIdentity,
                target_identity_stable = beforeIdentity == afterIdentity,
                original_thread_token_operations = original,
                duplicate_thread_token_operations = duplicate,
                same_access_decisions = original.Count == duplicate.Count &&
                    original.Count == 2 &&
                    original[0].api_call_succeeded && duplicate[0].api_call_succeeded &&
                    original[1].api_call_succeeded && duplicate[1].api_call_succeeded &&
                    original[0].access_granted == duplicate[0].access_granted &&
                    original[1].access_granted == duplicate[1].access_granted,
                limitations = new [] {
                    "Diagnostic only: does not qualify all token groups, restricted SIDs, privileges, integrity levels, AuthzAccessCheck, or production ACL policy.",
                    "The same filesystem descriptor is used for both retained token handles after RevertToSelf; this does not prove production authorization."
                }
            });
        }
        finally
        {
            if (handle != null) handle.Dispose();
            if (absoluteGroup != IntPtr.Zero) Marshal.FreeHGlobal(absoluteGroup);
            if (absoluteOwner != IntPtr.Zero) Marshal.FreeHGlobal(absoluteOwner);
            if (absoluteSacl != IntPtr.Zero) Marshal.FreeHGlobal(absoluteSacl);
            if (absoluteDacl != IntPtr.Zero) Marshal.FreeHGlobal(absoluteDacl);
            if (absoluteDescriptor != IntPtr.Zero) Marshal.FreeHGlobal(absoluteDescriptor);
            if (descriptor != IntPtr.Zero) LocalFree(descriptor);
        }
    }


    private static byte[] TokenInfo(IntPtr token, int cls)
    {
        int n=0; GetTokenInformation(token,cls,IntPtr.Zero,0,out n); int e=Marshal.GetLastWin32Error();
        if(n<=0 || e!=ERROR_INSUFFICIENT_BUFFER) throw new Win32Exception(e,"Token info sizing failed: "+cls);
        IntPtr p=Marshal.AllocHGlobal(n);
        try { int got; if(!GetTokenInformation(token,cls,p,n,out got)) throw new Win32Exception(Marshal.GetLastWin32Error(),"Token info failed: "+cls);
            if(got<=0 || got>n) throw new InvalidOperationException("Invalid token info length: "+cls);
            byte[] b=new byte[got]; Marshal.Copy(p,b,0,got); return b; }
        finally { Marshal.FreeHGlobal(p); }
    }
    private static string SidText(IntPtr sid)
    {
        IntPtr p=IntPtr.Zero; if(sid==IntPtr.Zero || !ConvertSidToStringSid(sid,out p)) throw new Win32Exception(Marshal.GetLastWin32Error(),"SID conversion failed.");
        try { return Marshal.PtrToStringUni(p); } finally { if(p!=IntPtr.Zero) LocalFree(p); }
    }
    private static string GroupAttributeNames(uint a)
    {
        List<string> names=new List<string>();
        if((a&0x00000001)!=0) names.Add("MANDATORY");
        if((a&0x00000002)!=0) names.Add("ENABLED_BY_DEFAULT");
        if((a&0x00000004)!=0) names.Add("ENABLED");
        if((a&0x00000008)!=0) names.Add("OWNER");
        if((a&0x00000010)!=0) names.Add("USE_FOR_DENY_ONLY");
        if((a&0x00000020)!=0) names.Add("INTEGRITY");
        if((a&0x00000040)!=0) names.Add("INTEGRITY_ENABLED");
        if((a&0x20000000)!=0) names.Add("RESOURCE");
        if((a&0xC0000000)==0xC0000000) names.Add("LOGON_ID");
        uint known=0xE000007F;
        if((a&~known)!=0) names.Add("UNKNOWN_BITS_0x"+(a&~known).ToString("X8"));
        return String.Join(",",names.ToArray());
    }
    private static string PrivilegeAttributeNames(uint a)
    {
        List<string> names=new List<string>();
        if((a&0x00000001)!=0) names.Add("ENABLED_BY_DEFAULT");
        if((a&0x00000002)!=0) names.Add("ENABLED");
        if((a&0x00000004)!=0) names.Add("REMOVED");
        if((a&0x80000000)!=0) names.Add("USED_FOR_ACCESS");
        uint known=0x80000007;
        if((a&~known)!=0) names.Add("UNKNOWN_BITS_0x"+(a&~known).ToString("X8"));
        return String.Join(",",names.ToArray());
    }
    private static List<string> SidAttrs(IntPtr token,int cls)
    {
        byte[] b=TokenInfo(token,cls); IntPtr p=Marshal.AllocHGlobal(b.Length);
        try { Marshal.Copy(b,0,p,b.Length); uint n=unchecked((uint)Marshal.ReadInt32(p));
            int off=(int)Marshal.OffsetOf(typeof(TOKEN_GROUPS_HEADER),"First"), stride=Marshal.SizeOf(typeof(SID_AND_ATTRIBUTES));
            if(n>65536 || off+(long)n*stride>b.Length) throw new InvalidOperationException("SID array exceeds token buffer.");
            List<string> a=new List<string>(); for(int i=0;i<n;i++){ IntPtr q=IntPtr.Add(p,off+i*stride);
                uint attrs=unchecked((uint)Marshal.ReadInt32(q,IntPtr.Size));
                a.Add(SidText(Marshal.ReadIntPtr(q))+"|0x"+attrs.ToString("X8")+"|"+GroupAttributeNames(attrs)); }
            a.Sort(StringComparer.Ordinal); return a; }
        finally { Marshal.FreeHGlobal(p); }
    }
    private static string SingleSid(IntPtr token,int cls)
    {
        byte[] b=TokenInfo(token,cls); IntPtr p=Marshal.AllocHGlobal(b.Length);
        try { Marshal.Copy(b,0,p,b.Length); return SidText(Marshal.ReadIntPtr(p)); } finally { Marshal.FreeHGlobal(p); }
    }
    private static string SingleSidAttribute(IntPtr token,int cls)
    {
        byte[] b=TokenInfo(token,cls); IntPtr p=Marshal.AllocHGlobal(b.Length);
        try { if(b.Length<IntPtr.Size+4) throw new InvalidOperationException("SID_AND_ATTRIBUTES buffer too short.");
            Marshal.Copy(b,0,p,b.Length); return SidText(Marshal.ReadIntPtr(p))+"|"+
                unchecked((uint)Marshal.ReadInt32(p,IntPtr.Size)).ToString("X8"); }
        finally { Marshal.FreeHGlobal(p); }
    }
    private static List<string> PrivilegeAttrs(IntPtr token)
    {
        byte[] b=TokenInfo(token,3); IntPtr p=Marshal.AllocHGlobal(b.Length);
        try { Marshal.Copy(b,0,p,b.Length); uint n=unchecked((uint)Marshal.ReadInt32(p));
            int off=(int)Marshal.OffsetOf(typeof(TOKEN_PRIVILEGES_HEADER),"First"), stride=Marshal.SizeOf(typeof(LUID_AND_ATTRIBUTES));
            if(n>65536 || off+(long)n*stride>b.Length) throw new InvalidOperationException("Privilege array exceeds token buffer.");
            List<string> a=new List<string>(); for(int i=0;i<n;i++){ IntPtr q=IntPtr.Add(p,off+i*stride);
                uint low=unchecked((uint)Marshal.ReadInt32(q)); int high=Marshal.ReadInt32(q,4); uint attrs=unchecked((uint)Marshal.ReadInt32(q,8));
                a.Add(high.ToString("X8")+":"+low.ToString("X8")+"|0x"+attrs.ToString("X8")+"|"+PrivilegeAttributeNames(attrs)); }
            a.Sort(StringComparer.Ordinal); return a; }
        finally { Marshal.FreeHGlobal(p); }
    }
    private static string TokenTypeName(IntPtr token)
    { byte[] b=TokenInfo(token,8); if(b.Length<4) throw new InvalidOperationException("TokenType too short.");
      int v=BitConverter.ToInt32(b,0); return v==1?"PRIMARY":v==2?"IMPERSONATION":"UNKNOWN_"+v; }
    private static string ImpLevel(IntPtr token,string type)
    { if(type!="IMPERSONATION") return "NOT_APPLICABLE"; byte[] b=TokenInfo(token,9); if(b.Length<4) throw new InvalidOperationException("Impersonation level too short.");
      switch(BitConverter.ToInt32(b,0)){case 0:return "SECURITY_ANONYMOUS";case 1:return "SECURITY_IDENTIFICATION";case 2:return "SECURITY_IMPERSONATION";case 3:return "SECURITY_DELEGATION";default:return "UNKNOWN";} }
    private static object TokenStats(IntPtr token)
    { byte[] b=TokenInfo(token,10); if(b.Length<56) throw new InvalidOperationException("TOKEN_STATISTICS too short.");
      Func<int,string> l=off=>BitConverter.ToInt32(b,off+4).ToString("X8")+":"+BitConverter.ToUInt32(b,off).ToString("X8");
      return new { token_id=l(0),authentication_id=l(8),modified_id=l(48) }; }
    private static object TokenMetadata(IntPtr token)
    {
        string type=TokenTypeName(token); byte[] policy=TokenInfo(token,27); if(policy.Length<4) throw new InvalidOperationException("Mandatory policy too short.");
        return new { token_type=type,impersonation_level=ImpLevel(token,type),user_sid=SingleSid(token,1),user_sid_attributes=SingleSidAttribute(token,1),
            groups=SidAttrs(token,2),restricted_sids=SidAttrs(token,11),integrity_sid_and_attributes=SingleSidAttribute(token,25),
            mandatory_policy=BitConverter.ToUInt32(policy,0).ToString("X8"),privileges=PrivilegeAttrs(token),instance_identifiers=TokenStats(token) };
    }
    public static string CompareTokenMetadata(IntPtr originalToken,IntPtr duplicateToken)
    {
        try {
            string ja=JsonSerializer.Serialize(TokenMetadata(originalToken)), jb=JsonSerializer.Serialize(TokenMetadata(duplicateToken));
            using(JsonDocument da=JsonDocument.Parse(ja)) using(JsonDocument db=JsonDocument.Parse(jb)) {
                JsonElement a=da.RootElement,b=db.RootElement;
                bool match=a.GetProperty("token_type").GetString()==b.GetProperty("token_type").GetString()
                    && a.GetProperty("impersonation_level").GetString()==b.GetProperty("impersonation_level").GetString()
                    && a.GetProperty("user_sid").GetString()==b.GetProperty("user_sid").GetString()\n                    && a.GetProperty("user_sid_attributes").GetString()==b.GetProperty("user_sid_attributes").GetString()
                    && a.GetProperty("groups").ToString()==b.GetProperty("groups").ToString()
                    && a.GetProperty("restricted_sids").ToString()==b.GetProperty("restricted_sids").ToString()
                    && a.GetProperty("integrity_sid_and_attributes").ToString()==b.GetProperty("integrity_sid_and_attributes").ToString()
                    && a.GetProperty("mandatory_policy").GetString()==b.GetProperty("mandatory_policy").GetString()
                    && a.GetProperty("privileges").ToString()==b.GetProperty("privileges").ToString();
                return JsonSerializer.Serialize(new { status="UNKNOWN",assessment="TOKEN_METADATA_SEMANTIC_COMPARISON_DIAGNOSTIC_ONLY",
                    semantic_fields_match=match,original=a.Clone(),duplicate=b.Clone(),instance_identifiers_are_separate=true,
                    limitations=new[]{"TokenId, AuthenticationId and ModifiedId are reported separately, not equality gates.","Diagnostic only; not production authorization qualification."} });
            }
        } catch(Exception ex) { return JsonSerializer.Serialize(new {status="UNKNOWN",assessment="TOKEN_METADATA_COMPARISON_INCOMPLETE",
            semantic_fields_match=(bool?)null,error=ex.GetType().FullName+":"+ex.Message,missing_fields_remain_unknown=true}); }
    }

}
