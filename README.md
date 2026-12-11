# Universal Android ADB — Phase 1 Complete Diagnostic MCP

A cross-platform **local, read-only** Android ADB diagnostic MCP server.
It is designed for a user's own computer and supports multiple attached
Android devices through explicit device selection.

## Included 11 MCP tools
1. `list_devices`
2. `get_device_info`
3. `get_android_version`
4. `get_build_info`
5. `get_fingerprint_info`
6. `get_cpu_info`
7. `get_battery_info`
8. `get_storage_info`
9. `get_memory_info`
10. `get_display_info`
11. `get_device_status`

## Requirements
- Windows, macOS or Linux
- Python 3.11+
- Android Platform Tools (`adb`) installed and available on PATH
  (or set `ADB_PATH` to the full adb executable path)
- USB debugging enabled and the computer authorized on the phone

## Windows setup
Open PowerShell and run these commands from the extracted project folder:

    .\scripts\setup-windows.ps1
    adb devices -l
    .\scripts\run-windows.ps1

If PowerShell blocks local scripts, use the commands directly:

    py -3 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m adb_mcp.server

## macOS/Linux setup

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python -m adb_mcp.server

## Multi-device use
Run `list_devices`. If more than one authorized device is connected,
pass the exact `device_id` shown by `list_devices` to each diagnostic tool.
Serial values are transient tool inputs; do not publish diagnostic output
containing identifiers.

## Privacy and safety
- No phone data is uploaded to a cloud service by this code.
- No device diagnostic results are persisted by this MCP server.
- Only fixed read-only diagnostic commands are implemented.
- There is no arbitrary shell passthrough and no write/flash/root/unlock tools.
- Avoid sharing full serial numbers, logs with personal data, or screenshots
  containing account/device identifiers publicly.

## Tests

    python -m pip install -e ".[test]"
    python -m pytest -q

## Release status
This repository currently contains the Phase 1 local MCP implementation,
not a published ChatGPT app and not a deployed public multi-user service.
Public access needs a separately designed authenticated HTTPS service and
per-user local bridge described in `docs/ARCHITECTURE.md`. A repository
upload alone cannot make a USB-connected phone accessible to ChatGPT web.
