# Contributing to BeemEnergy Domoticz Plugin

Thank you for your interest in contributing to the **BeemEnergy Domoticz Plugin**! 
This document provides guidelines to help you contribute effectively.

---

## 📌 Code of Conduct

By participating in this project, you agree to abide by the [Code of Conduct](CODE_OF_CONDUCT.md) (if available).

---

## 🚀 How to Contribute

### Reporting Bugs

If you find a bug, please open an issue on GitHub with the following details:

- **Domoticz version** (e.g., `2023.1`)
- **Python version** (e.g., `Python 3.9`)
- **Plugin version** (e.g., `1.2.0`)
- **Steps to reproduce** the issue
- **Error logs** (from Domoticz logs)
- **Expected behavior** vs. **Actual behavior**

### Suggesting Enhancements

If you have an idea for a new feature or improvement, feel free to open an issue with:

- A clear **description** of the feature
- The **use case** (why is this feature needed?)
- Any **examples** or mockups (if applicable)

### Pull Requests

We welcome pull requests! Here’s how to submit one:

1. **Fork** the repository on GitHub.
2. **Clone** your fork locally:
   ```bash
   git clone https://github.com/your-username/BeemEnergy.git
   cd BeemEnergy
   ```
3. **Create a new branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. **Install dependencies** (optional, for testing):
   ```bash
   pip install -r requirements.txt
   ```
5. **Make your changes** and ensure they follow the [coding guidelines](#-coding-guidelines).
6. **Test your changes** (if applicable).
7. **Commit your changes** with a clear and descriptive message:
   ```bash
   git commit -m "feat: add new feature X"
   ```
   Follow [Conventional Commits](https://www.conventionalcommits.org/) for commit messages:
   - `feat:` for new features
   - `fix:` for bug fixes
   - `docs:` for documentation changes
   - `refactor:` for code refactoring
   - `chore:` for maintenance tasks

8. **Push** your branch to GitHub:
   ```bash
   git push origin feature/your-feature-name
   ```
9. **Open a Pull Request** on the original repository (`fratton/BeemEnergy`).
   - Provide a **clear title** and **description** of your changes.
   - Reference any related issues (e.g., `Closes #123`).

---

## 🛠️ Coding Guidelines

### Python Style

- Follow **[PEP 8](https://peps.python.org/pep-0008/)** for Python code.
- Use **4 spaces** for indentation (no tabs).
- Keep lines under **100 characters** (soft limit).
- Use **descriptive variable names** (e.g., `token_expiry` instead of `te`).
- Use **type hints** (Python 3.6+) for better code clarity:
  ```python
  def getToken(self) -> bool:
      ...
  ```

### Comments and Documentation

- Write **comments in English**.
- Use **docstrings** for functions and classes:
  ```python
  def getInstantPower(self) -> int | None:
      """
      Retrieve instantaneous power from the Beem Energy API.
      Returns power in watts or None in case of error.
      """
      ...
  ```
- Keep comments **concise and meaningful**.

### Error Handling

- Use **specific exceptions** (e.g., `requests.exceptions.HTTPError`) instead of catching all exceptions.
- Log errors with **enough context** for debugging:
  ```python
  Domoticz.Error(f"HTTP error while retrieving token: {e}")
  ```

### Testing

- If adding new functionality, **include tests** (if possible).
- Use `unittest.mock` to mock external API calls.
- Example test structure:
  ```python
  from unittest.mock import patch
  import unittest

  class TestBeemEnergyPlugin(unittest.TestCase):
      @patch("requests.Session.post")
      def test_getToken_success(self, mock_post):
          mock_post.return_value.json.return_value = {"accessToken": "test_token"}
          mock_post.return_value.raise_for_status.return_value = None
          plugin = BasePlugin()
          plugin.email = "test@example.com"
          plugin.password = "password"
          plugin.session = requests.Session()
          self.assertTrue(plugin.getToken())
  ```

---

## 📂 Project Structure

```
BeemEnergy/
├── plugin.py           # Main plugin file
├── README.md           # Plugin documentation
├── CHANGELOG.md        # Release history
├── CONTRIBUTING.md     # Contribution guidelines (this file)
├── requirements.txt    # Python dependencies
└── LICENSE             # License file
```

---

## 🔧 Development Setup

1. **Install Domoticz** (for testing):
   Follow the [Domoticz installation guide](https://www.domoticz.com/wiki/Installing_and_running_Domoticz_on_a_Raspberry_Pi).

2. **Install the plugin for testing**:
   - Clone this repository into your Domoticz `plugins` directory:
     ```bash
     cd ~/domoticz/plugins
     git clone https://github.com/fratton/BeemEnergy.git
     ```
   - Restart Domoticz.

3. **Enable debug logging** (optional):
   - Edit `plugin.py` and add `Domoticz.Debug()` statements where needed.
   - Check Domoticz logs for output.

---

## 📜 License

By contributing to this project, you agree that your contributions will be licensed under the **MIT License** (same as the project).

---

## 🙏 Acknowledgments

Thank you for contributing! Your help makes this project better for everyone.
