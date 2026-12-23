# NovaPrint compatibility architecture

## Current implementation

- A searchable, extensible starter registry of printer families.
- Read-only HTTP probes for Moonraker (Klipper) and RepRapFirmware.
- Explicit manual identification for serial/G-code printer families such as Marlin.
- No motion, heater, fan, homing, calibration, firmware-write, or media-delete commands.

## Why this is not literally every printer yet

"3D printer" does not imply one universal protocol. Manufacturers ship different
boards, firmware forks, displays, bootloaders, authentication methods, and file
transfer mechanisms. Even a single model family can have multiple mainboard
revisions. A vendor name alone is not enough to safely configure a machine.

## Next integration stages

1. Add tested, read-only status adapters per firmware/API family.
2. Add exact model + board + display + firmware-version profiles.
3. Validate slicing profiles against manufacturer documentation and sample G-code.
4. Add optional control adapters only after explicit user selection and protocol-specific safety checks.
5. Keep firmware flashing as a separate, opt-in workflow requiring exact board identification and a verified firmware image.

## References

- Klipper API server: https://www.klipper3d.org/API_Server.html
- Moonraker external API: https://moonraker.readthedocs.io/en/latest/external_api/introduction/
- Moonraker printer API: https://moonraker.readthedocs.io/en/latest/external_api/printer/

The current network probes use HTTP GET only and do not authenticate. They are
for discovery on a trusted local network, not remote internet exposure.
