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
   - **Active hours** (optional): hours during which the API is polled, e.g. `6-22` (end hour excluded; `22-6` wraps past midnight). Outside these hours the power is set to 0 W once and no request is sent. Empty = poll all day.

3. The plugin automatically creates a **Beem Energy** device: a General kWh meter with *Energy read: Computed*. It shows the current power, and Domoticz integrates it into daily and total kWh, so the production appears in energy graphs and scripts can read `WhTotal`.

### Upgrading from an older version

Installations made with an older version keep their **Usage** device (power only), which is still updated. To switch to the kWh meter:

- **Without keeping the power history**: delete the Usage device and restart the plugin; a kWh meter is created.
- **Keeping the history of an existing kWh meter** (e.g. a Dummy meter fed by a script): delete the Usage device, restart the plugin, then open the **old meter** and use **Replace**, choosing the new **Beem Energy** device. Domoticz keeps the old meter (history, total counter, idx), moves it to the plugin, and deletes the new device. Check that *Energy read* is still **Computed** afterwards.

  Do not use Replace from the new device: Domoticz would then delete the old meter **with its history** (`CSQLHelper::TransferDevice` keeps `idx` and deletes `newidx`).

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Contributing

Contributions are welcome! Please read our [Contribution Guidelines](CONTRIBUTING.md) for details on how to contribute.

---

## 📅 Changelog

See the [Changelog](CHANGELOG.md) for a list of changes and releases.

**Latest Release**: [v1.2.0](https://github.com/fratton/BeemEnergy/releases/tag/v1.2.0) - Bug fixes, token caching, improved error handling
