"""Extensible, conservative printer compatibility registry.

Profiles describe protocol families, not guaranteed board-level compatibility.
No profile enables motion, heaters, fans, or firmware flashing.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Iterable


@dataclass(frozen=True)
class PrinterProfile:
    id: str
    vendor: str
    family: str
    protocol: str
    notes: str
    detection: str = "manual"
    capabilities: tuple[str, ...] = ("status_read", "file_transfer_optional")

    def to_dict(self) -> dict:
        data = asdict(self)
        data["capabilities"] = list(self.capabilities)
        return data


BUILTIN_PROFILES: tuple[PrinterProfile, ...] = (
    PrinterProfile("generic-marlin", "Generic", "Marlin-compatible", "marlin_serial",
                   "G-code serial family; exact board and firmware configuration still required."),
    PrinterProfile("generic-klipper", "Generic", "Klipper", "moonraker_http",
                   "Klipper host accessed through Moonraker HTTP/WebSocket API.", "network"),
    PrinterProfile("generic-reprapfirmware", "Generic", "RepRapFirmware", "rrf_http",
                   "Duet/RepRapFirmware HTTP status API.", "network"),
    PrinterProfile("prusa-mk", "Prusa Research", "Original Prusa i3 family", "marlin_serial",
                   "Select exact model and firmware version before generating machine G-code."),
    PrinterProfile("creality-ender", "Creality", "Ender family", "marlin_serial",
                   "Many revisions exist; identify the exact board and screen."),
    PrinterProfile("creality-cr", "Creality", "CR family", "marlin_serial",
                   "Many revisions exist; identify the exact board and screen."),
    PrinterProfile("bambu-lab", "Bambu Lab", "Bambu printer family", "vendor_network",
                   "Vendor-specific networking and authentication; not generic Marlin."),
    PrinterProfile("ultimaker", "Ultimaker", "S-series / 2+ family", "vendor_or_marlin",
                   "Model and firmware determine the available interface."),
    PrinterProfile("anycubic", "Anycubic", "FDM family", "varies",
                   "Different product lines use different boards and firmware."),
    PrinterProfile("artillery", "Artillery", "Sidewinder / Genius family", "marlin_serial",
                   "Board and display revisions vary by model."),
    PrinterProfile("elegoo", "Elegoo", "Neptune FDM family", "varies",
                   "Confirm exact model and firmware before enabling controls."),
)


def list_profiles(query: str = "") -> list[PrinterProfile]:
    """Return profiles matching a case-insensitive vendor/family/protocol query."""
    q = query.strip().casefold()
    if not q:
        return list(BUILTIN_PROFILES)
    return [p for p in BUILTIN_PROFILES
            if q in " ".join((p.id, p.vendor, p.family, p.protocol, p.notes)).casefold()]


def get_profile(profile_id: str) -> PrinterProfile | None:
    return next((p for p in BUILTIN_PROFILES if p.id == profile_id), None)


def supported_protocols() -> tuple[str, ...]:
    return tuple(sorted({p.protocol for p in BUILTIN_PROFILES}))
