# BeemEnergy

[![GitHub release (latest by date)](https://img.shields.io/github/v/release/fratton/BeemEnergy?style=flat-square)](https://github.com/fratton/BeemEnergy/releases)
[![GitHub last commit](https://img.shields.io/github/last-commit/fratton/BeemEnergy?style=flat-square)](https://github.com/fratton/BeemEnergy/commits/main)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Beem Energy Plugin for Domoticz home automation.

Display Beem solar panel power from undocumented cloud API.

---

## 📥 Installation

1. Navigate to your Domoticz plugins directory:
   ```bash
   cd ~/domoticz/plugins
   ```
2. Clone this repository:
   ```bash
   git clone https://github.com/fratton/BeemEnergy.git
   ```
3. Restart Domoticz.

---

## ⚙️ Configuration

1. In Domoticz, go to **Hardware** and add the **Beem Energy** plugin.
2. Configure the following parameters:
   - **Email Beem**: Your Beem Energy account email.
   - **Password Beem**: Your Beem Energy account password.
   - **Interval (sec)**: Polling interval in seconds (default: 60).

3. The plugin will automatically create a **Usage** device to display the solar power.

---

## 📜 License

This project is licensed under the **MIT License** – see the [LICENSE](LICENSE) file for details.

---

## 🤝 Contributing

Contributions are welcome! Please read our [Contribution Guidelines](CONTRIBUTING.md) for details on how to contribute.

---

## 📝 Changelog

See the [Changelog](CHANGELOG.md) for a list of changes and releases.
