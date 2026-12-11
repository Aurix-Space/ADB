from unittest.mock import patch

import pytest

from adb_mcp import adb_client as adb


def test_parse_devices_and_authorization():
    sample = (
        "List of devices attached\n"
        "ABC123 device product:RMX2170 model:RMX2170\n"
        "XYZ offline transport_id:2\n"
        "NOPE unauthorized usb:1-1\n"
    )
    with patch.object(adb, "run_adb", return_value=sample):
        rows = adb.list_devices()
    assert rows[0]["device_id"] == "ABC123"
    assert rows[0]["state"] == "device"
    assert rows[1]["authorized"] == "false"
    assert rows[2]["state"] == "unauthorized"


def test_ignores_adb_daemon_startup_lines():
    sample = (
        "* daemon not running; starting now at tcp:5037\n"
        "* daemon started successfully\n"
        "List of devices attached\n"
        "PHONE123 device product:test\n"
    )
    with patch.object(adb, "run_adb", return_value=sample):
        rows = adb.list_devices()
    assert len(rows) == 1
    assert rows[0]["device_id"] == "PHONE123"


def test_rejects_unexpected_device_list_response():
    with patch.object(adb, "run_adb", return_value="ADB server is unavailable"):
        with pytest.raises(adb.ADBError, match="unexpected"):
            adb.list_devices()


def test_resolve_single_ready_device():
    with patch.object(adb, "list_devices", return_value=[{"device_id": "ABC", "state": "device"}]):
        assert adb.resolve_device() == "ABC"


def test_resolve_requires_selection_for_multiple_devices():
    with patch.object(adb, "list_devices", return_value=[
        {"device_id": "A", "state": "device"},
        {"device_id": "B", "state": "device"},
    ]):
        with pytest.raises(adb.ADBError, match="Multiple"):
            adb.resolve_device()


def test_resolve_rejects_offline_device():
    with patch.object(adb, "list_devices", return_value=[{"device_id": "A", "state": "offline"}]):
        with pytest.raises(adb.ADBError, match="No authorized"):
            adb.resolve_device()


def test_rejects_requested_device_that_is_not_ready():
    with patch.object(adb, "list_devices", return_value=[{"device_id": "A", "state": "offline"}]):
        with pytest.raises(adb.ADBError, match="not connected"):
            adb.resolve_device("A")


def test_getprops_uses_fixed_property_names():
    with patch.object(adb, "resolve_device", return_value="ABC"), patch.object(
        adb,
        "getprops",
        return_value={
            "ro.build.version.release": "13",
            "ro.build.version.sdk": "33",
            "ro.build.version.codename": "REL",
        },
    ):
        result = adb.android_version()
    assert result["android_version"] == "13"
    assert result["sdk"] == "33"


def test_adb_missing_has_actionable_error():
    with patch.object(adb.os, "environ", {}), patch.object(adb.shutil, "which", return_value=None):
        with pytest.raises(adb.ADBError, match="ADB executable not found"):
            adb.adb_path()
