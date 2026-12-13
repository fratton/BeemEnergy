"""
Unit tests for polling scheduling and active hours.

Domoticz and the Beem API are mocked: run with `python -m unittest discover tests`.
"""
import importlib.util
import pathlib
import sys
import types
import unittest
from datetime import datetime, timedelta
from unittest.mock import MagicMock

import requests


class FakeDevice:
    """Minimal stand-in for Domoticz.Device."""

    def __init__(self, Name, Unit, TypeName, **kwargs):
        self.Name = Name
        self.Unit = Unit
        self.TypeName = TypeName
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
    spec = importlib.util.spec_from_file_location("beem_plugin_polling", path)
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


def power(device):
    """Power part of the device value ("W" or "W;Wh" depending on the device type)."""
    return device.sValue.split(";")[0]


class TestPolling(unittest.TestCase):

    def setUp(self):
        DEVICES.clear()
        FAKE_DOMOTICZ.Heartbeat.reset_mock()
        self.calls = []
        self.module = load_plugin({"Mode1": "user@example.com", "Mode2": "secret",
                                   "Mode3": "600", "Mode4": "6-22"})
        self.plugin = self.module.BasePlugin()
        self.plugin.onStart()
        self.plugin.session.post = self.fake_post
        self.now = datetime(2026, 12, 13, 12, 0, 0)
        self.module.datetime = self.fake_datetime()
        self.plugin.next_poll = self.now

    def fake_datetime(self):
        test = self

        class FakeDatetime(datetime):
            @classmethod
            def now(cls, tz=None):
                return test.now
        return FakeDatetime

    def fake_post(self, url, json=None, headers=None, timeout=None):
        self.calls.append(url.rsplit("/", 1)[1])
        if url.endswith("login"):
            return response(200, {"accessToken": "test_token"})
        return response(200, [{"wattHour": 321}])

    def test_fixed_heartbeat(self):
        FAKE_DOMOTICZ.Heartbeat.assert_called_once_with(self.module.HEARTBEAT)

    def test_no_poll_before_interval(self):
        self.plugin.onHeartbeat()
        self.now += timedelta(seconds=10)
        self.plugin.onHeartbeat()
        self.assertEqual(self.calls, ["login", "summary"])
        self.assertEqual(power(DEVICES[1]), "321")

    def test_poll_after_interval(self):
        self.plugin.onHeartbeat()
        self.now += timedelta(seconds=600)
        self.plugin.onHeartbeat()
        self.assertEqual(self.calls.count("summary"), 2)

    def test_outside_active_hours(self):
        self.plugin.onHeartbeat()
        self.now = datetime(2026, 12, 13, 23, 0, 0)
        self.plugin.next_poll = self.now
        self.plugin.onHeartbeat()
        self.now += timedelta(seconds=600)
        self.plugin.onHeartbeat()
        self.assertEqual(self.calls, ["login", "summary"])
        self.assertEqual(power(DEVICES[1]), "0")

    def test_minimum_interval(self):
        module = load_plugin({"Mode1": "a", "Mode2": "b", "Mode3": "1", "Mode4": ""})
        plugin = module.BasePlugin()
        plugin.onStart()
        self.assertEqual(plugin.interval, 10)
        self.assertIsNone(plugin.active_hours)

    def test_parse_active_hours(self):
        parse = self.module.BasePlugin.parseActiveHours
        self.assertIsNone(parse(""))
        self.assertEqual(parse("6-22"), (6, 22))
        self.assertEqual(parse("22-6"), (22, 6))
        self.assertIsNone(parse("x"))
        self.assertIsNone(parse("5-5"))
        self.assertIsNone(parse("6-25"))

    def test_active_hours_wrap_past_midnight(self):
        self.plugin.active_hours = (22, 6)
        self.assertTrue(self.plugin.isActive(datetime(2026, 1, 1, 23, 0)))
        self.assertTrue(self.plugin.isActive(datetime(2026, 1, 1, 5, 0)))
        self.assertFalse(self.plugin.isActive(datetime(2026, 1, 1, 12, 0)))


if __name__ == "__main__":
    unittest.main()
