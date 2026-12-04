from __future__ import annotations

import base64
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

DPAPI_TAG = "dpapi1:"
KEYRING_TAG = "keyring:"
SERVICE = "saltyy"

_warned: set[str] = set()
_restricted: set[str] = set()
_SCOPE = hashlib.sha256(str(Path(__file__).resolve().parent.parent).encode("utf-8")).hexdigest()[:12]


def _item(name: str) -> str:
    return f"{name}@{_SCOPE}"


def _warn(key: str, message: str) -> None:
    if key not in _warned:
        _warned.add(key)
        print(f"  secret store: {message}", file=sys.stderr)


def _dpapi(encrypt: bool, data: bytes, name: str) -> bytes | None:
    import ctypes
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]

    def make(raw: bytes):
        buf = ctypes.create_string_buffer(raw, len(raw))
        return Blob(len(raw), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), buf

    crypt32, kernel32 = ctypes.windll.crypt32, ctypes.windll.kernel32
    kernel32.LocalFree.argtypes = [ctypes.c_void_p]
    kernel32.LocalFree.restype = ctypes.c_void_p
    blob_p = ctypes.POINTER(Blob)
    if encrypt:
        crypt32.CryptProtectData.argtypes = [blob_p, wintypes.LPCWSTR, blob_p, ctypes.c_void_p,
                                             ctypes.c_void_p, wintypes.DWORD, blob_p]
        crypt32.CryptProtectData.restype = wintypes.BOOL
        fn, first = crypt32.CryptProtectData, "Saltyy"
    else:
        crypt32.CryptUnprotectData.argtypes = [blob_p, ctypes.c_void_p, blob_p, ctypes.c_void_p,
                                               ctypes.c_void_p, wintypes.DWORD, blob_p]
        crypt32.CryptUnprotectData.restype = wintypes.BOOL
        fn, first = crypt32.CryptUnprotectData, None

    data_in, keep_data = make(data)
    entropy, keep_entropy = make(b"Saltyy:" + name.encode("utf-8"))
    data_out = Blob()
    ok = fn(ctypes.byref(data_in), first, ctypes.byref(entropy), None, None, 0x1, ctypes.byref(data_out))
    del keep_data, keep_entropy
    if not ok:
        return None
    try:
        return ctypes.string_at(data_out.pbData, data_out.cbData)
    finally:
        kernel32.LocalFree(ctypes.cast(data_out.pbData, ctypes.c_void_p))


def available() -> bool:
    return os.name == "nt"


def is_protected(stored: str) -> bool:
    return stored.startswith(DPAPI_TAG)


def protect(name: str, value: str) -> str:
    if not value:
        return ""
    if os.name == "nt":
        try:
            blob = _dpapi(True, value.encode("utf-8"), name)
        except Exception:
            blob = None
        if blob:
            return DPAPI_TAG + base64.b64encode(blob).decode("ascii")
    return value


def reveal(name: str, stored: str) -> str:
    if not stored:
        return ""
    if stored.startswith(DPAPI_TAG):
        if os.name != "nt":
            return ""
        try:
            raw = _dpapi(False, base64.b64decode(stored[len(DPAPI_TAG):]), name)
        except Exception:
            return ""
        return raw.decode("utf-8", "replace") if raw else ""
    return stored


def discard(name: str) -> None:
    pass


def restrict_file(path: str | os.PathLike, force: bool = False) -> None:
    if os.name != "nt":
        return
    target = Path(path)
    user = os.environ.get("USERNAME", "")
    if not user:
        return
    domain = os.environ.get("USERDOMAIN", "")
    who = f"{domain}\\{user}" if domain else user
    try:
        target.touch(exist_ok=True)
        subprocess.run(["icacls", str(target), "/inheritance:r", "/grant:r", f"{who}:F"],
                       capture_output=True, timeout=15)
    except Exception:
        pass