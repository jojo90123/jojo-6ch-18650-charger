<h1 align="center">Jojo 6-Channel 18650 Charger</h1>

<p align="center">
An open-source board that charges <b>six 18650 lithium-ion cells at once</b>, with an ESP32-C3, an OLED and its own Wi-Fi dashboard.
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-green.svg"></a>
  <img alt="Designed in KiCad 9" src="https://img.shields.io/badge/KiCad-9-blue.svg">
  <img alt="ESP32-C3" src="https://img.shields.io/badge/ESP32--C3-Super%20Mini-red.svg">
  <img alt="Open source hardware" src="https://img.shields.io/badge/hardware-open%20source-brightgreen.svg">
</p>

> **Two versions of this charger exist.** Same 74 × 98 mm board, same six channels, same firmware. Only the power input differs.
>
> | Version | Power input | Repository |
> |---|---|---|
> | **USB-C** (this repository, newer) | USB-C, 5 V only, behind a TI TPS259470A eFuse with over-voltage cut-off | you are here |
> | **Barrel jack** | DC-005 barrel jack, 5 V, with a PTC fuse and a 5 V TVS diode, no over-voltage cut-off | [jojo-6ch-18650-charger-barrel-jack](https://github.com/jojo90123/jojo-6ch-18650-charger-barrel-jack) |

![Board render](docs/images/ESP32_6ch_charger_isometric.png)

## What is it?

A 74 × 98 mm circuit board with six independent charge channels. Drop a cell on any channel and it starts charging by itself. An OLED shows all six voltages at a glance, two buttons set how full each cell charges, and a Wi-Fi web page on your phone shows live voltage, percentage and status for every cell. No internet needed.

It is made to be **beginner friendly**: the factory solders the tiny parts, you hand-solder a handful of big ones, and the guides below walk you through every step.

> **Project status:** first public release of the design files. The docs are written from the KiCad project, manufacturing files and firmware in this repository. No build or bench-test results are published yet, so test with one cell first and read [safety](docs/safety.md).

## Features

- **6 independent TP4056 charge channels**, about **300 mA per cell**, each on its own screw terminal
- **Charging starts automatically** when a cell is connected
- **Per-cell stop voltage** from 3.5 V to 4.2 V in 0.1 V steps, set with the SELECT / SET buttons or on the web page (saved in flash)
- **0.96" OLED** showing all six cell voltages at once
- **Wi-Fi access point** (`Jojo-Charger`) with a live web dashboard at `http://192.168.4.1/`: voltage, estimated percentage, status, stop voltage and calibration
- **Serial commands** for status, stop voltage and calibration
- **Reverse-cell protection** on every channel (AO3401A P-FET + MMBT3904)
- **USB-C 5 V input** behind a **TI TPS259470A eFuse**: over-voltage cut-off at about 5.9 V, about 2.8 A current limit, reverse-current blocking
- **Factory assembly ready**: Gerbers, JLCPCB BOM and placement files included
- **MIT licensed**: KiCad project, firmware and docs

## Specs

| | |
|---|---|
| Cells | 6 × single-cell Li-ion, 4.2 V (18650) |
| Charger chips | 6 × TP4056, PROG 3.9 kΩ → about 300 mA each |
| Stop voltage | 3.5 V – 4.2 V per cell, 0.1 V steps |
| Input | USB-C, **5 V only**, 3 A supply recommended |
| Input protection | TPS259470A: OVP cut-off about 5.88 V, UVLO about 3.33 V, limit about 2.78 A |
| MCU | ESP32-C3 Super Mini |
| Voltage sensing | 100 kΩ / 100 kΩ dividers → 74HC4051 mux → ESP32 ADC, calibratable |
| I/O expander | PCF8574T at 0x20 (CE pins, buttons) |
| Display | 0.96" SSD1306 OLED, 128×64, I2C 0x3C |
| Board | 74 × 98 mm, 2 layers, 1.6 mm, four M3 holes |
| Assembly | 94 SMD parts placed by JLCPCB; ESP32, OLED, terminals, buttons and 4 capacitors by hand |

## Documentation

| Guide | What you will find |
|---|---|
| [Getting started](docs/getting-started.md) | What it is, what you need, the build in five steps |
| [Ordering the PCB](docs/ordering-pcb.md) | Step-by-step JLCPCB order with assembly |
| [Assembly guide](docs/assembly-guide.md) | Hand-soldering, part orientation, first power-up checks |
| [Bill of materials](docs/bill-of-materials.md) | Every part, what it does and where to buy it |
| [Firmware](docs/firmware.md) | Arduino IDE / arduino-cli setup, flashing, Wi-Fi settings |
| [Using the charger](docs/using-the-charger.md) | Buttons, OLED symbols, web dashboard, serial commands, calibration |
| [Troubleshooting](docs/troubleshooting.md) | Common problems and fixes |
| [FAQ](docs/faq.md) | Quick answers |
| [Safety](docs/safety.md) | Lithium safety and electrical limits. **Read this first.** |
| [Design notes](docs/design-notes.md) | Block diagram, pin map, power path, OVP details, known limitations |

## Quick start

1. **Read** [safety](docs/safety.md).
2. **Order** the board: upload [`manufacturing/ESP32_6ch_charger_gerbers.zip`](manufacturing/ESP32_6ch_charger_gerbers.zip) to JLCPCB, and for assembly add [`ESP32_6ch_charger_JLC_BOM.csv`](manufacturing/ESP32_6ch_charger_JLC_BOM.csv) and [`ESP32_6ch_charger_JLC_CPL.csv`](manufacturing/ESP32_6ch_charger_JLC_CPL.csv). → [details](docs/ordering-pcb.md)
3. **Solder** the ESP32-C3 Super Mini, OLED header, six screw terminals, two buttons and four capacitors. → [details](docs/assembly-guide.md)
4. **Check** the power with a multimeter before inserting any cell.
5. **Flash** the firmware in [`firmware/Jojo_Charger/`](firmware/Jojo_Charger/) with the Arduino IDE (board **ESP32C3 Dev Module**, **USB CDC On Boot: Enabled**). → [details](docs/firmware.md)
6. **Charge**: power it from a 5 V USB-C charger, connect a cell (+ on the top screw), and open Wi-Fi **Jojo-Charger** → `http://192.168.4.1/` (default password `jojocharge`, change it in `config.h`). → [details](docs/using-the-charger.md)

## Important notes

- Power the board only from its **power USB-C jack (top edge)** with a **5 V** charger.
- **Unplug the power USB-C before plugging into the ESP32's own USB port.**
- Lithium cells can be dangerous. Never leave charging cells unattended, and never leave a reversed cell in a slot.

## Repository layout

| Folder | Contents |
|---|---|
| [`docs/`](docs/) | Guides (see the table above) and images |
| [`hardware/ESP32_6ch_charger/`](hardware/ESP32_6ch_charger/) | KiCad PCB project and 3D models |
| [`hardware/Charger.pretty/`](hardware/Charger.pretty/) | Custom footprints |
| [`hardware/scripts/`](hardware/scripts/) | Python scripts used to generate and fix up the board |
| [`manufacturing/`](manufacturing/) | Gerbers (folder and zip), JLCPCB BOM and CPL, Mouser BOMs (see [BOM notes](docs/bill-of-materials.md#which-bom-file-should-i-use)) |
| [`firmware/Jojo_Charger/`](firmware/Jojo_Charger/) | Arduino firmware for the ESP32-C3 |
| [`3d-model/`](3d-model/) | Zipped STEP model of the assembled board |
| [`docs/images/`](docs/images/) | Renders, schematic and layout images |

## Pictures

| Top | Bottom |
|---|---|
| ![Top](docs/images/ESP32_6ch_charger_top.png) | ![Bottom](docs/images/ESP32_6ch_charger_bottom.png) |

![Schematic](docs/images/ESP32_6ch_charger_schematic.png)

Web dashboard preview: [firmware/Jojo_Charger/web_preview.png](firmware/Jojo_Charger/web_preview.png)

## Contributing

Improvements are very welcome: board fixes, firmware features, enclosures, test results, photos and docs. Read [CONTRIBUTING.md](CONTRIBUTING.md), then open an issue, start a discussion or send a pull request.

## License

MIT, see [LICENSE](LICENSE). Made by C&C TECH, Warren, Michigan.
