"""Universal Android ADB read-only MCP server."""
from mcp.server.fastmcp import FastMCP
from . import adb_client as adb

mcp = FastMCP("Universal Android ADB")

@mcp.tool()
def list_devices() -> list[dict[str, str]]:
    """List ADB-visible Android devices and their authorization state."""
    return adb.list_devices()

@mcp.tool()
def get_device_info(device_id: str | None = None) -> dict[str, str]:
    """Read device manufacturer, model, Android version, SDK and security patch."""
    return adb.device_info(device_id)

@mcp.tool()
def get_android_version(device_id: str | None = None) -> dict[str, str]:
    """Read Android release, SDK level and codename."""
    return adb.android_version(device_id)

@mcp.tool()
def get_build_info(device_id: str | None = None) -> dict[str, str]:
    """Read selected Android build properties."""
    return adb.build_info(device_id)

@mcp.tool()
def get_fingerprint_info(device_id: str | None = None) -> dict[str, str]:
    """Read build fingerprint, security patch and verified-boot status properties."""
    return adb.fingerprint_info(device_id)

@mcp.tool()
def get_cpu_info(device_id: str | None = None) -> dict[str, str]:
    """Read CPU ABI, SoC properties and a bounded /proc/cpuinfo excerpt."""
    return adb.cpu_info(device_id)

@mcp.tool()
def get_battery_info(device_id: str | None = None) -> dict[str, str]:
    """Read Android battery diagnostics."""
    return adb.battery_info(device_id)

@mcp.tool()
def get_storage_info(device_id: str | None = None) -> dict[str, str]:
    """Read filesystem usage for /data and /sdcard."""
    return adb.storage_info(device_id)

@mcp.tool()
def get_memory_info(device_id: str | None = None) -> dict[str, str]:
    """Read selected memory counters from /proc/meminfo."""
    return adb.memory_info(device_id)

@mcp.tool()
def get_display_info(device_id: str | None = None) -> dict[str, str]:
    """Read display resolution and density."""
    return adb.display_info(device_id)

@mcp.tool()
def get_device_status(device_id: str | None = None) -> dict[str, str]:
    """Read ADB readiness and basic Android boot status."""
    return adb.device_status(device_id)

if __name__ == "__main__":
    mcp.run(transport="stdio")
