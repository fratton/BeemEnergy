# Beem Energy Domoticz plugin
# Author: fratton
# Version: 1.2.0

"""
<plugin key="beemenergy" name="Beem Energy" author="fratton" version="1.2" externallink="https://github.com/fratton/BeemEnergy">
    <description>
        Domoticz plugin to retrieve the instantaneous power output of the Beem Energy kit.<br/>
        <h2>BeemEnergy Plugin version 1.2.0</h2><br/>
        <ul>
            <li>Optimized to reduce API requests</li>
            <li>Robust error handling</li>
            <li>JWT token caching</li>
            <li>Correct Domoticz device management</li>
        </ul>
    </description>
    <params>
        <param field="Mode1" label="Beem Email" width="200px" required="true" default=""/>
        <param field="Mode2" label="Beem Password" width="200px" required="true" default="" password="true"/>
        <param field="Mode3" label="Interval (sec)" width="100px" required="true" default="60"/>
        <param field="Mode4" label="Active hours (e.g. 6-22, empty = always)" width="100px" required="false" default=""/>
    </params>
</plugin>
"""

from __future__ import annotations

from datetime import datetime, timedelta
import requests
from requests.exceptions import RequestException, HTTPError, ConnectionError, Timeout

try:
    import Domoticz
except ImportError:
    # tests with fakeDomoticz
    pass

# Constants
LOGIN_URL = "https://api-x.beem.energy/beemapp/user/login"
SUMMARY_URL = "https://api-x.beem.energy/beemapp/box/summary"
DEFAULT_INTERVAL = 60
GENERAL_DEVICE_TYPE = 243  # Domoticz "General" type (kWh meter); the legacy device is "Usage" (248)
TOKEN_EXPIRY_MARGIN = 300  # 5 minutes before expiry (assuming 1h token validity)


class BasePlugin:
    def __init__(self):
        self.email: str = ""
        self.password: str = ""
        self.interval: int = DEFAULT_INTERVAL
        self.token: str | None = None
        self.token_expiry: datetime | None = None
        self.session: requests.Session | None = None
        self.last_month: int | None = None
        self.last_year: int | None = None
        self.next_poll: datetime = datetime.now()
        self.active_hours: tuple[int, int] | None = None
        self.idle_reported: bool = False

    def onStart(self) -> None:
        """Initialize the plugin on startup."""
        Domoticz.Log("Beem Energy plugin started")

        # Validate parameters
        try:
            self.email = Parameters.get("Mode1", "").strip()
            self.password = Parameters.get("Mode2", "").strip()
            self.interval = max(10, int(Parameters.get("Mode3", DEFAULT_INTERVAL)))
        except (ValueError, TypeError) as e:
            Domoticz.Error(f"Invalid parameters: {e}")
            self.interval = DEFAULT_INTERVAL
        self.active_hours = self.parseActiveHours(Parameters.get("Mode4", ""))

        # Initialize HTTP session
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})

        # Create device ONLY if it does not exist.
        # New installations get a General kWh meter with "Energy read: Computed": it shows the power
        # and Domoticz integrates it into daily/total kWh. Existing installations keep their
        # "Usage" (W only) device, which is still updated.
        if 1 not in Devices:
            Domoticz.Device(Name="Beem Energy", Unit=1, TypeName="kWh", Used=1,
                            Options={"EnergyMeterMode": "1"}).Create()
            Domoticz.Log("Device 'Beem Energy' (kWh, computed) created successfully.")
        else:
            Domoticz.Log("Device 'Beem Energy' already exists, using existing device.")

        Domoticz.Heartbeat(HEARTBEAT)

    @staticmethod
    def parseActiveHours(value: str) -> tuple[int, int] | None:
        """
        Parse "start-end" hours (end excluded, may wrap past midnight).
        Returns None (always active) for an empty or invalid value.
        """
        value = (value or "").strip()
        if not value:
            return None
        try:
            start, end = (int(part) for part in value.split("-", 1))
            if not (0 <= start <= 23 and 0 <= end <= 24) or start == end:
                raise ValueError
        except ValueError:
            Domoticz.Error(f"Invalid active hours '{value}', expected e.g. 6-22; polling all day")
            return None
        return start, end

    def isActive(self, now: datetime) -> bool:
        """Return True if the API may be polled at this time (active hours)."""
        if self.active_hours is None:
            return True
        start, end = self.active_hours
        if start < end:
            return start <= now.hour < end
        return now.hour >= start or now.hour < end  # range wrapping past midnight

    def getToken(self) -> bool:
        """
        Retrieve a JWT token from the Beem Energy API.
        Returns True if successful, False otherwise.
        """
        if self.token and self.token_expiry and datetime.now() < self.token_expiry:
            Domoticz.Debug("Token still valid, reusing it")
            return True

        payload = {"email": self.email, "password": self.password}
        try:
            response = self.session.post(
                LOGIN_URL,
                json=payload,
                timeout=10  # 10 seconds timeout
            )
            response.raise_for_status()
            data = response.json()
            self.token = data.get("accessToken")
            if not self.token:
                Domoticz.Error("Invalid API response: missing accessToken")
                return False

            # Use timedelta to add seconds to datetime
            self.token_expiry = datetime.now() + timedelta(seconds=TOKEN_EXPIRY_MARGIN)
            Domoticz.Debug("New token obtained successfully")
            return True

        except HTTPError as e:
            Domoticz.Error(f"HTTP error while retrieving token: {e}")
            # A 4xx/5xx Response is falsy, so compare with None explicitly
            if e.response is not None and e.response.status_code == 401:
                Domoticz.Error("Invalid credentials or expired token")
            return False
        except (ConnectionError, Timeout) as e:
            Domoticz.Error(f"Connection error while retrieving token: {e}")
            return False
        except Exception as e:
            Domoticz.Error(f"Unexpected error while retrieving token: {e}")
            return False

    def getInstantPower(self) -> int | None:
        """
        Retrieve instantaneous power from the Beem Energy API.
        Returns power in watts or None in case of error.
        """
        now = datetime.now()
        # Optimization: only recalculate month/year if necessary
        if self.last_month != now.month or self.last_year != now.year:
            self.last_month = now.month
            self.last_year = now.year

        payload = {"month": self.last_month, "year": self.last_year}
        headers = {"Authorization": f"Bearer {self.token}"}

        try:
            response = self.session.post(
                SUMMARY_URL,
                json=payload,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            if not isinstance(data, list) or len(data) == 0:
                Domoticz.Error("Invalid API response: missing data")
                return None

            power = data[0].get("wattHour")
            if power is None:
                Domoticz.Error("Invalid API response: missing wattHour")
                return None

            if not isinstance(power, (int, float)):
                Domoticz.Error(f"Invalid power value: {power}")
                return None

            return int(power)

        except HTTPError as e:
            Domoticz.Error(f"HTTP error while retrieving power: {e}")
            if e.response is not None and e.response.status_code == 401:
                # Token likely expired, reset it
                self.token = None
                self.token_expiry = None
            return None
        except (ConnectionError, Timeout) as e:
            Domoticz.Error(f"Connection error while retrieving power: {e}")
            return None
        except Exception as e:
            Domoticz.Error(f"Unexpected error while retrieving power: {e}")
            return None

    def onStop(self) -> None:
        """Release the HTTP session when the plugin stops."""
        if self.session is not None:
            self.session.close()
            self.session = None

    def onHeartbeat(self) -> None:
        """
        Called every HEARTBEAT seconds.
        Polls the API every "Interval" seconds, during active hours only.
        """
        now = datetime.now()
        if now < self.next_poll:
            return
        self.next_poll = now + timedelta(seconds=self.interval)

        if not self.isActive(now):
            # Outside active hours: report 0 W once, so the last daytime value is not kept
            if not self.idle_reported:
                self.updateDevices(0)
                self.idle_reported = True
                Domoticz.Log("Outside active hours: power set to 0 W, polling paused")
            return
        self.idle_reported = False

        try:
            if not self.getToken():
                Domoticz.Error("Failed to retrieve a valid token")
                return

            power = self.getInstantPower()
            if power is None:
                Domoticz.Error("Failed to retrieve power")
                return

            self.updateDevice(power)
            Domoticz.Log(f"Current Beem Energy solar power: {power} W")

        except Exception as e:
            Domoticz.Error(f"Unexpected error in onHeartbeat: {e}")

    def updateDevice(self, power: int) -> None:
        """Push the power (W) in the format expected by the device type."""
        if 1 not in Devices:
            return
        if Devices[1].Type == GENERAL_DEVICE_TYPE:
            # kWh meter: "power;energy", the energy part is ignored in Computed mode
            Devices[1].Update(nValue=0, sValue=f"{power};0")
        else:
            # legacy Usage device: power only
            Devices[1].Update(nValue=0, sValue=str(power))


    def updateDevices(self, power: int) -> None:
        """Push the power (W) to the plugin devices that exist."""
        if 1 in Devices:
            Devices[1].Update(nValue=0, sValue=str(power))


_global_plugin = BasePlugin()


def onStart() -> None:
    _global_plugin.onStart()


def onStop() -> None:
    _global_plugin.onStop()


def onHeartbeat() -> None:
    _global_plugin.onHeartbeat()
