$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
if (-not (Test-Path ".\.venv\Scripts\python.exe")) {
    throw "Virtual environment missing. Run: .\scripts\setup-windows.ps1"
}
if (-not (Get-Command adb -ErrorAction SilentlyContinue) -and -not $env:ADB_PATH) {
    throw "ADB not found. Install Android Platform Tools, add adb to PATH, or set ADB_PATH."
}
.\.venv\Scripts\python.exe -m adb_mcp.server
