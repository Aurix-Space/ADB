"""Safe, read-only ADB client. Only fixed diagnostic command shapes are exposed."""
from __future__ import annotations
import os
import shutil
import subprocess
from typing import Sequence

class ADBError(RuntimeError):
    pass

def adb_path() -> str:
    configured = os.environ.get("ADB_PATH")
    exe = configured or shutil.which("adb")
    if not exe:
        raise ADBError("ADB executable not found. Install Android Platform Tools and add adb to PATH, or set ADB_PATH.")
    return exe

def run_adb(args: Sequence[str], timeout: int = 15) -> str:
    """Run a fixed internal ADB argument list; no user-provided shell command is accepted."""
    try:
        proc = subprocess.run([adb_path(), *args], capture_output=True, text=True, timeout=timeout,
                              check=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired as exc:
        raise ADBError(f"ADB timed out after {timeout} seconds.") from exc
    except OSError as exc:
        raise ADBError(f"Could not start ADB: {exc}") from exc
    if proc.returncode != 0:
        raise ADBError((proc.stderr or proc.stdout or "ADB command failed").strip())
    return proc.stdout.strip()

def list_devices() -> list[dict[str, str]]:
    output = run_adb(["devices", "-l"])
    devices: list[dict[str, str]] = []
    for line in output.splitlines()[1:]:
        parts = line.split()
        if len(parts) < 2:
            continue
        serial, state = parts[0], parts[1]
        devices.append({"device_id": serial, "state": state, "details": " ".join(parts[2:]),
                        "authorized": "true" if state == "device" else "false"})
    return devices

def resolve_device(device_id: str | None = None) -> str:
    devices = list_devices()
    ready = [d["device_id"] for d in devices if d["state"] == "device"]
    if device_id:
        if device_id not in ready:
            raise ADBError("The requested device is not connected and authorized. Check adb devices -l.")
        return device_id
    if not ready:
        states = ", ".join(f'{d["device_id"]}:{d["state"]}' for d in devices) or "no devices listed"
        raise ADBError(f"No authorized Android device is ready ({states}). Check USB debugging and authorization.")
    if len(ready) > 1:
        raise ADBError("Multiple authorized devices found. Pass device_id from list_devices to select one.")
    return ready[0]

def shell(device_id: str, *fixed_args: str) -> str:
    # Called only with hard-coded command/arguments below; no user shell passthrough exists.
    return run_adb(["-s", device_id, "shell", *fixed_args])

def getprops(device_id: str, keys: Sequence[str]) -> dict[str, str]:
    return {key: shell(device_id, "getprop", key) for key in keys}

def device_info(device_id: str | None = None) -> dict[str, str]:
    serial = resolve_device(device_id)
    p = getprops(serial, ["ro.product.manufacturer", "ro.product.brand", "ro.product.model",
        "ro.product.device", "ro.build.version.release", "ro.build.version.sdk",
        "ro.build.version.security_patch"])
    return {"device_id": serial, "manufacturer": p["ro.product.manufacturer"],
        "brand": p["ro.product.brand"], "model": p["ro.product.model"], "device": p["ro.product.device"],
        "android_version": p["ro.build.version.release"], "sdk": p["ro.build.version.sdk"],
        "security_patch": p["ro.build.version.security_patch"]}

def android_version(device_id: str | None = None) -> dict[str, str]:
    serial = resolve_device(device_id)
    p = getprops(serial, ["ro.build.version.release", "ro.build.version.sdk", "ro.build.version.codename"])
    return {"android_version": p["ro.build.version.release"], "sdk": p["ro.build.version.sdk"],
            "codename": p["ro.build.version.codename"]}

def build_info(device_id: str | None = None) -> dict[str, str]:
    serial = resolve_device(device_id)
    return getprops(serial, ["ro.build.display.id", "ro.build.id", "ro.build.version.incremental",
        "ro.build.type", "ro.build.tags", "ro.build.version.release", "ro.build.version.sdk",
        "ro.build.version.security_patch", "ro.product.manufacturer", "ro.product.model"])

def fingerprint_info(device_id: str | None = None) -> dict[str, str]:
    serial = resolve_device(device_id)
    return getprops(serial, ["ro.build.fingerprint", "ro.build.version.security_patch",
        "ro.boot.verifiedbootstate", "ro.boot.flash.locked"])

def cpu_info(device_id: str | None = None) -> dict[str, str]:
    serial = resolve_device(device_id)
    p = getprops(serial, ["ro.product.cpu.abi", "ro.product.cpu.abilist",
        "ro.soc.manufacturer", "ro.soc.model"])
    cpu = shell(serial, "cat", "/proc/cpuinfo")
    return {**p, "cpuinfo_excerpt": "\n".join(cpu.splitlines()[:80])}

def battery_info(device_id: str | None = None) -> dict[str, str]:
    serial = resolve_device(device_id)
    return {"raw_diagnostics": shell(serial, "dumpsys", "battery")[:12000]}

def storage_info(device_id: str | None = None) -> dict[str, str]:
    serial = resolve_device(device_id)
    return {"filesystem_usage": shell(serial, "df", "-h", "/data", "/sdcard")[:8000]}

def memory_info(device_id: str | None = None) -> dict[str, str]:
    serial = resolve_device(device_id)
    raw = shell(serial, "cat", "/proc/meminfo")
    wanted = ("MemTotal:", "MemFree:", "MemAvailable:", "Buffers:", "Cached:", "SwapTotal:", "SwapFree:")
    return {"memory_summary": "\n".join(line for line in raw.splitlines() if line.startswith(wanted))}

def display_info(device_id: str | None = None) -> dict[str, str]:
    serial = resolve_device(device_id)
    return {"display_size": shell(serial, "wm", "size"),
            "display_density": shell(serial, "wm", "density")}

def device_status(device_id: str | None = None) -> dict[str, str]:
    serial = resolve_device(device_id)
    return {"device_id": serial, "adb_state": "device",
            "boot_completed": shell(serial, "getprop", "sys.boot_completed"),
            "boot_animation_service": shell(serial, "getprop", "init.svc.bootanim")}
