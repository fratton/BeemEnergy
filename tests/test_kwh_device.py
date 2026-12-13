"""
Unit tests for the kWh meter device and the legacy Usage device.

Domoticz and the Beem API are mocked: run with `python -m unittest discover tests`.
"""
import importlib.util
import pathlib
import sys
import types
import unittest
from unittest.mock import MagicMock

import requests

TYPES = {"kWh": 243, "Usage": 248}  # Domoticz device types created by these TypeName values


class FakeDevice:
    """Minimal stand-in for Domoticz.Device."""

    def __init__(self, Name, Unit, TypeName, Used=0, Options=None, **kwargs):
        self.Name = Name
        self.Unit = Unit
        self.Type = TYPES[TypeName]
        self.Used = Used
        self.Options = Options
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


def load_plugin():
    """Load plugin.py as a fresh module."""
    path = pathlib.Path(__file__).resolve().parent.parent / "plugin.py"
    spec = importlib.util.spec_from_file_location("beem_plugin_kwh", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["Domoticz"] = FAKE_DOMOTICZ  # each test file has its own fake module
    spec.loader.exec_module(module)
    module.Devices = DEVICES
    module.Parameters = {"Mode1": "user@example.com", "Mode2": "secret", "Mode3": "60"}
    return module


def response(status_code, payload):
    """Build a real requests.Response with a JSON body."""
    resp = requests.models.Response()
    resp.status_code = status_code
    resp._content = requests.compat.json.dumps(payload).encode()
    resp.url = "https://api-x.beem.energy/test"
    return resp


def fake_post(url, json=None, headers=None, timeout=None):
    if url.endswith("login"):
        return response(200, {"accessToken": "test_token"})
    return response(200, [{"wattHour": 321}])


class TestKwhDevice(unittest.TestCase):

    def setUp(self):
        DEVICES.clear()
        self.module = load_plugin()

    def start(self):
        plugin = self.module.BasePlugin()
        plugin.onStart()
        plugin.session.post = fake_post
        return plugin

    def test_new_install_creates_computed_kwh_meter(self):
        self.start()
        self.assertEqual(DEVICES[1].Type, 243)
        self.assertEqual(DEVICES[1].Options, {"EnergyMeterMode": "1"})
        self.assertEqual(DEVICES[1].Used, 1)

    def test_kwh_meter_receives_power_and_energy_fields(self):
        plugin = self.start()
        plugin.onHeartbeat()
        self.assertEqual(DEVICES[1].sValue, "321;0")

    def test_existing_usage_device_is_kept_and_updated(self):
        FakeDevice(Name="Beem Energy Power", Unit=1, TypeName="Usage").Create()
        legacy = DEVICES[1]
        plugin = self.start()
        plugin.onHeartbeat()
        self.assertIs(DEVICES[1], legacy)
        self.assertEqual(DEVICES[1].sValue, "321")


if __name__ == "__main__":
    unittest.main()
