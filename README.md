# Jojo 6-Channel 18650 Charger

An open-source 6-slot 18650 Li-ion charger board with an ESP32-C3, a 0.96" OLED and a built-in Wi-Fi web page.

![Board render](docs/images/ESP32_6ch_charger_isometric.png)

## Features

- 6 independent TP4056 charge channels (about 300 mA per cell), each on its own screw terminal
- Charging starts automatically when a cell is inserted
- Per-cell stop voltage from 3.5 V to 4.2 V, set with the SELECT / SET buttons or the web page
- 0.96" OLED shows all six cell voltages at once
- ESP32-C3 Super Mini hosts a Wi-Fi access point (`Jojo-Charger`) with a live web dashboard at `http://192.168.4.1/`
- Reverse-cell protection on every channel
- USB-C 5 V power input behind a TI TPS259470A eFuse: overvoltage cut-off at about 5.9 V, 2.8 A current limit, reverse-current blocking

## Repository layout

| Folder | Contents |
|---|---|
| `hardware/ESP32_6ch_charger/` | KiCad PCB project and 3D models |
| `hardware/Charger.pretty/` | Custom footprints |
| `hardware/scripts/` | Python scripts used to generate and fix up the board |
| `manufacturing/` | Gerbers (folder and zip), JLCPCB BOM and CPL, Mouser BOMs |
| `firmware/Jojo_Charger/` | Arduino firmware for the ESP32-C3 (see its README for build, flashing and calibration) |
| `3d-model/` | Zipped STEP model of the assembled board |
| `docs/images/` | Renders, schematic and layout images |

## Building one

1. Upload `manufacturing/ESP32_6ch_charger_gerbers.zip` to JLCPCB (or any PCB fab).
2. For assembly, add `ESP32_6ch_charger_JLC_BOM.csv` and `ESP32_6ch_charger_JLC_CPL.csv`.
3. Hand-solder the through-hole parts (screw terminals, buttons, OLED header, ESP32-C3 Super Mini).
4. Flash the firmware from `firmware/Jojo_Charger/` with the Arduino IDE or arduino-cli.

## Important notes

- Power the board only from its power USB-C with a 5 V charger (3 A recommended).
- Unplug the power USB-C before plugging into the ESP32's own USB port.
- Lithium cells can be dangerous. Never leave charging cells unattended, and never leave a reversed cell in a slot.

## Images

| Top | Bottom |
|---|---|
| ![Top](docs/images/ESP32_6ch_charger_top.png) | ![Bottom](docs/images/ESP32_6ch_charger_bottom.png) |

![Schematic](docs/images/ESP32_6ch_charger_schematic.png)

## License

MIT, see [LICENSE](LICENSE). Made by C&C TECH, Warren, Michigan.
