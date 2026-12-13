"""
Unit tests for token handling and plugin shutdown.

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
    spec = importlib.util.spec_from_file_location("beem_plugin_token", path)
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


class TestToken(unittest.TestCase):

    def setUp(self):
        DEVICES.clear()
        FAKE_DOMOTICZ.Error.reset_mock()
        self.login_status = 200
        self.summary_status = 200
        self.module = load_plugin({"Mode1": "user@example.com", "Mode2": "secret", "Mode3": "60"})
        self.plugin = self.module.BasePlugin()
        self.plugin.onStart()
        self.plugin.session.post = self.fake_post

    def fake_post(self, url, json=None, headers=None, timeout=None):
        if url.endswith("login"):
            return response(self.login_status, {"accessToken": "test_token"})
        return response(self.summary_status, [{"wattHour": 321}])

    def test_401_resets_token(self):
        # requests.Response is falsy for 4xx: 'if e.response and ...' never matched
        self.summary_status = 401
        self.plugin.onHeartbeat()
        self.assertIsNone(self.plugin.token)
        self.assertIsNone(self.plugin.token_expiry)

    def test_login_401_is_reported(self):
        self.login_status = 401
        self.assertFalse(self.plugin.getToken())
        messages = [call.args[0] for call in FAKE_DOMOTICZ.Error.call_args_list]
        self.assertIn("Invalid credentials or expired token", messages)

    def test_successful_poll(self):
        self.plugin.onHeartbeat()
        self.assertEqual(self.plugin.token, "test_token")
        self.assertEqual(power(DEVICES[1]), "321")

    def test_onstop_closes_session(self):
        session = self.plugin.session = MagicMock()
        self.plugin.onStop()
        session.close.assert_called_once_with()
        self.assertIsNone(self.plugin.session)


if __name__ == "__main__":
    unittest.main()
