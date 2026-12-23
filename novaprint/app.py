import json
import subprocess
import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QListWidget, QTabWidget, QFormLayout, QLineEdit, QDoubleSpinBox,
    QSpinBox, QFileDialog, QMessageBox, QGroupBox, QTextEdit, QComboBox,
    QTableWidget, QTableWidgetItem, QListWidgetItem
)
from .core import save_profile, sha256_file
from .hardware import scan_serial_ports, scan_drives
from .compatibility import list_profiles
from .platforms import list_systems, get_system, inspect_config_file
from .protocols import probe_network_printer

APP_DIR = Path.home() / "Documents" / "NovaPrint3D"
PROFILE_DIR = APP_DIR / "profiles"
CONFIG_FILE = APP_DIR / "settings.json"
APP_DIR.mkdir(parents=True, exist_ok=True)
PROFILE_DIR.mkdir(parents=True, exist_ok=True)


def read_config():
    try:
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"slicer_path": ""}


def write_config(data):
    CONFIG_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


class NovaPrintWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NovaPrint 3D | Ultimate Studio")
        self.resize(1240, 820)
        self.config = read_config()
        self.model_path = ""
        self.current_media_path = None
        self.setStyleSheet("""
            QMainWindow, QWidget { background:#101722; color:#e8eef7; font-size:13px; }
            QTabWidget::pane { border:1px solid #29384a; border-radius:8px; }
            QTabBar::tab { background:#1b2838; padding:12px 18px; margin:3px; border-radius:6px; }
            QTabBar::tab:selected { background:#087e9b; }
            QPushButton { background:#087e9b; color:white; border:0; padding:10px 14px; border-radius:6px; }
            QPushButton:hover { background:#109bb8; }
            QLineEdit,QComboBox,QSpinBox,QDoubleSpinBox,QListWidget,QTextEdit,QTableWidget {
                background:#182434; border:1px solid #34465b; border-radius:5px; padding:6px; color:#edf4ff;
            }
            QGroupBox { border:1px solid #34465b; border-radius:8px; margin-top:12px; padding:12px; font-weight:bold; }
            QGroupBox::title { subcontrol-origin:margin; left:10px; padding:0 5px; }
        """)
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self.make_dashboard()
        self.make_slicer()
        self.make_profiles()
        self.make_media()
        self.make_hardware()
        self.make_compatibility()
        self.make_systems()
        self.make_firmware()
        self.statusBar().showMessage(
            "Sicherheitsmodus • Hardware-Scan nur lesend • Druckstart deaktiviert"
        )

    def make_dashboard(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        title = QLabel("NOVAPRINT 3D  /  ULTIMATE CONTROL CENTER")
        title.setStyleSheet("font-size:25px;font-weight:700;color:#66d9ef;")
        layout.addWidget(title)
        state = QLabel("● SOFTWARE BEREIT     ● DRUCKER NICHT KONFIGURIERT")
        state.setStyleSheet(
            "font-size:16px;padding:18px;background:#1b2838;border-radius:8px;"
        )
        layout.addWidget(state)
        cards = QHBoxLayout()
        for heading, value in [
            ("DÜSE", "-- °C"), ("DRUCKBETT", "-- °C"),
            ("BAUTEILLÜFTER", "-- %"), ("DRUCKFORTSCHRITT", "-- %"),
            ("VERBINDUNG", "OFFLINE")
        ]:
            box = QGroupBox(heading)
            v = QVBoxLayout(box)
            lab = QLabel(value)
            lab.setStyleSheet("font-size:21px;color:#66d9ef;")
            v.addWidget(lab)
            cards.addWidget(box)
        layout.addLayout(cards)
        warning = QLabel(
            "Sicherheitsmodus aktiv: Keine Motoren, Heizungen oder Lüfter werden "
            "angesteuert. Erst Mainboard und Firmware identifizieren."
        )
        warning.setWordWrap(True)
        warning.setStyleSheet(
            "padding:16px;background:#3a2b18;border:1px solid #8a642c;border-radius:8px;"
        )
        layout.addWidget(warning)
        layout.addStretch()
        self.tabs.addTab(page, "Dashboard")

    def make_slicer(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("3D-SLICER • STL / 3MF / OBJ"))
        row = QHBoxLayout()
        self.model_label = QLabel("Kein Modell gewählt")
        choose = QPushButton("Modell öffnen")
        choose.clicked.connect(self.choose_model)
        row.addWidget(self.model_label, 1)
        row.addWidget(choose)
        layout.addLayout(row)
        group = QGroupBox("PrusaSlicer CLI")
        form = QFormLayout(group)
        self.slicer_path = QLineEdit(self.config.get("slicer_path", ""))
        browse = QPushButton("Programmdatei wählen")
        browse.clicked.connect(self.choose_slicer)
        pathrow = QHBoxLayout()
        pathrow.addWidget(self.slicer_path, 1)
        pathrow.addWidget(browse)
        form.addRow("CLI-Pfad", pathrow)
        layout.addWidget(group)
        self.slicer_log = QTextEdit()
        self.slicer_log.setReadOnly(True)
        layout.addWidget(self.slicer_log, 1)
        run = QPushButton("Slicing starten")
        run.clicked.connect(self.run_slicer)
        layout.addWidget(run)
        note = QLabel(
            "Für korrekten G-Code ist ein exakt passendes Drucker- und Materialprofil "
            "in PrusaSlicer erforderlich."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        self.tabs.addTab(page, "3D-Slicer")

    def choose_model(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "3D-Modell öffnen", "", "3D-Modelle (*.stl *.3mf *.obj)"
        )
        if path:
            self.model_path = path
            self.model_label.setText(Path(path).name)

    def choose_slicer(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "PrusaSlicer CLI wählen", "", "Programme (*.exe)"
        )
        if path:
            self.slicer_path.setText(path)
            self.config["slicer_path"] = path
            write_config(self.config)

    def run_slicer(self):
        exe = self.slicer_path.text().strip()
        if not exe or not Path(exe).is_file():
            QMessageBox.warning(self, "Slicer fehlt", "Bitte die PrusaSlicer-CLI auswählen.")
            return
        if not self.model_path or not Path(self.model_path).is_file():
            QMessageBox.warning(self, "Modell fehlt", "Bitte zuerst ein 3D-Modell öffnen.")
            return
        output = str(Path(self.model_path).with_suffix(".gcode"))
        try:
            result = subprocess.run(
                [exe, "--export-gcode", "--output", output, self.model_path],
                capture_output=True, text=True, timeout=600, check=False
            )
            self.slicer_log.append(result.stdout or "")
            if result.returncode == 0 and Path(output).is_file():
                self.slicer_log.append("G-Code erstellt: " + output)
                QMessageBox.information(
                    self, "Slicing fertig",
                    "Datei erstellt. Vor dem Drucken muss das Druckerprofil geprüft werden."
                )
            else:
                self.slicer_log.append(result.stderr or "Slicer-Fehler ohne Detailmeldung.")
                QMessageBox.warning(self, "Slicing fehlgeschlagen", "Details stehen im Protokoll.")
        except Exception as exc:
            QMessageBox.critical(self, "Slicer-Fehler", str(exc))

    def make_profiles(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        self.profile_name = QLineEdit("Mein Profil")
        self.layer = QDoubleSpinBox()
        self.layer.setRange(.05, .8)
        self.layer.setSingleStep(.01)
        self.layer.setValue(.2)
        self.nozzle = QSpinBox()
        self.nozzle.setRange(0, 350)
        self.nozzle.setValue(0)
        self.bed = QSpinBox()
        self.bed.setRange(0, 150)
        self.bed.setValue(0)
        self.speed = QSpinBox()
        self.speed.setRange(1, 500)
        self.speed.setValue(40)
        self.infill = QSpinBox()
        self.infill.setRange(0, 100)
        self.infill.setValue(20)
        self.partfan = QSpinBox()
        self.partfan.setRange(0, 100)
        self.partfan.setValue(100)
        self.hotendfan = QSpinBox()
        self.hotendfan.setRange(0, 100)
        self.hotendfan.setValue(100)
        self.electronicsfan = QSpinBox()
        self.electronicsfan.setRange(0, 100)
        self.electronicsfan.setValue(50)
        self.filament = QDoubleSpinBox()
        self.filament.setRange(1, 3)
        self.filament.setSingleStep(.01)
        self.filament.setValue(1.75)
        form = QFormLayout()
        fields = [
            ("Profilname", self.profile_name), ("Schichthöhe (mm)", self.layer),
            ("Düsen-Zielwert (°C)", self.nozzle), ("Bett-Zielwert (°C)", self.bed),
            ("Geschwindigkeit (mm/s)", self.speed), ("Füllung (%)", self.infill),
            ("Bauteillüfter-Profilwert (%)", self.partfan),
            ("Hotend-Lüfter-Profilwert (%)", self.hotendfan),
            ("Elektroniklüfter-Profilwert (%)", self.electronicsfan),
            ("Filamentdurchmesser (mm)", self.filament)
        ]
        for label, widget in fields:
            form.addRow(label, widget)
        group = QGroupBox("Druckprofil")
        group.setLayout(form)
        layout.addWidget(group)
        save = QPushButton("Profil speichern")
        save.clicked.connect(self.save_profile)
        layout.addWidget(save)
        self.profiles = QListWidget()
        layout.addWidget(self.profiles, 1)
        self.refresh_profiles()
        note = QLabel(
            "Lüfter- und Temperaturwerte werden nur als Profil gespeichert. "
            "Sie steuern die Hardware nicht direkt."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        self.tabs.addTab(page, "Druckprofile")

    def save_profile(self):
        data = {
            "name": self.profile_name.text().strip(),
            "layer_height_mm": self.layer.value(),
            "nozzle_temp_c": self.nozzle.value(),
            "bed_temp_c": self.bed.value(),
            "print_speed_mm_s": self.speed.value(),
            "infill_percent": self.infill.value(),
            "fan_percent": self.partfan.value(),
            "hotend_fan_percent": self.hotendfan.value(),
            "electronics_fan_percent": self.electronicsfan.value(),
            "filament_diameter_mm": self.filament.value()
        }
        safe = "".join(
            c for c in data["name"] if c.isalnum() or c in "-_ "
        ).strip().replace(" ", "_") or "Profil"
        try:
            save_profile(PROFILE_DIR / (safe + ".json"), data)
            self.refresh_profiles()
            QMessageBox.information(self, "Profil gespeichert", "Profil wurde lokal gespeichert.")
        except ValueError as exc:
            QMessageBox.warning(self, "Ungültiges Profil", str(exc))

    def refresh_profiles(self):
        if hasattr(self, "profiles"):
            self.profiles.clear()
            for p in sorted(PROFILE_DIR.glob("*.json")):
                self.profiles.addItem(p.name)

    def make_media(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("USB / SD / INTERNE LAUFWERKE • Dateibrowser"))
        row = QHBoxLayout()
        self.drive = QComboBox()
        refresh = QPushButton("Laufwerke aktualisieren")
        refresh.clicked.connect(self.refresh_drives)
        up = QPushButton("Übergeordnet")
        up.clicked.connect(self.parent_folder)
        row.addWidget(self.drive, 1)
        row.addWidget(refresh)
        row.addWidget(up)
        layout.addLayout(row)
        self.media = QListWidget()
        self.media.itemDoubleClicked.connect(self.open_media_item)
        layout.addWidget(self.media, 1)
        self.refresh_drives()
        self.tabs.addTab(page, "USB / SD / Dateien")

    def refresh_drives(self):
        current = self.current_media_path or self.drive.currentText()
        self.drive.blockSignals(True)
        self.drive.clear()
        for item in scan_drives():
            self.drive.addItem(item)
        self.drive.blockSignals(False)
        if current:
            idx = self.drive.findText(current)
            if idx >= 0:
                self.drive.setCurrentIndex(idx)
        self.current_media_path = self.drive.currentText()
        self.load_media()

    def load_media(self):
        if not hasattr(self, "media"):
            return
        self.media.clear()
        base = self.current_media_path or self.drive.currentText()
        if not base:
            return
        try:
            for p in sorted(Path(base).iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
                self.media.addItem(("DIR|" if p.is_dir() else "FILE|") + p.name)
        except Exception as exc:
            self.media.addItem("ERR|" + str(exc))

    def open_media_item(self, item):
        kind, _, name = item.text().partition("|")
        if kind == "ERR":
            return
        path = Path(self.current_media_path or self.drive.currentText()) / name
        if path.is_dir():
            self.current_media_path = str(path)
            self.load_media()
        elif path.suffix.lower() in {".gcode", ".gc", ".g"}:
            QMessageBox.information(
                self, "Druckdatei erkannt",
                f"{path}\nDruckstart bleibt bis zur Hardwarefreigabe deaktiviert."
            )
        else:
            QMessageBox.information(self, "Datei", str(path))

    def parent_folder(self):
        current = Path(self.current_media_path or self.drive.currentText())
        parent = current.parent
        if parent.exists():
            self.current_media_path = str(parent)
            self.load_media()

    def make_hardware(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("HARDWARE-DIAGNOSE • Nur lesende Erkennung"))
        scan = QPushButton("Hardware erneut suchen")
        scan.clicked.connect(self.scan_hardware)
        layout.addWidget(scan)
        self.ports = QTableWidget(0, 6)
        self.ports.setHorizontalHeaderLabels(
            ["Port", "Beschreibung", "Hersteller", "VID", "PID", "Seriennummer"]
        )
        self.ports.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.ports)
        self.parts = QTextEdit()
        self.parts.setReadOnly(True)
        self.parts.setPlainText(
            "KOMPONENTEN-CHECKLISTE – manuell bestätigen:\n"
            "□ Mainboard-Hersteller / Modell / Revision\n□ Firmware (Marlin / Klipper / andere)\n"
            "□ Displaymodell und Anschluss\n□ X/Y/Z-Motoren und Treiber\n□ Endschalter / Sensorless Homing\n"
            "□ Hotend-Thermistor-Typ\n□ Heizbett-Thermistor-Typ\n□ Bauteillüfter-Ausgang\n"
            "□ Hotend-Kühlventilator-Ausgang\n□ Elektroniklüfter-Ausgang\n□ Filamentsensor\n"
            "□ Druckraum X/Y/Z\n□ SD-/USB-Unterstützung"
        )
        layout.addWidget(self.parts)
        self.scan_hardware()
        self.tabs.addTab(page, "Hardware-Diagnose")

    def scan_hardware(self):
        rows = scan_serial_ports()
        self.ports.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, key in enumerate(["device", "description", "manufacturer", "vid", "pid", "serial"]):
                self.ports.setItem(r, c, QTableWidgetItem(str(row[key])))
        if not rows:
            self.ports.setRowCount(1)
            self.ports.setItem(0, 0, QTableWidgetItem("Keine seriellen Ports gefunden"))


    def make_compatibility(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("DRUCKER-KOMPATIBILITÄT • Familienkatalog und sichere Erkennung"))

        search_row = QHBoxLayout()
        self.compat_search = QLineEdit()
        self.compat_search.setPlaceholderText("Hersteller, Modellfamilie oder Firmware suchen …")
        search = QPushButton("Katalog durchsuchen")
        search.clicked.connect(self.search_compatibility)
        search_row.addWidget(self.compat_search, 1)
        search_row.addWidget(search)
        layout.addLayout(search_row)

        self.compat_profiles = QListWidget()
        layout.addWidget(self.compat_profiles, 1)
        self.search_compatibility()

        group = QGroupBox("Netzwerk-Erkennung (nur lesende HTTP-Abfragen)")
        form = QFormLayout(group)
        self.compat_host = QLineEdit("http://")
        self.octoprint_key = QLineEdit()
        self.octoprint_key.setEchoMode(QLineEdit.Password)
        self.octoprint_key.setPlaceholderText("Optionaler OctoPrint-API-Schlüssel (nur temporär)")
        probe = QPushButton("Netzwerk-Drucker prüfen")
        probe.clicked.connect(self.run_compatibility_probe)
        form.addRow("Lokale Drucker-URL", self.compat_host)
        form.addRow("OctoPrint-API-Schlüssel", self.octoprint_key)
        form.addRow(probe)
        layout.addWidget(group)
        self.compat_results = QTextEdit()
        self.compat_results.setReadOnly(True)
        self.compat_results.setPlaceholderText("Erkennungsergebnisse erscheinen hier.")
        layout.addWidget(self.compat_results)
        note = QLabel(
            "Hinweis: Netzwerkprüfung nur im eigenen vertrauenswürdigen lokalen Netzwerk. "
            "Es werden ausschließlich Status-Endpunkte per HTTP GET abgefragt. "
            "Der optionale OctoPrint-Schlüssel wird nicht gespeichert. "
            "Serielle Geräte und Hersteller-Cloud-Protokolle benötigen weitere Adapter."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        self.tabs.addTab(page, "Kompatibilität")

    def search_compatibility(self):
        if not hasattr(self, "compat_profiles"):
            return
        self.compat_profiles.clear()
        for profile in list_profiles(self.compat_search.text()):
            self.compat_profiles.addItem(
                f"{profile.vendor} | {profile.family} | {profile.protocol} — {profile.notes}"
            )

    def run_compatibility_probe(self):
        host = self.compat_host.text().strip()
        if not host.startswith(("http://", "https://")):
            QMessageBox.warning(
                self, "Ungültige Adresse",
                "Bitte eine lokale HTTP- oder HTTPS-Adresse eingeben, z. B. http://drucker.local"
            )
            return
        self.compat_results.clear()
        try:
            for result in probe_network_printer(
                host, octoprint_api_key=self.octoprint_key.text().strip() or None
            ):
                state = "ERKANNT" if result.detected else "nicht erkannt"
                self.compat_results.append(
                    f"{result.protocol}: {state}\\n{result.summary}\\n{result.endpoint}\\n"
                )
        except Exception as exc:
            self.compat_results.setPlainText(f"Erkennung fehlgeschlagen: {exc}")


    def make_systems(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("3D-DRUCKER-SYSTEME • Firmware, Host-Systeme und Slicer"))

        search_row = QHBoxLayout()
        self.system_search = QLineEdit()
        self.system_search.setPlaceholderText("Marlin, Klipper, OctoPrint, Mainsail, Cura …")
        search = QPushButton("Systeme suchen")
        search.clicked.connect(self.search_systems)
        search_row.addWidget(self.system_search, 1)
        search_row.addWidget(search)
        layout.addLayout(search_row)

        self.system_list = QListWidget()
        self.system_list.currentRowChanged.connect(self.show_system_details)
        layout.addWidget(self.system_list, 1)

        detail = QGroupBox("Systemdetails und lokale Versionsnotiz")
        detail_form = QFormLayout(detail)
        self.system_detail = QTextEdit()
        self.system_detail.setReadOnly(True)
        self.system_detail.setMaximumHeight(110)
        self.system_version = QLineEdit()
        self.system_version.setPlaceholderText("z. B. 2.1.2 oder unbekannt")
        save_version = QPushButton("Versionsnotiz speichern")
        save_version.clicked.connect(self.save_system_version)
        self.system_config_path = QLineEdit()
        self.system_config_path.setReadOnly(True)
        choose_config = QPushButton("Konfigurationsdatei auswählen")
        choose_config.clicked.connect(self.choose_system_config)
        check_config = QPushButton("Konfiguration prüfen")
        check_config.clicked.connect(self.check_system_config)
        self.system_check_results = QTextEdit()
        self.system_check_results.setReadOnly(True)
        self.system_check_results.setMaximumHeight(130)
        config_row = QHBoxLayout()
        config_row.addWidget(self.system_config_path, 1)
        config_row.addWidget(choose_config)
        detail_form.addRow("Beschreibung", self.system_detail)
        detail_form.addRow("Installierte Version (manuell)", self.system_version)
        detail_form.addRow(save_version)
        detail_form.addRow("Konfigurationsdatei", config_row)
        detail_form.addRow(check_config)
        detail_form.addRow("Prüfergebnis", self.system_check_results)
        layout.addWidget(detail)
        self.search_systems()

        note = QLabel(
            "Unterscheidung: Firmware läuft auf dem Druckercontroller; Host-Systeme "
            "verwalten Verbindungen und Aufträge; Web-Oberflächen sind Bedienfrontends; "
            "Slicer erzeugen G-Code. Diese Übersicht installiert oder aktualisiert nichts."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        self.tabs.addTab(page, "Systeme & Firmware")

    def search_systems(self):
        if not hasattr(self, "system_list"):
            return
        self.system_list.clear()
        for system in list_systems(self.system_search.text()):
            item = QListWidgetItem(system.display())
            item.setData(256, system.id)
            self.system_list.addItem(item)


    def selected_system(self):
        item = self.system_list.currentItem() if hasattr(self, "system_list") else None
        if not item:
            return None
        return item.data(256)

    def show_system_details(self, row):
        if row < 0:
            return
        systems = list_systems(self.system_search.text())
        if row >= len(systems):
            return
        system = systems[row]
        self.system_list.currentItem().setData(256, system.id)
        versions = self.config.get("system_versions", {})
        self.system_detail.setPlainText(
            f"{system.name}\\nTyp: {system.kind}\\nRolle: {system.role}\\n"
            f"Schnittstelle: {system.interface}\\n{system.notes}\\n"
            f"Integration: {system.integration}"
        )
        self.system_version.setText(versions.get(system.id, ""))
        self.system_config_path.clear()
        self.system_check_results.clear()

    def save_system_version(self):
        system_id = self.selected_system()
        if not system_id:
            QMessageBox.information(self, "System wählen", "Bitte zuerst ein System auswählen.")
            return
        versions = self.config.setdefault("system_versions", {})
        versions[system_id] = self.system_version.text().strip()
        write_config(self.config)
        QMessageBox.information(self, "Gespeichert", "Versionsnotiz lokal gespeichert.")

    def choose_system_config(self):
        path, _ = QFileDialog.getOpenFileName(self, "Konfigurationsdatei auswählen", "",
                                               "Konfigurationsdateien (*.cfg *.g *.h *.txt *.yaml *.ini);;Alle Dateien (*.*)")
        if path:
            self.system_config_path.setText(path)

    def check_system_config(self):
        system_id = self.selected_system()
        path = self.system_config_path.text().strip()
        if not system_id or not path:
            QMessageBox.warning(self, "Angaben fehlen", "Bitte System und Konfigurationsdatei auswählen.")
            return
        results = inspect_config_file(system_id, path)
        self.system_check_results.setPlainText("\\n".join(
            ("OK  " if ok else "HINWEIS  ") + message for message, ok in results
        ))

    def make_firmware(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        warning = QLabel(
            "FIRMWARE-UPDATE GESPERRT: Mainboard und Revision sind noch unbekannt. "
            "Ein falsches Image kann die Steuerplatine beschädigen."
        )
        warning.setWordWrap(True)
        warning.setStyleSheet("padding:14px;background:#3a2b18;border-radius:8px;")
        layout.addWidget(warning)
        row = QHBoxLayout()
        self.firmware_path = QLineEdit()
        self.firmware_path.setReadOnly(True)
        choose = QPushButton("Datei auswählen")
        choose.clicked.connect(self.choose_firmware)
        row.addWidget(self.firmware_path, 1)
        row.addWidget(choose)
        layout.addLayout(row)
        self.firmware_hash = QLabel("SHA-256: nicht berechnet")
        layout.addWidget(self.firmware_hash)
        verify = QPushButton("Prüfsumme berechnen")
        verify.clicked.connect(self.verify_firmware)
        layout.addWidget(verify)
        layout.addStretch()
        self.tabs.addTab(page, "Firmware / Updates")

    def choose_firmware(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Firmware-Datei auswählen", "",
            "Firmware (*.bin *.hex *.uf2);;Alle Dateien (*.*)"
        )
        if path:
            self.firmware_path.setText(path)
            self.firmware_hash.setText("SHA-256: nicht berechnet")

    def verify_firmware(self):
        path = self.firmware_path.text()
        if not path or not Path(path).is_file():
            QMessageBox.warning(self, "Datei fehlt", "Bitte zuerst eine Datei auswählen.")
            return
        digest = sha256_file(path)
        self.firmware_hash.setText("SHA-256: " + digest)
        QMessageBox.information(
            self, "Prüfsumme berechnet",
            "Die Datei wurde gehasht. Das beweist weder Herkunft noch Hardware-Kompatibilität. "
            "Flashen ist deaktiviert."
        )


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("NovaPrint 3D")
    window = NovaPrintWindow()
    window.show()
    sys.exit(app.exec())
