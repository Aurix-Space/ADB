"""Vercel HTTP health endpoint for Universal Android ADB.

This endpoint confirms the hosted project is running. It deliberately does
not claim access to a user's USB-connected phone; that requires a separately
paired and authenticated local desktop bridge.
"""
from fastapi import FastAPI

app = FastAPI(
    title="Universal Android ADB",
    version="0.2.1",
    description="Hosted health endpoint; local ADB diagnostics remain on the user's computer.",
)

@app.get("/")
async def root():
    return {
        "name": "Universal Android ADB",
        "status": "online",
        "service": "health-check",
        "adb_bridge": "not_connected",
        "mcp_transport": "not_yet_deployed",
        "message": "The hosted endpoint is online. Connect a separately authenticated local ADB bridge before device diagnostics are available.",
    }

@app.get("/api/health")
async def health():
    return {
        "ok": True,
        "service": "universal-android-adb",
        "version": "0.2.1",
        "adb_bridge": "not_connected",
        "mcp_ready": False,
    }
