"""Test-only Windows effective-token and DACL access-check probe for HPR-02.

This probe does not authenticate the installation anchor and does not modify
FOQ-6 production code. It compares AccessCheck predictions with actual opens
against a disposable directory carrying a controlled DACL.
"""
from __future__ import annotations

import ctypes
import hashlib
import os
import tempfile
import unittest
from ctypes import wintypes
from pathlib import Path

TOKEN_QUERY = 0x0008
TOKEN_DUPLICATE = 0x0002
TOKEN_USER = 1
TOKEN_GROUPS = 2
TOKEN_TYPE = 8
TOKEN_IMPERSONATION_LEVEL = 9
TOKEN_ELEVATION_TYPE = 18
TOKEN_INTEGRITY_LEVEL = 25
SECURITY_IMPERSONATION = 2
DACL_SECURITY_INFORMATION = 0x00000004
FILE_LIST_DIRECTORY = 0x0001
FILE_ADD_FILE = 0x0002
FILE_TRAVERSE = 0x0020
FILE_READ_ATTRIBUTES = 0x0080
DELETE = 0x00010000
SYNCHRONIZE = 0x00100000
FILE_SHARE_ALL = 0x7
OPEN_EXISTING = 3
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
ERROR_NO_TOKEN = 1008
ERROR_ACCESS_DENIED = 5
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value


class GENERIC_MAPPING(ctypes.Structure):
    _fields_ = [
        ("GenericRead", wintypes.DWORD),
        ("GenericWrite", wintypes.DWORD),
        ("GenericExecute", wintypes.DWORD),
        ("GenericAll", wintypes.DWORD),
    ]


def _win_error():
    return ctypes.WinError(ctypes.get_last_error())


def _token_info(advapi32, token, info_class):
    needed = wintypes.DWORD()
    advapi32.GetTokenInformation(token, info_class, None, 0, ctypes.byref(needed))
    if not needed.value:
        raise _win_error()
    buf = ctypes.create_string_buffer(needed.value)
    if not advapi32.GetTokenInformation(
        token, info_class, buf, needed.value, ctypes.byref(needed)
    ):
        raise _win_error()
    return buf


def _effective_token(kernel32, advapi32):
    token = wintypes.HANDLE()
    source = "thread"
    if not advapi32.OpenThreadToken(
        kernel32.GetCurrentThread(), TOKEN_QUERY | TOKEN_DUPLICATE, True,
        ctypes.byref(token)
    ):
        error = ctypes.get_last_error()
        if error != ERROR_NO_TOKEN:
            raise ctypes.WinError(error)
        source = "process"
        if not advapi32.OpenProcessToken(
            kernel32.GetCurrentProcess(), TOKEN_QUERY | TOKEN_DUPLICATE,
            ctypes.byref(token)
        ):
            raise _win_error()
    return token, source


def _sid_string(advapi32, sid):
    out = wintypes.LPWSTR()
    if not advapi32.ConvertSidToStringSidW(sid, ctypes.byref(out)):
        raise _win_error()
    try:
        return out.value
    finally:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.LocalFree.argtypes = [ctypes.c_void_p]
        kernel32.LocalFree(out)


def _absolute_security_descriptor(advapi32, relative_descriptor):
    # Convert the complete self-relative descriptor returned by
    # ConvertStringSecurityDescriptorToSecurityDescriptorW. Rebuilding only
    # its DACL can omit control/owner/group metadata required by AccessCheck.
    source = relative_descriptor.value
    absolute_size = wintypes.DWORD()
    dacl_size = wintypes.DWORD()
    sacl_size = wintypes.DWORD()
    owner_size = wintypes.DWORD()
    group_size = wintypes.DWORD()
    ok = advapi32.MakeAbsoluteSD(
        source, None, ctypes.byref(absolute_size),
        None, ctypes.byref(dacl_size),
        None, ctypes.byref(sacl_size),
        None, ctypes.byref(owner_size),
        None, ctypes.byref(group_size),
    )
    error = ctypes.get_last_error()
    if ok or error != 122:  # ERROR_INSUFFICIENT_BUFFER is the sizing response.
        raise ctypes.WinError(error)

    absolute = ctypes.create_string_buffer(max(absolute_size.value, 1))
    dacl = ctypes.create_string_buffer(max(dacl_size.value, 1)) if dacl_size.value else None
    sacl = ctypes.create_string_buffer(max(sacl_size.value, 1)) if sacl_size.value else None
    owner = ctypes.create_string_buffer(max(owner_size.value, 1)) if owner_size.value else None
    group = ctypes.create_string_buffer(max(group_size.value, 1)) if group_size.value else None

    if not advapi32.MakeAbsoluteSD(
        source, absolute, ctypes.byref(absolute_size),
        dacl, ctypes.byref(dacl_size),
        sacl, ctypes.byref(sacl_size),
        owner, ctypes.byref(owner_size),
        group, ctypes.byref(group_size),
    ):
        raise _win_error()
    if not advapi32.IsValidSecurityDescriptor(absolute):
        raise OSError("MakeAbsoluteSD produced an invalid security descriptor")
    # Keep all backing buffers alive while AccessCheck uses the descriptor.
    return absolute, (dacl, sacl, owner, group)


def _access_check(advapi32, security_descriptor, token, desired_access):
    descriptor_ptr = ctypes.cast(security_descriptor, ctypes.c_void_p).value
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    # AccessCheck requires an impersonation token. DuplicateToken creates a
    # disposable SecurityImpersonation token without changing thread identity.
    impersonation = wintypes.HANDLE()
    if not advapi32.DuplicateToken(token, SECURITY_IMPERSONATION, ctypes.byref(impersonation)):
        raise _win_error()
    try:
        privilege_buffer = ctypes.create_string_buffer(1024)
        privilege_length = wintypes.DWORD(ctypes.sizeof(privilege_buffer))
        granted = wintypes.DWORD()
        access_status = wintypes.BOOL()
        mapping = GENERIC_MAPPING(0x00120089, 0x00120116, 0x001200A0, 0x001F01FF)
        if not advapi32.AccessCheck(
            descriptor_ptr, impersonation, desired_access,
            ctypes.byref(mapping), privilege_buffer, ctypes.byref(privilege_length),
            ctypes.byref(granted), ctypes.byref(access_status)
        ):
            raise _win_error()
        return bool(access_status.value), int(granted.value)
    finally:
        kernel32.CloseHandle(impersonation)


class HPR02EffectiveTokenAclProbe(unittest.TestCase):
    def test_effective_token_accesscheck_matches_native_directory_open(self):
        if os.name != "nt":
            self.skipTest("Windows-only effective token and ACL probe")

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
        kernel32.GetCurrentThread.restype = wintypes.HANDLE
        kernel32.GetCurrentProcess.restype = wintypes.HANDLE
        kernel32.CreateFileW.restype = wintypes.HANDLE
        kernel32.CreateFileW.argtypes = [
            wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
            wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
        ]
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL
        kernel32.LocalFree.argtypes = [ctypes.c_void_p]
        advapi32.OpenThreadToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.BOOL, ctypes.POINTER(wintypes.HANDLE)]
        advapi32.OpenThreadToken.restype = wintypes.BOOL
        advapi32.OpenProcessToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE)]
        advapi32.OpenProcessToken.restype = wintypes.BOOL
        advapi32.GetTokenInformation.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
        advapi32.GetTokenInformation.restype = wintypes.BOOL
        advapi32.DuplicateToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE)]
        advapi32.DuplicateToken.restype = wintypes.BOOL
        advapi32.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.LPWSTR)]
        advapi32.ConvertSidToStringSidW.restype = wintypes.BOOL
        advapi32.ConvertStringSecurityDescriptorToSecurityDescriptorW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(wintypes.DWORD)]
        advapi32.ConvertStringSecurityDescriptorToSecurityDescriptorW.restype = wintypes.BOOL
        advapi32.SetFileSecurityW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, ctypes.c_void_p]
        advapi32.SetFileSecurityW.restype = wintypes.BOOL
        advapi32.AccessCheck.argtypes = [ctypes.c_void_p, wintypes.HANDLE, wintypes.DWORD, ctypes.POINTER(GENERIC_MAPPING), ctypes.c_void_p, ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.BOOL)]
        advapi32.AccessCheck.restype = wintypes.BOOL
        advapi32.MakeAbsoluteSD.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p, ctypes.POINTER(wintypes.DWORD)]
        advapi32.MakeAbsoluteSD.restype = wintypes.BOOL
        advapi32.IsValidSecurityDescriptor.argtypes = [ctypes.c_void_p]
        advapi32.IsValidSecurityDescriptor.restype = wintypes.BOOL
        advapi32.GetSecurityDescriptorDacl.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.BOOL), ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(wintypes.BOOL)]
        advapi32.GetSecurityDescriptorDacl.restype = wintypes.BOOL
        advapi32.InitializeSecurityDescriptor.argtypes = [ctypes.c_void_p, wintypes.DWORD]
        advapi32.InitializeSecurityDescriptor.restype = wintypes.BOOL
        advapi32.SetSecurityDescriptorDacl.argtypes = [ctypes.c_void_p, wintypes.BOOL, ctypes.c_void_p, wintypes.BOOL]
        advapi32.SetSecurityDescriptorDacl.restype = wintypes.BOOL

        token, token_source = _effective_token(kernel32, advapi32)
        fixture = Path(tempfile.mkdtemp(prefix="foq6-hpr02-token-acl-"))
        directory_handle = None
        security_descriptor = ctypes.c_void_p()
        try:
            user_info = _token_info(advapi32, token, TOKEN_USER)
            user_sid = ctypes.cast(user_info, ctypes.POINTER(ctypes.c_void_p))[0]
            sid_text = _sid_string(advapi32, user_sid)
            sid_fingerprint = hashlib.sha256(sid_text.encode("ascii")).hexdigest()

            token_type = _token_info(advapi32, token, TOKEN_TYPE)
            token_type_value = ctypes.cast(token_type, ctypes.POINTER(wintypes.DWORD))[0]
            group_info = _token_info(advapi32, token, TOKEN_GROUPS)
            group_count = ctypes.cast(group_info, ctypes.POINTER(wintypes.DWORD))[0]

            # Permit directory enumeration/traversal/attribute reads and
            # deletion for fixture cleanup; explicitly deny FILE_ADD_FILE.
            allowed = FILE_LIST_DIRECTORY | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE | DELETE
            sddl = f"D:P(D;;0x{FILE_ADD_FILE:08X};;;{sid_text})(A;;0x{allowed:08X};;;{sid_text})"
            if not advapi32.ConvertStringSecurityDescriptorToSecurityDescriptorW(
                sddl, 1, ctypes.byref(security_descriptor), None
            ):
                raise _win_error()
            if not advapi32.SetFileSecurityW(
                str(fixture), DACL_SECURITY_INFORMATION, security_descriptor
            ):
                raise _win_error()

            read_mask = FILE_LIST_DIRECTORY | FILE_TRAVERSE | FILE_READ_ATTRIBUTES | SYNCHRONIZE
            absolute_descriptor, descriptor_parts = _absolute_security_descriptor(advapi32, security_descriptor)
            read_allowed, read_granted = _access_check(
                advapi32, absolute_descriptor, token, read_mask
            )
            add_allowed, add_granted = _access_check(
                advapi32, absolute_descriptor, token, FILE_ADD_FILE
            )
            self.assertTrue(read_allowed, f"AccessCheck denied read mask: 0x{read_granted:08X}")
            self.assertFalse(add_allowed, f"AccessCheck unexpectedly granted FILE_ADD_FILE: 0x{add_granted:08X}")

            directory_handle = kernel32.CreateFileW(
                str(fixture), read_mask, FILE_SHARE_ALL, None, OPEN_EXISTING,
                FILE_FLAG_BACKUP_SEMANTICS, None
            )
            self.assertNotEqual(directory_handle, INVALID_HANDLE_VALUE, _win_error())

            denied_handle = kernel32.CreateFileW(
                str(fixture), FILE_ADD_FILE, FILE_SHARE_ALL, None, OPEN_EXISTING,
                FILE_FLAG_BACKUP_SEMANTICS, None
            )
            denied_error = 0
            if denied_handle == INVALID_HANDLE_VALUE:
                denied_error = ctypes.get_last_error()
            else:
                kernel32.CloseHandle(denied_handle)

            evidence = {
                "test": "HPR02 effective token / DACL AccessCheck comparison",
                "token_source": token_source,
                "token_type": int(token_type_value),
                "enabled_group_count_in_token": int(group_count),
                "user_sid_sha256": sid_fingerprint,
                "read_accesscheck_allowed": read_allowed,
                "read_accesscheck_granted_mask": f"0x{read_granted:08X}",
                "read_native_open": "PASS",
                "file_add_accesscheck_allowed": add_allowed,
                "file_add_native_open": "DENIED" if denied_error == ERROR_ACCESS_DENIED else "UNEXPECTED",
                "file_add_native_winerror": denied_error,
                "scope": "Current effective token only; no alternate-user impersonation identity provisioned.",
            }
            print("HPR02_TOKEN_ACL_EVIDENCE=" + __import__("json").dumps(evidence, sort_keys=True))
            self.assertEqual(denied_error, ERROR_ACCESS_DENIED, evidence)
        finally:
            if directory_handle not in (None, INVALID_HANDLE_VALUE):
                kernel32.CloseHandle(directory_handle)
            if security_descriptor:
                kernel32.LocalFree(security_descriptor)
            kernel32.CloseHandle(token)
            # The DACL explicitly grants DELETE to the effective user.
            try:
                os.rmdir(fixture)
            except OSError:
                pass


if __name__ == "__main__":
    unittest.main()
