"""Catalog of 3D-printer firmware and host-side control systems.

Catalog entries describe ecosystem roles, not universal hardware compatibility.
NovaPrint only inventories these systems; it does not install or flash them.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PrinterSystem:
    id: str
    name: str
    kind: str
    role: str
    interface: str
    notes: str
    integration: str = "catalog_only"

    def display(self) -> str:
        return f"{self.name} [{self.kind}] — {self.role}. {self.notes}"


SYSTEMS: tuple[PrinterSystem, ...] = (
    PrinterSystem("marlin", "Marlin", "Firmware", "Drucker-MCU-Firmware",
                  "USB-Serial / SD", "Sehr verbreitet; Build muss exakt zu Board, Display und Sensoren passen."),
    PrinterSystem("klipper", "Klipper", "Firmware", "MCU-Firmware plus Host-Dienst",
                  "Moonraker HTTP", "Benötigt passende printer.cfg und Host-Konfiguration; nicht universell."),
    PrinterSystem("reprapfirmware", "RepRapFirmware", "Firmware", "Drucker-MCU-Firmware",
                  "HTTP / Duet Web Control", "Board- und Maschinenkonfiguration sind spezifisch."),
    PrinterSystem("smoothieware", "Smoothieware", "Firmware", "Drucker-MCU-Firmware",
                  "USB-Serial / SD", "Nur für unterstützte Controller und passende Konfiguration."),
    PrinterSystem("grbl", "grblHAL / grbl", "Firmware", "Bewegungscontroller-Firmware",
                  "USB-Serial / Netzwerk je nach Build", "Nicht automatisch ein vollständiges FDM-Drucker-System."),
    PrinterSystem("prusalink", "PrusaLink", "Host-System", "Lokale Druckerverwaltung",
                  "HTTP API", "Unterstützung hängt vom konkreten Prusa-Modell und API-Stand ab."),
    PrinterSystem("octoprint", "OctoPrint", "Host-System", "Webbasierte Druckerverwaltung",
                  "HTTP API", "Host-System; die eigentliche Drucker-Firmware bleibt separat."),
    PrinterSystem("mainsail", "Mainsail", "Web-Oberfläche", "Klipper-Bedienoberfläche",
                  "Moonraker", "Frontend; setzt einen passenden Klipper/Moonraker-Host voraus."),
    PrinterSystem("fluidd", "Fluidd", "Web-Oberfläche", "Klipper-Bedienoberfläche",
                  "Moonraker", "Frontend; ersetzt weder Klipper noch die Maschinenkonfiguration."),
    PrinterSystem("duetwebcontrol", "Duet Web Control", "Web-Oberfläche", "RepRapFirmware-Bedienoberfläche",
                  "RepRapFirmware HTTP", "Bedienoberfläche für unterstützte Duet/RRF-Systeme."),
    PrinterSystem("bambu-studio", "Bambu Studio ecosystem", "Host-/Slicer-System",
                  "Slicer und herstellerspezifischer Workflow", "Vendor-specific",
                  "Kein universelles Firmware-Interface; Modell- und Kontoanforderungen beachten."),
    PrinterSystem("prusaslicer", "PrusaSlicer", "Slicer", "G-Code-Erzeugung",
                  "Datei / optional Host-Upload", "Slicer, kein Drucker-Betriebssystem oder Firmware."),
    PrinterSystem("ultimaker-cura", "UltiMaker Cura", "Slicer", "G-Code-Erzeugung",
                  "Datei / optionale Integrationen", "Slicer; Maschinenprofile müssen zum Drucker passen."),
)


def list_systems(query: str = "") -> list[PrinterSystem]:
    q = query.strip().casefold()
    if not q:
        return list(SYSTEMS)
    return [item for item in SYSTEMS
            if q in " ".join((item.id, item.name, item.kind, item.role,
                              item.interface, item.notes)).casefold()]


def get_system(system_id: str) -> PrinterSystem | None:
    return next((item for item in SYSTEMS if item.id == system_id), None)


CONFIG_HINTS = {
    "klipper": ("printer.cfg", ("[mcu]", "[printer]", "[stepper_x]", "[extruder]")),
    "marlin": ("Configuration.h", ("MOTHERBOARD", "TEMP_SENSOR_0", "DEFAULT_AXIS_STEPS_PER_UNIT")),
    "reprapfirmware": ("config.g", ("M584", "M92", "M305")),
    "smoothieware": ("config.txt", ("alpha_steps_per_mm", "beta_steps_per_mm", "gamma_steps_per_mm")),
    "octoprint": ("config.yaml", ("serial:", "server:")),
}


def inspect_config_file(system_id: str, file_path: str) -> list[tuple[str, bool]]:
    """Perform a lightweight, read-only text check; this is not a firmware validator."""
    from pathlib import Path

    if system_id not in CONFIG_HINTS:
        return [("Für dieses System ist noch keine automatische Textprüfung hinterlegt.", False)]
    expected_name, markers = CONFIG_HINTS[system_id]
    path = Path(file_path)
    if not path.is_file():
        return [(f"Datei nicht gefunden: {path.name}", False)]
    if path.stat().st_size > 2_000_000:
        return [("Datei ist größer als 2 MB; Prüfung aus Sicherheitsgründen abgebrochen.", False)]
    try:
        content = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return [(f"Datei konnte nicht gelesen werden: {type(exc).__name__}", False)]
    results = [(f"Dateiname entspricht Hinweis ({expected_name})", path.name.lower() == expected_name.lower())]
    for marker in markers:
        results.append((f"Eintrag vorhanden: {marker}", marker.casefold() in content.casefold()))
    results.append(("Hinweis: reine Text-/Schlüsselwortprüfung, keine Kompatibilitäts- oder Sicherheitsfreigabe.", False))
    return results
