"""Extensible, conservative printer compatibility registry.

Entries are discovery hints, not validated machine profiles. A family name
never proves mainboard, display, thermistor, motor, or pin compatibility.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class PrinterProfile:
    id: str
    vendor: str
    family: str
    protocol: str
    notes: str
    detection: str = "manual"
    validation: str = "exact_model_and_revision_required"
    capabilities: tuple[str, ...] = ("status_read",)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["capabilities"] = list(self.capabilities)
        return data


BUILTIN_PROFILES: tuple[PrinterProfile, ...] = (
    PrinterProfile("generic-marlin", "Generic", "Marlin-compatible", "marlin_serial",
                   "Serial G-code family; exact board, firmware and machine profile required."),
    PrinterProfile("generic-klipper", "Generic", "Klipper", "moonraker_http",
                   "Klipper host accessed through Moonraker API.", "network", "host_api_probe"),
    PrinterProfile("generic-reprapfirmware", "Generic", "RepRapFirmware", "rrf_http",
                   "Duet/RepRapFirmware HTTP status API.", "network", "host_api_probe"),
    PrinterProfile("generic-octoprint", "Generic", "OctoPrint-managed printer", "octoprint_http",
                   "OctoPrint server API; printer firmware remains separately identified.", "network", "host_api_probe"),
    PrinterProfile("prusa-mini", "Prusa Research", "MINI / MINI+", "varies",
                   "Use the official profile for the exact hardware and firmware revision."),
    PrinterProfile("prusa-mk3", "Prusa Research", "MK3 / MK3S / MK3S+", "marlin_serial",
                   "Model suffix and board revision matter; validate the official profile."),
    PrinterProfile("prusa-mk4", "Prusa Research", "MK4 family", "varies",
                   "Do not assume classic Marlin serial behavior; verify exact model support."),
    PrinterProfile("prusa-xl", "Prusa Research", "XL family", "varies",
                   "Multi-tool configuration; use exact official machine profile."),
    PrinterProfile("creality-ender3", "Creality", "Ender-3 family", "varies",
                   "Many board, display and firmware revisions; exact revision required."),
    PrinterProfile("creality-ender5", "Creality", "Ender-5 family", "varies",
                   "Many board and firmware revisions; exact model required."),
    PrinterProfile("creality-cr", "Creality", "CR family", "varies",
                   "Exact model, board and display revision required."),
    PrinterProfile("bambu-lab", "Bambu Lab", "A / P / X series", "vendor_network",
                   "Vendor-specific networking, authentication and protocols; adapter not implemented."),
    PrinterProfile("ultimaker-s", "Ultimaker", "S-series", "vendor_or_octoprint",
                   "Check exact model and supported host interface."),
    PrinterProfile("anycubic-kobra", "Anycubic", "Kobra family", "varies",
                   "Product generations differ; identify exact model and board."),
    PrinterProfile("anycubic-vyper", "Anycubic", "Vyper", "varies",
                   "Confirm board and firmware build before choosing a profile."),
    PrinterProfile("artillery-sidewinder", "Artillery", "Sidewinder family", "varies",
                   "Board/display revisions differ between generations."),
    PrinterProfile("artillery-genius", "Artillery", "Genius family", "varies",
                   "Board/display revisions differ between generations."),
    PrinterProfile("elegoo-neptune", "Elegoo", "Neptune FDM family", "varies",
                   "Neptune generations use different electronics and firmware."),
    PrinterProfile("sovol-sv", "Sovol", "SV-series", "varies",
                   "Exact SV model and board revision required."),
    PrinterProfile("qidi-x", "QIDI", "X-series", "vendor_network",
                   "Model-specific host interface; adapter not implemented."),
    PrinterProfile("flashforge-adventurer", "Flashforge", "Adventurer family", "vendor_network",
                   "Vendor-specific interface; adapter not implemented."),
    PrinterProfile("voron-klipper", "Community", "Voron designs", "moonraker_http",
                   "Build-specific Klipper configuration; verify printer.cfg and hardware."),
)


def list_profiles(query: str = "") -> list[PrinterProfile]:
    """Return profiles matching a case-insensitive query."""
    q = query.strip().casefold()
    if not q:
        return list(BUILTIN_PROFILES)
    return [p for p in BUILTIN_PROFILES
            if q in " ".join((p.id, p.vendor, p.family, p.protocol, p.notes)).casefold()]


def get_profile(profile_id: str) -> PrinterProfile | None:
    return next((p for p in BUILTIN_PROFILES if p.id == profile_id), None)


def supported_protocols() -> tuple[str, ...]:
    return tuple(sorted({p.protocol for p in BUILTIN_PROFILES}))
