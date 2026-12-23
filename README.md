# NovaPrint 3D Ultimate – Windows 11

NovaPrint ist eine Desktop-Software-Basis für einen 3D-Drucker. Diese Ausgabe enthält:
- Dashboard im dunklen Design
- 3D-Dateiauswahl und optionale PrusaSlicer-CLI-Anbindung
- Druckprofile mit Lüfter- und Temperaturfeldern
- USB-/SD-/Laufwerksbrowser
- schreibgeschützte Hardware-Inventur (serielle Ports, USB-Kennungen soweit vom Treiber gemeldet, Laufwerke)
- Komponenten-Checkliste zur manuellen Identifikation
- Firmware-Datei-Prüfsumme (SHA-256), aber absichtlich kein Flashen

## Installation
1. Python 3.11+ installieren.
2. Repository klonen oder ZIP herunterladen.
3. Im Projektordner PowerShell öffnen und ausführen:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## Slicer
PrusaSlicer separat installieren und in NovaPrint den Pfad zur CLI-Datei wählen.
Für echtes Slicing muss ein passendes Drucker-/Materialprofil in PrusaSlicer ausgewählt sein.
NovaPrint kann ohne dieses Profil keinen sicheren oder korrekten G-Code für unbekannte Hardware garantieren.

## Hardware-Erkennung: Grenzen
Der Hardware-Scan ist absichtlich nur lesend. Er kann serielle Schnittstellen, gemeldete USB-VID/PID-Kennungen und verfügbare Laufwerke auflisten. Er kann NICHT zuverlässig erkennen:
- welcher Thermistor am Hotend/Heizbett angeschlossen ist,
- welcher Lüfter welcher Lüfterausgang ist,
- Motorstrom, Motortyp oder mechanische Achsrichtung,
- Endstop-Verdrahtung oder Druckraum,
- ob ein USB-Gerät wirklich das Drucker-Mainboard ist.

Diese Informationen hängen von Mainboard, Firmware, Verkabelung und Sensoren ab.

## Firmware
Im Ordner `firmware/` liegt eine Integrations-Checkliste, keine flashbare Firmware.
Eine echte Firmware muss für das exakte Mainboard und dessen Revision gebaut werden.
Bitte niemals eine zufällige `.bin`-/`.hex`-Datei aufspielen.

## Sicherheit
- Keine Heizungs-, Motor-, Lüfter- oder Druckbefehle werden an Hardware gesendet.
- Firmware-Flashen ist deaktiviert.
- Keine automatische Formatierung oder Löschung von USB-/SD-Medien.
- Druckstart bleibt deaktiviert, bis eine konkrete Hardware-Konfiguration geprüft und freigegeben wurde.

## Status
Dies ist ein Entwicklungsstand. Python-Syntax und Kern-Unit-Tests wurden lokal geprüft. Die Windows-GUI und ein echter Drucker wurden noch nicht auf Hardware getestet.


## Neuer Kompatibilitäts-Unterbau (Entwicklungsstand)

- `novaprint/compatibility.py`: durchsuchbare, erweiterbare Startdatenbank für Firmware- und Druckerfamilien.
- `novaprint/protocols.py`: ausschließlich lesende HTTP-Erkennung für Moonraker/Klipper und RepRapFirmware.
- `profiles/printer-families.json`: maschinenlesbarer Startkatalog.
- `docs/COMPATIBILITY.md`: Architektur, Grenzen und nächste Integrationsschritte.
- `tests/test_compatibility.py`: Tests für Registry und fehlertolerante Erkennung.

Die neue Erkennung sendet nur HTTP-GET-Anfragen. Marlin-/serielle Drucker werden noch nicht automatisch abgefragt. Die Datenbankeinträge sind Familien-Hinweise und keine geprüften Maschinenprofile. Die neuen Tests wurden in diesem Commit noch nicht auf Windows ausgeführt.


### Kompatibilitätsausbau

Die Registry umfasst jetzt weitere Familien (Prusa MINI/MK3/MK4/XL, Creality Ender-3/Ender-5/CR, Bambu Lab, Ultimaker, Anycubic, Artillery, Elegoo, Sovol, QIDI, Flashforge und Voron). Zusätzlich gibt es ausschließlich lesende Netzwerk-Probes für Moonraker, RepRapFirmware und OctoPrint. Der optionale OctoPrint-API-Schlüssel wird nur während des Prüfvorgangs verwendet und nicht in den Einstellungen gespeichert.

Die Einträge sind keine bestätigten Geräteprofile. Exakte Platinen-, Display-, Firmware- und Materialprofile müssen weiterhin separat validiert werden.


## Systeme- und Firmware-Katalog

Der Tab **Systeme & Firmware** unterscheidet Firmware (Marlin, Klipper, RepRapFirmware,
Smoothieware), Host-Systeme (OctoPrint, PrusaLink), Web-Oberflächen (Mainsail,
Fluidd, Duet Web Control) und Slicer (PrusaSlicer, Cura, Bambu Studio-Ökosystem).
Die Einträge sind eine Orientierung und keine Aussage, dass jedes System mit jedem
Drucker funktioniert. Installation, Firmware-Build und Flashen werden nicht automatisch
ausgeführt. Vor jedem Firmwarewechsel müssen Controller-Modell, Revision, MCU,
Display, Sensoren und die offizielle Build-Konfiguration eindeutig feststehen.
