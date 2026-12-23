import os
import string
from pathlib import Path

def scan_serial_ports():
    """Read-only enumeration. No serial port is opened and no commands are sent."""
    try:
        from serial.tools import list_ports
        found = []
        for port in list_ports.comports():
            found.append({
                "device": port.device,
                "description": port.description or "Unbekannt",
                "manufacturer": port.manufacturer or "Nicht gemeldet",
                "vid": f"{port.vid:04X}" if port.vid is not None else "—",
                "pid": f"{port.pid:04X}" if port.pid is not None else "—",
                "serial": port.serial_number or "—",
            })
        return found
    except Exception as exc:
        return [{"device": "Scanfehler", "description": str(exc),
                 "manufacturer": "—", "vid": "—", "pid": "—", "serial": "—"}]

def scan_drives():
    """List visible drive roots; does not write to or format media."""
    if os.name == "nt":
        return [f"{letter}:\\" for letter in string.ascii_uppercase
                if Path(f"{letter}:\\").exists()]
    return [str(Path.home()), "/media", "/mnt"]
