# BeemEnergy

[![GitHub release (latest by date)](https://img.shields.io/github/v/release/fratton/BeemEnergy?style=flat-square)](https://github.com/fratton/BeemEnergy/releases)
[![GitHub last commit](https://img.shields.io/github/last-commit/fratton/BeemEnergy?style=flat-square)](https://github.com/fratton/BeemEnergy/commits/main)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)

Beem Energy Plugin for Domoticz home automation.

Display Beem solar panel power from undocumented cloud API.

---

## 📥 Installation

### Option 1: Via Git (Recommended for Domoticz)
1. Navigate to your Domoticz plugins directory:
   ```bash
   cd ~/domoticz/plugins
   ```
2. Clone this repository:
   ```bash
   git clone https://github.com/fratton/BeemEnergy.git
   ```
3. Restart Domoticz.

### Option 2: Manual download
Download the latest release from [GitHub Releases](https://github.com/fratton/BeemEnergy/releases/latest) and place the `plugin.py` file in your Domoticz plugins directory.

---

## ⚙️ Configuration

1. In Domoticz, go to **Hardware** and add the **Beem Energy** plugin.
2. Configure the following parameters:
   - **Email Beem**: Your Beem Energy account email.
   - **Password Beem**: Your Beem Energy account password.
   - **Interval (sec)**: Polling interval in seconds (default: 60, minimum 10). The Domoticz heartbeat stays at 10 s; the plugin schedules its own API calls.

3. The plugin will automatically create two devices:
   - **Beem Energy Power** (Usage): instantaneous solar power in W.
   - **counter** (kWh meter, mode *Energy read: Computed*): same power, and Domoticz integrates it over time into daily/total kWh.

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Contributing

Contributions are welcome! Please read our [Contribution Guidelines](CONTRIBUTING.md) for details on how to contribute.

---

## 📅 Changelog

See the [Changelog](CHANGELOG.md) for a list of changes and releases.

**Latest Release**: [v1.3.0](https://github.com/fratton/BeemEnergy/releases/tag/v1.3.0) - New "counter" kWh device (computed energy), Active hours parameter removed, startup crash fix
