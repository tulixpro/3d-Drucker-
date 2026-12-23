# Firmware-Integrationsplan

Es gibt absichtlich noch kein flashbares Image. Vor dem Firmware-Build muss die genaue MCU,
das Mainboard-Modell und die Revision feststehen. Außerdem müssen Display, Thermistoren,
Endstops, Motortreiber, Lüfterausgänge und Heizungs-MOSFETs aus Schaltplan/Boarddefinition
zugeordnet werden.

Die spätere Firmware-Konfiguration soll:
1. Board-ID und Firmware-Version am Start melden.
2. Sensoren auf Plausibilität und Fehlerzustände überwachen.
3. Heater runaway / Sensorfehler sicher behandeln.
4. Lüfterausgänge nur entsprechend dokumentierter Pinbelegung nutzen.
5. Encoder und Display über den richtigen Treiber anbinden.
6. USB-/SD-Druck nur mit unterstütztem Dateisystem und sauberem Abbruch unterstützen.
7. Update-Image auf Board-ID, Version und Integrität prüfen.

TMC-Treiberstrom, Microsteps und Motorparameter dürfen nicht geraten.
