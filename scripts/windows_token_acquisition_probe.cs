using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Security.Principal;
using System.Text;
using System.Text.Json;

public static class Hpr02TokenAcquisitionProbe
{
    private const uint TOKEN_QUERY = 0x0008;
    private const uint TOKEN_DUPLICATE = 0x0002;
    private const int ERROR_NO_TOKEN = 1008;
    private const int SecurityImpersonation = 2;

    [UnmanagedFunctionPointer(CallingConvention.Winapi, SetLastError = true)]
    public delegate bool OpenTokenCall(IntPtr subject, uint access, bool openAsSelf, out IntPtr token);

    [UnmanagedFunctionPointer(CallingConvention.Winapi, SetLastError = true)]
    public delegate bool OpenProcessCall(IntPtr process, uint access, out IntPtr token);

    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool OpenThreadToken(IntPtr thread, uint access, bool openAsSelf, out IntPtr token);
    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool OpenProcessToken(IntPtr process, uint access, out IntPtr token);
    [DllImport("kernel32.dll")]
    private static extern IntPtr GetCurrentThread();
    [DllImport("kernel32.dll")]
    private static extern IntPtr GetCurrentProcess();
    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool DuplicateToken(IntPtr existingToken, int level, out IntPtr duplicate);
    [DllImport("advapi32.dll", SetLastError = true)]
    private static extern bool GetTokenInformation(IntPtr token, int infoClass, IntPtr buffer, int length, out int returned);
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr handle);

    public sealed class AcquisitionResult
    {
        public string status { get; set; } = "UNKNOWN";
        public string token_source { get; set; }
        public int thread_token_error { get; set; }
        public int process_token_error { get; set; }
        public string token_user_sid { get; set; }
        public string token_type { get; set; }
        public string impersonation_level { get; set; }
        public string evaluated_token_user_sid { get; set; }
        public string[] information_queries { get; set; }
        public string finding { get; set; }
    }

    private static int? QueryInt(IntPtr token, int infoClass, string label, List<string> evidence)
    {
        int needed = 0;
        GetTokenInformation(token, infoClass, IntPtr.Zero, 0, out needed);
        int firstError = Marshal.GetLastWin32Error();
        if (needed < 4) { evidence.Add(label + ":FAILED:" + firstError); return null; }
        IntPtr buffer = Marshal.AllocHGlobal(needed);
        try
        {
            int returned;
            if (!GetTokenInformation(token, infoClass, buffer, needed, out returned) || returned < 4)
            { evidence.Add(label + ":FAILED:" + Marshal.GetLastWin32Error()); return null; }
            int value = Marshal.ReadInt32(buffer);
            evidence.Add(label + ":OK:" + value);
            return value;
        }
        finally { Marshal.FreeHGlobal(buffer); }
    }

    private static string QueryRaw(IntPtr token, int infoClass, string label, List<string> evidence)
    {
        int needed = 0;
        GetTokenInformation(token, infoClass, IntPtr.Zero, 0, out needed);
        int firstError = Marshal.GetLastWin32Error();
        if (needed <= 0)
        {
            evidence.Add(label + ":FAILED:" + firstError);
            return null;
        }
        IntPtr buffer = Marshal.AllocHGlobal(needed);
        try
        {
            int returned;
            if (!GetTokenInformation(token, infoClass, buffer, needed, out returned))
            {
                evidence.Add(label + ":FAILED:" + Marshal.GetLastWin32Error());
                return null;
            }
            byte[] bytes = new byte[returned];
            Marshal.Copy(buffer, bytes, 0, returned);
            evidence.Add(label + ":OK:" + returned + ":BASE64:" + Convert.ToBase64String(bytes));
            return Convert.ToBase64String(bytes);
        }
        finally { Marshal.FreeHGlobal(buffer); }
    }

    public static string InspectCurrentThread()
    {
        return InspectWithDelegates(
            delegate(IntPtr thread, uint access, bool openAsSelf, out IntPtr token) {
                return OpenThreadToken(thread, access, openAsSelf, out token);
            },
            delegate(IntPtr process, uint access, out IntPtr token) {
                return OpenProcessToken(process, access, out token);
            },
            GetCurrentThread(), GetCurrentProcess());
    }

    // Injectable delegates are a test seam for branching only, not token-security evidence.
    public static string InspectWithDelegates(OpenTokenCall openThread, OpenProcessCall openProcess,
        IntPtr thread, IntPtr process)
    {
        AcquisitionResult result = new AcquisitionResult();
        List<string> queries = new List<string>();
        IntPtr selected = IntPtr.Zero;
        IntPtr duplicate = IntPtr.Zero;
        try
        {
            bool threadOk = openThread(thread, TOKEN_QUERY | TOKEN_DUPLICATE, true, out selected);
            if (!threadOk)
            {
                int error = Marshal.GetLastWin32Error();
                result.thread_token_error = error;
                if (error != ERROR_NO_TOKEN)
                {
                    result.finding = "OPEN_THREAD_TOKEN_FAILED_NO_FALLBACK";
                    result.information_queries = queries.ToArray();
                    return JsonSerializer.Serialize(result);
                }
                result.token_source = "PROCESS_FALLBACK_NO_THREAD_TOKEN";
                if (!openProcess(process, TOKEN_QUERY | TOKEN_DUPLICATE, out selected))
                {
                    result.process_token_error = Marshal.GetLastWin32Error();
                    result.finding = "OPEN_PROCESS_TOKEN_FAILED";
                    result.information_queries = queries.ToArray();
                    return JsonSerializer.Serialize(result);
                }
            }
            else
            {
                result.token_source = "THREAD_IMPERSONATION";
                if (selected == IntPtr.Zero)
                {
                    result.finding = "THREAD_TOKEN_HANDLE_INVALID";
                    result.information_queries = queries.ToArray();
                    return JsonSerializer.Serialize(result);
                }
            }

            using (WindowsIdentity identity = new WindowsIdentity(selected))
            {
                result.token_user_sid = identity.User == null ? null : identity.User.Value;
            }

            // TokenType=8, TokenImpersonationLevel=9, TokenGroups=2,
            // TokenPrivileges=3, TokenUser=1, TokenRestrictedSids=11,
            // TokenIntegrityLevel=25, TokenMandatoryPolicy=27.
            // TokenImpersonationLevel is valid only for an impersonation token.
            int? tokenTypeValue = QueryInt(selected, 8, "TOKEN_TYPE", queries);
            if (!tokenTypeValue.HasValue)
            {
                result.token_type = "UNKNOWN";
                result.impersonation_level = "UNKNOWN";
                queries.Add("TOKEN_IMPERSONATION_LEVEL:NOT_QUERIED_TOKEN_TYPE_UNKNOWN");
            }
            else if (tokenTypeValue.Value == 1) // TokenPrimary
            {
                result.token_type = "PRIMARY";
                result.impersonation_level = "NOT_APPLICABLE_PRIMARY_TOKEN";
                queries.Add("TOKEN_IMPERSONATION_LEVEL:NOT_APPLICABLE_PRIMARY_TOKEN");
            }
            else if (tokenTypeValue.Value == 2) // TokenImpersonation
            {
                result.token_type = "IMPERSONATION";
                int? levelValue = QueryInt(selected, 9, "TOKEN_IMPERSONATION_LEVEL", queries);
                if (!levelValue.HasValue)
                {
                    result.impersonation_level = "UNKNOWN";
                }
                else
                {
                    switch (levelValue.Value)
                    {
                        case 0: result.impersonation_level = "SECURITY_ANONYMOUS"; break;
                        case 1: result.impersonation_level = "SECURITY_IDENTIFICATION"; break;
                        case 2: result.impersonation_level = "SECURITY_IMPERSONATION"; break;
                        case 3: result.impersonation_level = "SECURITY_DELEGATION"; break;
                        default: result.impersonation_level = "UNKNOWN_VALUE_" + levelValue.Value; break;
                    }
                }
            }
            else
            {
                result.token_type = "UNSUPPORTED_VALUE_" + tokenTypeValue.Value;
                result.impersonation_level = "NOT_QUERIED_UNSUPPORTED_TOKEN_TYPE";
                queries.Add("TOKEN_IMPERSONATION_LEVEL:NOT_QUERIED_UNSUPPORTED_TOKEN_TYPE");
            }
            QueryRaw(selected, 1, "TOKEN_USER", queries);
            QueryRaw(selected, 2, "TOKEN_GROUPS", queries);
            QueryRaw(selected, 11, "TOKEN_RESTRICTED_SIDS", queries);
            QueryRaw(selected, 25, "TOKEN_INTEGRITY_LEVEL", queries);
            QueryRaw(selected, 27, "TOKEN_MANDATORY_POLICY", queries);
            QueryRaw(selected, 3, "TOKEN_PRIVILEGES", queries);

            if (!DuplicateToken(selected, SecurityImpersonation, out duplicate))
            {
                result.finding = "DUPLICATE_SELECTED_TOKEN_FAILED:" + Marshal.GetLastWin32Error();
                result.information_queries = queries.ToArray();
                return JsonSerializer.Serialize(result);
            }
            using (WindowsIdentity evaluated = new WindowsIdentity(duplicate))
            {
                result.evaluated_token_user_sid = evaluated.User == null ? null : evaluated.User.Value;
            }
            if (String.IsNullOrEmpty(result.token_user_sid) ||
                result.token_user_sid != result.evaluated_token_user_sid)
            {
                result.finding = "EVALUATED_TOKEN_IDENTITY_MISMATCH";
                result.information_queries = queries.ToArray();
                return JsonSerializer.Serialize(result);
            }
            result.status = "UNKNOWN";
            result.finding = "TOKEN_ACQUIRED_AND_DUPLICATED; ACCESSCHECK_AND_TOKEN_METADATA_QUALIFICATION_REMAIN_OPEN";
            result.information_queries = queries.ToArray();
            return JsonSerializer.Serialize(result);
        }
        catch (Exception ex)
        {
            result.finding = "TOKEN_PROBE_EXCEPTION:" + ex.GetType().FullName + ":" + ex.Message;
            result.information_queries = queries.ToArray();
            return JsonSerializer.Serialize(result);
        }
        finally
        {
            if (duplicate != IntPtr.Zero) CloseHandle(duplicate);
            if (selected != IntPtr.Zero) CloseHandle(selected);
        }
    }

    public static string ExerciseUnexpectedErrorNoFallback()
    {
        bool processCalled = false;
        string json = InspectWithDelegates(
            delegate(IntPtr thread, uint access, bool openAsSelf, out IntPtr token) {
                token = IntPtr.Zero;
                Marshal.SetLastPInvokeError(5); // ERROR_ACCESS_DENIED
                return false;
            },
            delegate(IntPtr process, uint access, out IntPtr token) {
                processCalled = true;
                token = IntPtr.Zero;
                return false;
            }, new IntPtr(1), new IntPtr(2));
        return JsonSerializer.Serialize(new { report = JsonSerializer.Deserialize<AcquisitionResult>(json), process_fallback_called = processCalled });
    }

    public static string ExerciseNoTokenFallbackBranch()
    {
        bool processCalled = false;
        string json = InspectWithDelegates(
            delegate(IntPtr thread, uint access, bool openAsSelf, out IntPtr token) {
                token = IntPtr.Zero;
                Marshal.SetLastPInvokeError(ERROR_NO_TOKEN);
                return false;
            },
            delegate(IntPtr process, uint access, out IntPtr token) {
                processCalled = true;
                token = IntPtr.Zero;
                Marshal.SetLastPInvokeError(5);
                return false;
            }, new IntPtr(1), new IntPtr(2));
        return JsonSerializer.Serialize(new { report = JsonSerializer.Deserialize<AcquisitionResult>(json), process_fallback_called = processCalled });
    }
}