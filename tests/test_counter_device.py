"""
Unit tests for the "Beem - Counter" kWh device.

Domoticz and the Beem API are mocked: run with `python -m unittest discover tests`.
"""
import importlib.util
import pathlib
import sys
import types
import unittest
from unittest.mock import MagicMock

import requests


class FakeDevice:
    """Minimal stand-in for Domoticz.Device."""

    def __init__(self, Name, Unit, TypeName, **kwargs):
        self.Name = Name
        self.Unit = Unit
        self.TypeName = TypeName
        self.Options = kwargs.get("Options")
        self.Type = {"kWh": 243, "Usage": 248}[TypeName]
        self.sValue = ""

    def Create(self):
        DEVICES[self.Unit] = self

    def Update(self, nValue, sValue):
        self.sValue = sValue


DEVICES = {}
FAKE_DOMOTICZ = types.ModuleType("Domoticz")
FAKE_DOMOTICZ.Device = FakeDevice
for _name in ("Debug", "Log", "Error", "Status", "Heartbeat"):
    setattr(FAKE_DOMOTICZ, _name, MagicMock())
sys.modules["Domoticz"] = FAKE_DOMOTICZ


def load_plugin(params):
    """Load plugin.py as a fresh module with the given Domoticz parameters."""
    path = pathlib.Path(__file__).resolve().parent.parent / "plugin.py"
    spec = importlib.util.spec_from_file_location("beem_plugin_counter", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["Domoticz"] = FAKE_DOMOTICZ  # each test file has its own fake module
    spec.loader.exec_module(module)
    module.Devices = DEVICES
    module.Parameters = params
    return module


def response(status_code, payload):
    """Build a real requests.Response with a JSON body."""
    resp = requests.models.Response()
    resp.status_code = status_code
    resp._content = requests.compat.json.dumps(payload).encode()
    resp.url = "https://api-x.beem.energy/test"
    return resp


class TestCounterDevice(unittest.TestCase):

    def setUp(self):
        DEVICES.clear()
        FAKE_DOMOTICZ.Error.reset_mock()
        self.module = load_plugin({"Mode1": "user@example.com", "Mode2": "secret", "Mode3": "60"})
        self.plugin = self.module.BasePlugin()
        self.plugin.onStart()

        def fake_post(url, json=None, headers=None, timeout=None):
            if url.endswith("login"):
                return response(200, {"accessToken": "test_token"})
            return response(200, [{"wattHour": 321}])

        self.plugin.session.post = fake_post

    def test_onstart_creates_both_devices(self):
        self.assertEqual(DEVICES[1].TypeName, "Usage")
        self.assertEqual(DEVICES[2].Name, "Beem - Counter")
        self.assertEqual(DEVICES[2].TypeName, "kWh")
        self.assertEqual(DEVICES[2].Options, {"EnergyMeterMode": "1"})

    def test_onstart_does_not_recreate_existing_devices(self):
        created = []
        FAKE_DOMOTICZ.Device = lambda **kwargs: created.append(kwargs) or FakeDevice(**kwargs)
        try:
            self.plugin.onStart()
        finally:
            FAKE_DOMOTICZ.Device = FakeDevice
        self.assertEqual(created, [])

    def test_poll_updates_counter_in_computed_format(self):
        self.plugin.onHeartbeat()
        self.assertEqual(DEVICES[1].sValue, "321")
        self.assertEqual(DEVICES[2].sValue, "321;0")

    def test_zero_power_updates_both_devices(self):
        self.plugin.updateDevices(0)
        self.assertEqual(DEVICES[1].sValue, "0")
        self.assertEqual(DEVICES[2].sValue, "0;0")

    def test_missing_power_device_does_not_block_counter(self):
        del DEVICES[1]
        self.plugin.updateDevices(321)
        self.assertEqual(DEVICES[2].sValue, "321;0")


if __name__ == "__main__":
    unittest.main()
