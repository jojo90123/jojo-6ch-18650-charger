# Design notes

How the board works, for the curious. Everything here comes from the KiCad project in [hardware/ESP32_6ch_charger/](../hardware/ESP32_6ch_charger/), the files in [manufacturing/](../manufacturing/) and the firmware.

![Schematic](images/ESP32_6ch_charger_schematic.png)

## Block diagram

```mermaid
flowchart LR
    USB["USB-C power jack<br/>(5 V only)"] --> EF["TPS259470A eFuse<br/>OVP cut-off ~5.9 V<br/>current limit ~2.8 A"]
    EF --> RAIL["5 V rail"]
    RAIL --> TP["6 x TP4056<br/>~300 mA each"]
    RAIL --> DIODE["D2 Schottky"] --> ESP["ESP32-C3 Super Mini"]
    ESP -->|"3V3 rail"| LOGIC["Logic 3.3 V:<br/>74HC4051 mux, PCF8574,<br/>OLED, pull-ups"]
    TP --> RP["Per-channel reverse<br/>protection (AO3401A + MMBT3904)"]
    RP --> CELL["Screw terminal + 18650 cell x 6"]
    CELL -->|"100k / 100k divider<br/>+ BAT54S clamp"| MUX["74HC4051 mux"]
    MUX -->|"COM to GPIO0"| ESP
    ESP <-->|"I2C: GPIO8 / GPIO9"| PCF["PCF8574 I/O expander"]
    PCF -->|"CE1..CE6"| TP
    BTN["SELECT / SET buttons"] --> PCF
    ESP <-->|"I2C 0x3C"| OLED["0.96 in OLED"]
    ESP -.->|"Wi-Fi AP: Jojo-Charger"| PHONE["Phone / laptop<br/>web dashboard"]
```

## How it works in plain words

1. **Power in.** 5 V enters through the USB-C jack and goes through the eFuse chip. If the voltage is too high, too low, or the current too big, the eFuse shuts the rail off.
2. **Six chargers.** The 5 V rail feeds six TP4056 chips. Each charges its own cell, and each is fixed at about 300 mA by a 3.9 kΩ resistor.
3. **Reverse protection.** Between each TP4056 and its cell sits a P-channel MOSFET (AO3401A) that is kept off until the cell's + terminal is positive. A small NPN transistor (MMBT3904) switches it on. A reversed cell therefore never connects to the charger.
4. **Measuring.** Each cell's voltage goes through a 100 kΩ / 100 kΩ divider (half the voltage), through a BAT54S clamp diode, into a 4051 analog multiplexer. The mux connects one channel at a time to the ESP32's analog pin (GPIO0). A 1 nF C0G capacitor filters that line.
5. **Control.** An I2C I/O expander (PCF8574T) drives each TP4056's CE (chip enable) pin. Each CE pin is held high by a 10 kΩ pull-up, so charging begins by itself; the ESP32 only pulls CE **low to stop** a channel at its stop voltage. The same expander reads the two buttons.
6. **Interface.** The OLED shows the voltages. A web page stored in the ESP32 shows the same data over its own Wi-Fi network.

### The measuring cycle

About every 0.8 seconds the firmware briefly switches **all** chargers off (about 40 ms), reads each of the six cells (10 ms settle plus an average of 10 samples each), decides whether each cell is charging or done, and then switches the chargers back on as needed. Measuring with charging off means it reads the cell, not the charger's output voltage.

## Pin map

| Function | Connection |
|---|---|
| I2C SDA / SCL | ESP32 GPIO8 / GPIO9 (4.7 kΩ pull-ups to 3.3 V) |
| Analog input | ESP32 GPIO0 ← 4051 COM (1 nF C0G to GND) |
| Mux select A / B / C | GPIO1 / GPIO3 / GPIO4 → 4051 pins 11 / 10 / 9 |
| Mux inputs | Y0–Y5 = cell 1–6 (select value = channel – 1). Y6 and Y7 are tied to GND. |
| PCF8574T address | **0x20** (A0 = A1 = A2 = GND) |
| CE1–CE6 | PCF8574 P0–P5 → TP4056 CE (**active high**: write 0 to stop) |
| SELECT / SET | PCF8574 P6 / P7 (buttons to GND, active low) |
| OLED | I2C address 0x3C, header order GND / VDD / SCK / SDA |

## Power path and over-voltage protection

```
USB-C VBUS → CIN1 (100 nF) → TPS259470A (U10) → 5 V rail → TP4056s, D2 → ESP32 5V pin
```

Only one chip stands between the USB-C jack and the rest of the board, the **TI TPS259470A** eFuse:

| Feature | Value | How it is set |
|---|---|---|
| Over-voltage cut-off | rail OFF above about **5.88 V** (typically; about 5.75–6.05 V with 1 % resistors), back on below 5.34 V | independent 390 kΩ / 100 kΩ divider (ROV3, ROV4) on the OVLO pin |
| Under-voltage lock-out | rail stays off below about **3.33 V** | 390 kΩ / 220 kΩ divider (ROV1, ROV2) on EN/UVLO; the 5.1 V Zener DZ1 protects this pin only |
| Current limit | about **2.78 A** (±10 %), automatic retry | 1.2 kΩ RILM1 |
| Soft start | about 6 ms ramp | 2.2 nF CDV1 |
| Maximum input | 28 V absolute (23 V operating), –15 V reverse | chip rating |
| Reverse current | blocked | back-to-back MOSFETs inside the chip |

Above the cut-off both internal MOSFETs turn fully off (about 1.2 µs), so the TP4056s, ESP32, OLED and logic get nothing. It is a cut-off, not a clamp, which is why the 470A version is used and the 472 variant is not.

The USB-C jack has 5.1 kΩ pull-downs on both CC pins (RCC1 and RCC2), so a USB-C or USB-PD charger offers only 5 V.

The ESP32 module's own 5 V pin is fed through the Schottky diode **D2** (B5819W) from the 5 V rail, so the module's USB cannot push power back into the charger rail. The module itself is not behind the eFuse, so never feed its USB port anything but 5 V.

### 3.3 V

There is no separate regulator. The board's 3.3 V rail comes from the **ESP32 Super Mini's own regulator**. The mux, the I/O expander, the I2C pull-ups, the CE pull-ups, the clamp diodes and the OLED all use that rail. Without the ESP32 installed, there's no 3.3 V and the TP4056 CE pins are not pulled high, so nothing charges.

## Board facts

| | |
|---|---|
| Outline | 74 × 98 mm (from the Edge.Cuts layer) |
| Layers / thickness | 2 / 1.6 mm |
| Mounting | 4 × M3 holes (3.2 mm), grounded pads |
| KiCad version of the project file | 9.0 |
| Parts placed by JLCPCB | 94 (22 BOM lines) |
| Hand-soldered | ESP32-C3 Super Mini, OLED header and module, 6 screw terminals, 2 buttons, C1 and three through-hole ceramics |
| Last DRC check (re-run on the files in this repository) | 0 errors, 0 unconnected pads, 13 warnings (silkscreen text height only) |

## Known limitations

These are limitations of the design as released. Some are by design, some are things to be aware of.

1. **Untested first release.** The documentation is derived from the design files. No build photos or bench measurements are published yet.
2. **No charge-status feedback.** The TP4056 CHRG and STDBY pins are left unconnected. The firmware infers "charging" and "done" from voltage only. With a stop voltage of 4.2 V, the TP4056 may end the charge by itself while the display still shows `+` for a while.
3. **No protection on the cell side.** There is no DW01-style protection IC on the board. Cell safety depends on good cells and attentive use.
4. **Temperature sensing is not used.** The TP4056 TEMP pins are tied to ground.
5. **A reversed cell looks like an empty slot** (`--` / EMPTY), because the protection circuit isolates it and the reading goes to about 0 V. The firmware has a "reversed" state, but the current hardware never reaches it.
6. **Standby drain with cells left in.** When the 5 V supply is unplugged and charged cells stay connected, each BAT54S clamp can leak roughly 17 µA per channel into the unpowered 3.3 V rail (about 100 µA in total, an estimate from the design review). Remove cells when the board is not powered.
7. **Brief charge pauses.** The measuring cycle pauses all chargers briefly about every 0.8 s, so the average current is a little under 300 mA.
8. **Percentages are estimates**, based on a voltage lookup table in the firmware. They run high during charging.
9. **5 V only.** The input accepts USB-C 5 V only. Higher voltage adapters are rejected by the eFuse. USB-PD is not negotiated.
10. **Super Mini clone differences.** Some clones have no diode between their USB VBUS and 5V pin. Never put a non-5 V source into the module's USB port.
11. **Mechanical clearance at H3.** The lower-left mounting hole is close to the OLED, so use an M3 screw head or standoff no wider than 5.5 mm there.
12. **The module LED flickers** because GPIO8 is shared between I2C data and the Super Mini's onboard LED.
13. **Linear chargers make heat.** TP4056 chips dissipate heat while charging. Each has thermal vias under its exposed pad. Keep the board in free air.
14. **Silkscreen text.** Thirteen small reference labels are below the KiCad minimum text height (cosmetic).
15. **Dashboard security.** The web page has no login. The only protection is the Wi-Fi password.

## Ideas for improvement

If you want to help, these are good starting points: connect the TP4056 CHRG/STDBY pins to spare I/O, add a cell temperature input, add on-board 18650 holders, write an enclosure, add a captive portal or mDNS name, or publish real test and charging-curve data. See [CONTRIBUTING.md](../CONTRIBUTING.md).
