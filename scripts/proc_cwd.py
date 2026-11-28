"""Print the current directory of each given Windows process (64-bit), read from its PEB. Read-only.

    python scripts/proc_cwd.py <pid> [<pid> ...]
    python scripts/proc_cwd.py $(powershell -NoProfile -Command "(Get-Process ccx).Id -join ' '")

With numerics.parallel_points every point's solver has the same name and command line (ccx.exe -i job); each works
in its own temporary folder, so the folder tells which point a process belongs to (2026-11-28: the roller's 0.045 mm
point, stopped at the user's go-ahead without touching its two siblings). No psutil in the venv, hence ctypes."""
import ctypes
import sys
from ctypes import wintypes

PROCESS_QUERY_INFORMATION, PROCESS_VM_READ = 0x0400, 0x0010
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
ntdll = ctypes.WinDLL("ntdll")


class PBI(ctypes.Structure):
    _fields_ = [("Reserved1", ctypes.c_void_p), ("PebBaseAddress", ctypes.c_void_p),
                ("Reserved2", ctypes.c_void_p * 2), ("UniqueProcessId", ctypes.c_void_p),
                ("Reserved3", ctypes.c_void_p)]


def read(h, addr, n):
    buf = ctypes.create_string_buffer(n)
    got = ctypes.c_size_t()
    if not k32.ReadProcessMemory(h, ctypes.c_void_p(addr), buf, n, ctypes.byref(got)):
        raise OSError(ctypes.get_last_error())
    return buf.raw


def cwd(pid: int) -> str:
    h = k32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)
    if not h:
        raise OSError(ctypes.get_last_error())
    try:
        pbi = PBI()
        ntdll.NtQueryInformationProcess(h, 0, ctypes.byref(pbi), ctypes.sizeof(pbi), None)
        params = int.from_bytes(read(h, pbi.PebBaseAddress + 0x20, 8), "little")
        us = read(h, params + 0x38, 16)                       # CurrentDirectory.DosPath (UNICODE_STRING)
        length = int.from_bytes(us[0:2], "little")
        buf = int.from_bytes(us[8:16], "little")
        return read(h, buf, length).decode("utf-16-le")
    finally:
        k32.CloseHandle(h)


for a in sys.argv[1:]:
    try:
        print(a, cwd(int(a)))
    except OSError as e:
        print(a, "error", e)
