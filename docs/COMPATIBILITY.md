# Compatibility and protocol adapters

## Current read-only network discovery

NovaPrint can probe three local host APIs using HTTP GET only:

- **Moonraker / Klipper**: `GET /printer/info`
- **RepRapFirmware**: `GET /rr_status?type=2`
- **OctoPrint**: `GET /api/version` (optional API key supplied in memory)

OctoPrint documents the printer state API separately from control endpoints; NovaPrint currently only probes the version endpoint. An API key, if supplied in the UI, is not saved to settings. See the [OctoPrint API documentation](https://docs.octoprint.org/en/main/api/).

Moonraker's printer information endpoint is documented in its [printer administration API](https://moonraker.readthedocs.io/en/stable/external_api/printer/).

## Printer family catalogue

The starter catalogue includes common families from Prusa, Creality, Bambu Lab,
Ultimaker, Anycubic, Artillery, Elegoo, Sovol, QIDI, Flashforge and Voron.
These are search/profile placeholders, not validated model configurations.
Vendor-specific adapters are not implemented just because a family is listed.

## Important boundaries

- A network API identifies a host software interface, not the exact printer board.
- Serial Marlin detection is still manual; no identification command is sent.
- No heater, fan, motor, homing, print, upload, delete, or firmware-write operation is performed.
- Bambu/QIDI/Flashforge integrations require model-specific protocol and authentication research.
- Never choose thermistor, motor-current, pin, display, or firmware settings from a family name alone.
