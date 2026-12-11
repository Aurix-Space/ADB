# Universal Android ADB — Local MCP + Phase 2 foundation

A cross-platform **read-only** Android ADB diagnostic MCP server.
The local MCP server supports multiple attached Android devices through
explicit device selection. Phase 2 infrastructure is being built separately
for authenticated remote orchestration.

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

## Phase 2 infrastructure
A separate Supabase project has been provisioned for ADB bridge metadata:
`dkdzcdrxvchmlzxvfvfh` (region: ap-south-1).
The first database migration creates a private `adb_private` schema with:
- device registry and hashed device identifiers
- expiring pairing-code records
- expiring/revocable bridge credential hashes
- a bounded, read-only diagnostic job queue
- minimal audit events

The schema is private, RLS is enabled on every table, and direct
`anon`/ `authenticated` table access is revoked. Server-side access is
reserved for `service_role`; never expose that key in a desktop client,
repository, browser bundle, or public logs.

**Phase 2 is not yet complete or publicly enabled.** The hosted Streamable
HTTP MCP authentication layer, pairing API, bridge agent, job claim/result
protocol, revocation flow, installer packaging, end-to-end tests, and
ChatGPT app publication still need implementation and verification. The
existing Vercel health endpoint is not a working remote MCP endpoint.

## Privacy and safety
- Local Phase 1 sends no phone data to a cloud service.
- Only fixed read-only diagnostic commands are implemented.
- There is no arbitrary shell passthrough and no device write/flash/root/unlock tool.
- Cloud bridge features must use explicit account pairing, short-lived scoped
  credentials, per-user isolation, revocation, and minimal telemetry.
- Avoid sharing serial numbers, logs with personal data, or screenshots
  containing account/device identifiers publicly.

## Tests

    python -m pip install -e ".[test]"
    python -m pytest -q

## Release status
This repository contains the Phase 1 local MCP implementation and Phase 2
secure database foundation. It is not yet a published ChatGPT app or a
deployed public multi-user MCP service. A USB-connected phone remains local
to the computer running ADB; a cloud service cannot access it directly.
