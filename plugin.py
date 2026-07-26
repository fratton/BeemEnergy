# Beem Energy Domoticz plugin
# Auteur : fratton

"""
<plugin key="beemenergy" name="Beem Energy" author="fratton" version="1.0" externallink="https://github.com/fratton/BeemEnergy">
    <description>
        Domoticz plugin to retrieve the instantaneous power output of the Beem Energy kit.<br/>
        <h2>BeemEnergy Plugin version 1.0.0</h2><br/>
    </description>
    <params>
        <param field="Mode1" label="Email Beem" width="200px" required="true" default=""/>
        <param field="Mode2" label="Password Beem" width="200px" required="true" default="" password="true"/>
        <param field="Mode3" label="Intervalle (sec)" width="100px" required="true" default="60"/>
    </params>
</plugin>
"""

import datetime
import requests

try:
    import Domoticz
except ImportError:
    # tests with fakeDomoticz
    pass

LOGIN_URL = "https://api-x.beem.energy/beemapp/user/login"
SUMMARY_URL = "https://api-x.beem.energy/beemapp/box/summary"


class BasePlugin:
    def __init__(self):
        self.email = ""
        self.password = ""
        self.interval = 60
        self.token = None

    def onStart(self):
        Domoticz.Log("Beem Energy plugin start")

        self.email = Parameters["Mode1"]
        self.password = Parameters["Mode2"]
        self.interval = int(Parameters["Mode3"])

        if len(Devices) == 0:
            Domoticz.Device(Name="power", Unit=1, TypeName="Usage").Create()

        Domoticz.Heartbeat(self.interval)

    def getToken(self):
        payload = {"email": self.email, "password": self.password}
        r = requests.post(LOGIN_URL, json=payload)
        r.raise_for_status()
        self.token = r.json()["accessToken"]

    def getInstantPower(self):
        now = datetime.datetime.now()
        payload = {"month": now.month, "year": now.year}
        headers = {"Authorization": f"Bearer {self.token}"}
        r = requests.post(SUMMARY_URL, json=payload, headers=headers)
        r.raise_for_status()
        data = r.json()
        return data[0]["wattHour"]

    def onHeartbeat(self):
        try:
            self.getToken()
            power = self.getInstantPower()
            Devices[1].Update(nValue=0, sValue=str(power))
            Domoticz.Log(f"Current Beem Energy solar power : {power} W")
        except Exception as e:
            Domoticz.Error(f"Error Beem Energy : {e}")


_global_plugin = BasePlugin()


def onStart():
    _global_plugin.onStart()


def onHeartbeat():
    _global_plugin.onHeartbeat()
