using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Security.Principal;
using System.Text.Json;

public static class Hpr02ImpersonationFixture
{
    private const uint LOGON32_LOGON_INTERACTIVE = 2;
    private const uint LOGON32_PROVIDER_DEFAULT = 0;
    private const uint TOKEN_QUERY = 0x0008;
    private const uint TOKEN_DUPLICATE = 0x0002;
    private const int SecurityImpersonation = 2;
    private const uint GENERIC_READ = 0x80000000;
    private const uint GENERIC_WRITE = 0x40000000;
    private const uint FILE_SHARE_READ = 1;
    private const uint FILE_SHARE_WRITE = 2;
    private const uint FILE_SHARE_DELETE = 4;
    private const uint OPEN_EXISTING = 3;

    [DllImport("advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern bool LogonUser(string user, string domain, string password, uint logonType, uint logonProvider, out IntPtr token);
    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool DuplicateToken(IntPtr existingToken, int level, out IntPtr duplicate);
    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool OpenThreadToken(IntPtr thread, uint desiredAccess, bool openAsSelf, out IntPtr token);
    [DllImport("kernel32.dll")]
    private static extern IntPtr GetCurrentThread();
    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool SetThreadToken(IntPtr thread, IntPtr token);
    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool RevertToSelf();
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern IntPtr CreateFile(string path, uint desiredAccess, uint shareMode, IntPtr securityAttributes, uint creationDisposition, uint flags, IntPtr template);
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr handle);

    private static bool TryOpen(string path, uint access, out int error)
    {
        IntPtr handle = CreateFile(path, access, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, IntPtr.Zero, OPEN_EXISTING, 0, IntPtr.Zero);
        if (handle == new IntPtr(-1)) { error = Marshal.GetLastWin32Error(); return false; }
        error = 0;
        if (!CloseHandle(handle)) throw new Win32Exception(Marshal.GetLastWin32Error(), "CloseHandle failed for a disposable access-probe file handle.");
        return true;
    }

    public static string InspectEffectiveAccess(string user, string password, string path)
    {
        IntPtr primary = IntPtr.Zero, impersonation = IntPtr.Zero;
        IntPtr originalThreadToken = IntPtr.Zero, retainedDuplicateToken = IntPtr.Zero;
        bool threadImpersonating = false;
        try
        {
            if (!LogonUser(user, ".", password, LOGON32_LOGON_INTERACTIVE, LOGON32_PROVIDER_DEFAULT, out primary))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "LogonUser failed for AccessCheck fixture identity.");
            if (!DuplicateToken(primary, SecurityImpersonation, out impersonation))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "DuplicateToken failed for AccessCheck fixture.");
            if (!SetThreadToken(IntPtr.Zero, impersonation))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "SetThreadToken failed for AccessCheck fixture.");
            threadImpersonating = true;

            // Retain the actual OpenThreadToken result and a duplicate of that exact handle.
            if (!OpenThreadToken(GetCurrentThread(), TOKEN_QUERY | TOKEN_DUPLICATE, true, out originalThreadToken))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "OpenThreadToken failed while fixture impersonation was active.");
            if (!DuplicateToken(originalThreadToken, SecurityImpersonation, out retainedDuplicateToken))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "DuplicateToken failed for retained OpenThreadToken handle.");

            string originalThreadSid, retainedDuplicateSid;
            using (WindowsIdentity originalIdentity = new WindowsIdentity(originalThreadToken))
                originalThreadSid = originalIdentity.User == null ? null : originalIdentity.User.Value;
            using (WindowsIdentity duplicateIdentity = new WindowsIdentity(retainedDuplicateToken))
                retainedDuplicateSid = duplicateIdentity.User == null ? null : duplicateIdentity.User.Value;
            if (String.IsNullOrEmpty(originalThreadSid) || originalThreadSid != retainedDuplicateSid)
                throw new InvalidOperationException("Retained OpenThreadToken and DuplicateToken SIDs differ.");

            string duringImpersonationJson = WindowsEffectiveAccessProbe.Inspect(path);
            if (!RevertToSelf())
                throw new Win32Exception(Marshal.GetLastWin32Error(), "RevertToSelf failed before retained-token AccessCheck control.");
            threadImpersonating = false;

            // Compare both retained handles against the same real filesystem descriptor
            // after the thread has reverted to its process identity.
            string afterRevertJson = WindowsEffectiveAccessProbe.CheckAccessCheckControl(impersonation);
            string retainedComparisonJson = WindowsEffectiveAccessProbe.CompareRetainedTokensAfterRevert(
                path, originalThreadToken, retainedDuplicateToken);
            string tokenMetadataJson = WindowsEffectiveAccessProbe.CompareTokenMetadata(
                originalThreadToken, retainedDuplicateToken);
            using (JsonDocument during = JsonDocument.Parse(duringImpersonationJson))
            using (JsonDocument after = JsonDocument.Parse(afterRevertJson))
            using (JsonDocument retained = JsonDocument.Parse(retainedComparisonJson))
            using (JsonDocument metadata = JsonDocument.Parse(tokenMetadataJson))
            {
                return JsonSerializer.Serialize(new {
                    status = "UNKNOWN",
                    during_impersonation = during.RootElement.Clone(),
                    after_revert_baseline = after.RootElement.Clone(),
                    after_revert_retained_tokens = retained.RootElement.Clone(),
                    retained_token_metadata = metadata.RootElement.Clone(),
                    retained_original_token_sid = originalThreadSid,
                    retained_duplicate_token_sid = retainedDuplicateSid,
                    finding = "ORIGINAL_OPENTHREADTOKEN_AND_DUPLICATE_TOKEN_RETAINED_ACROSS_REVERT_AND_CHECKED_AGAINST_SAME_FILESYSTEM_DESCRIPTOR"
                });
            }
        }
        finally
        {
            bool cleanupOk = true;
            int cleanupError = 0;
            if (threadImpersonating && !RevertToSelf()) { cleanupOk = false; cleanupError = Marshal.GetLastWin32Error(); }
            if (retainedDuplicateToken != IntPtr.Zero && !CloseHandle(retainedDuplicateToken)) { cleanupOk = false; if (cleanupError == 0) cleanupError = Marshal.GetLastWin32Error(); }
            if (originalThreadToken != IntPtr.Zero && !CloseHandle(originalThreadToken)) { cleanupOk = false; if (cleanupError == 0) cleanupError = Marshal.GetLastWin32Error(); }
            if (impersonation != IntPtr.Zero && !CloseHandle(impersonation)) { cleanupOk = false; if (cleanupError == 0) cleanupError = Marshal.GetLastWin32Error(); }
            if (primary != IntPtr.Zero && !CloseHandle(primary)) { cleanupOk = false; if (cleanupError == 0) cleanupError = Marshal.GetLastWin32Error(); }
            if (!cleanupOk) throw new Win32Exception(cleanupError, "AccessCheck impersonation fixture cleanup failed.");
        }
    }

    public static string Run(string user, string password, string path)
    {
        string processSid;
        using (WindowsIdentity processIdentity = WindowsIdentity.GetCurrent())
            processSid = processIdentity.User == null ? null : processIdentity.User.Value;

        IntPtr primary = IntPtr.Zero, impersonation = IntPtr.Zero;
        bool threadImpersonating = false;
        string tokenJson = null, impersonatedSid = null;
        bool threadReadAllowed = false, threadWriteAllowed = false, processWriteAllowed = false;
        int threadReadError = 0, threadWriteError = 0, processWriteError = 0;

        try
        {
            if (!LogonUser(user, ".", password, LOGON32_LOGON_INTERACTIVE, LOGON32_PROVIDER_DEFAULT, out primary))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "LogonUser failed for disposable fixture identity.");
            using (WindowsIdentity loggedOn = new WindowsIdentity(primary))
                impersonatedSid = loggedOn.User == null ? null : loggedOn.User.Value;
            if (String.IsNullOrEmpty(impersonatedSid) || impersonatedSid == processSid)
                throw new InvalidOperationException("Fixture identity must differ from the process identity.");
            if (!DuplicateToken(primary, SecurityImpersonation, out impersonation))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "DuplicateToken failed.");
            if (!SetThreadToken(IntPtr.Zero, impersonation))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "SetThreadToken failed.");
            threadImpersonating = true;

            tokenJson = Hpr02TokenAcquisitionProbe.InspectCurrentThread();
            using (JsonDocument doc = JsonDocument.Parse(tokenJson))
            {
                JsonElement root = doc.RootElement;
                if (root.GetProperty("token_source").GetString() != "THREAD_IMPERSONATION")
                    throw new InvalidOperationException("OpenThreadToken branch was not selected.");
                if (root.GetProperty("token_user_sid").GetString() != impersonatedSid ||
                    root.GetProperty("evaluated_token_user_sid").GetString() != impersonatedSid)
                    throw new InvalidOperationException("Selected/evaluated token SID does not match the real impersonation identity.");
                if (root.GetProperty("token_type").GetString() != "IMPERSONATION" ||
                    root.GetProperty("impersonation_level").GetString() != "SECURITY_IMPERSONATION")
                    throw new InvalidOperationException("Selected thread token is not a SecurityImpersonation token.");
            }

            threadReadAllowed = TryOpen(path, GENERIC_READ, out threadReadError);
            threadWriteAllowed = TryOpen(path, GENERIC_WRITE, out threadWriteError);

            if (!RevertToSelf())
                throw new Win32Exception(Marshal.GetLastWin32Error(), "RevertToSelf failed.");
            threadImpersonating = false;

            processWriteAllowed = TryOpen(path, GENERIC_WRITE, out processWriteError);
            using (JsonDocument doc = JsonDocument.Parse(tokenJson))
            {
                return JsonSerializer.Serialize(new {
                    status = "UNKNOWN",
                    token_source = "THREAD_IMPERSONATION",
                    process_user_sid = processSid,
                    impersonated_user_sid = impersonatedSid,
                    selected_token_report = doc.RootElement.Clone(),
                    permissions = new {
                        thread_read_allowed = threadReadAllowed,
                        thread_read_error = threadReadError,
                        thread_write_allowed = threadWriteAllowed,
                        thread_write_error = threadWriteError,
                        process_write_after_revert_allowed = processWriteAllowed,
                        process_write_after_revert_error = processWriteError
                    },
                    finding = "REAL_THREAD_TOKEN_SELECTED; DIFFERENTIAL_NATIVE_ACCESS_OBSERVED; ACL_GATE_REMAINS_UNKNOWN"
                });
            }
        }
        finally
        {
            bool cleanupOk = true;
            int cleanupError = 0;
            if (threadImpersonating && !RevertToSelf()) { cleanupOk = false; cleanupError = Marshal.GetLastWin32Error(); }
            if (impersonation != IntPtr.Zero && !CloseHandle(impersonation)) { cleanupOk = false; if (cleanupError == 0) cleanupError = Marshal.GetLastWin32Error(); }
            if (primary != IntPtr.Zero && !CloseHandle(primary)) { cleanupOk = false; if (cleanupError == 0) cleanupError = Marshal.GetLastWin32Error(); }
            if (!cleanupOk) throw new Win32Exception(cleanupError, "Impersonation fixture cleanup failed.");
        }
    }
}