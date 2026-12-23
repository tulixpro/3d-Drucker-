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
