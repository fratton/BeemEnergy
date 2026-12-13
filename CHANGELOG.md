# Changelog

All notable changes to this project will be documented in this file.

## [1.3.0] - 2026-12-13
### Added
- Second device **counter** (kWh meter, `EnergyMeterMode: Computed`, Unit 2): receives the same power as the Usage device and lets Domoticz compute daily/total kWh.
- `updateDevices` now feeds every existing plugin device, so a missing one does not block the others.

### Removed
- The **Active hours** parameter (Mode4): the API is now polled all day.

### Fixed
- Restored the `HEARTBEAT` constant lost during the PR #3 merge, which crashed `onStart` with `NameError: name 'HEARTBEAT' is not defined`.

## [1.2.0] - 2026-07-28
### Fixed
- Fixed `AttributeError: 'Domoticz.Device' object has no attribute 'TypeName'` by using device `Name` instead.
- Fixed `unsupported operand type(s) for +: 'datetime.datetime' and 'int'` by using `timedelta` for datetime arithmetic.
- Fixed `Hardware/Unit combination already exists` error by preventing device recreation if it already exists.

### Changed
- Translated all comments and log messages to English for consistency.
- Improved error handling for API requests (HTTP errors, connection errors, timeouts).
- Optimized token management with caching and expiry checks.
- Used `requests.Session` for persistent HTTP connections.

### Added
- Token expiry management to avoid unnecessary login requests.
- Detailed error logging for debugging.

## [1.1.0] - 2026-07-28
### Added
- Token caching to reduce API calls.
- Robust error handling for HTTP requests.
- Session management for HTTP requests.

## [1.0.0] - Initial Release
### Added
- Initial version of the Beem Energy plugin for Domoticz.
- Basic functionality to retrieve instantaneous power from Beem Energy API.
