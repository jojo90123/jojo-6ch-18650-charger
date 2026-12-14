# Bill of materials

This page explains **every part on the board**: what it is, what it does, and where to buy it. It is built from the manufacturing files in [manufacturing/](../manufacturing/) and checked against the KiCad board file.

## Which BOM file should I use?

| File | Status |
|---|---|
| [ESP32_6ch_charger_JLC_BOM.csv](../manufacturing/ESP32_6ch_charger_JLC_BOM.csv) | **Current.** Parts JLCPCB assembles (22 lines, 94 parts). Matches the placement file and the board. |
| [ESP32_6ch_charger_JLC_CPL.csv](../manufacturing/ESP32_6ch_charger_JLC_CPL.csv) | **Current.** Part positions for assembly. |
| [ESP32_6ch_charger_Mouser_BOM_full.csv](../manufacturing/ESP32_6ch_charger_Mouser_BOM_full.csv) | **Current.** Notes for every part, including the hand-soldered ones. Many Mouser listings are marked "not confirmed", so check stock and part numbers yourself. |
| ESP32_6ch_charger_BOM.csv, ESP32_6ch_charger_Mouser_BOM.csv, Jojo_Charger_Mouser_BOM_clean.csv | **Older revisions, kept for history. Don't order from these.** They describe earlier versions of the board (for example 2.4 kΩ PROG resistors, a CD4051 chip, 18650 holders mounted on the board and a barrel-jack input) that no longer match the board. |

## Parts JLCPCB solders (SMT)

"LCSC #" is the part number you can search for on [lcsc.com](https://www.lcsc.com) or in JLCPCB's parts library.

| Part | Refs | Qty | What it does | LCSC # |
|---|---|---|---|---|
| **TP4056** (ESOP-8) | U1–U6 | 6 | One lithium-cell charger chip per channel. Its PROG resistor sets the current. Its CE pin turns charging on and off. | C16581 |
| **AO3401A** P-channel MOSFET | Q1–Q6 | 6 | Per-channel electronic switch between the cell and the charger. Stays off unless the cell is connected the right way round (reverse-cell protection). | C15127 |
| **MMBT3904** NPN transistor | QN1–QN6 | 6 | Turns the AO3401A on only when the cell's + terminal is positive. | C20526 |
| **TC74HC4051AF** 8:1 analog mux | U7 | 1 | Lets the ESP32 read all six cell voltages with a single analog input. Replaces the older CD4051 (same pinout). | C4153823 |
| **PCF8574T** I/O expander | U8 | 1 | Gives the ESP32 extra pins over I2C: it drives the six TP4056 CE pins and reads the two buttons. Use the **T** (address 0x20), **not** the PCF8574A. | C7605 |
| **TPS259470ARPWR** eFuse | U10 | 1 | The input guard: cuts off above about 5.9 V, limits current to about 2.8 A, blocks reverse current. Must be the **470A** variant. | C3662799 |
| **HC-TYPE-C-6P-01A** USB-C jack | J_USB | 1 | The only power input. 5 V only. | C2894893 |
| **B5819W** Schottky diode | D2 | 1 | Lets the board's 5 V rail feed the ESP32's 5V pin but stops the ESP32's own USB from back-feeding the charger rail. | C8598 |
| **BAT54S** dual Schottky diode | DS1–DS6 | 6 | Protects the analog mux input for each cell (clamps the sense line between GND and 3.3 V), which also keeps reversed cells from damaging it. Do not substitute BAT54A or BAT54C. | C47546 |
| **BZT52C5V1** 5.1 V Zener | DZ1 | 1 | Protects the eFuse's EN pin. | C2117 |
| 100 kΩ 0805 1 % | RB1–6, RGS1–6, RH1–6, RL1–6, ROV4 | 25 | Cell-voltage dividers (RH/RL), transistor base and gate resistors (RB/RGS), eFuse OVP divider bottom (ROV4). | C149504 |
| 10 kΩ 0805 1 % | RCE1–6 | 6 | Pull-ups that keep each TP4056 CE pin high (charging on) by default. | C17414 |
| 3.9 kΩ 0805 1 % | RP1–6 | 6 | TP4056 PROG resistors: they set the charge current to about 300 mA per cell. | C17614 |
| 4.7 kΩ 0805 1 % | RPU1–2 | 2 | I2C pull-ups for SDA and SCL. | C17673 |
| 5.1 kΩ 0805 1 % | RCC1–2 | 2 | USB-C CC pull-downs so the charger offers 5 V. | C27834 |
| 390 kΩ 0805 1 % | ROV1, ROV3 | 2 | Top resistors of the two eFuse voltage dividers (under-voltage and over-voltage). | C17656 |
| 220 kΩ 0805 1 % | ROV2 | 1 | Bottom resistor of the eFuse under-voltage divider. | C17556 |
| 1.2 kΩ 0805 1 % | RILM1 | 1 | Sets the eFuse current limit (about 2.78 A). | C17379 |
| 10 µF 0805 | CV1–6, CB1–6, COUT1 | 13 | Decoupling on each TP4056 supply (CV) and battery (CB) pin, and on the eFuse output (COUT1). | C15850 |
| 100 nF 0805, 50 V | C2, C3, C4, CIN1 | 4 | Decoupling for the 5 V rail, the mux, the I/O expander, and the eFuse input (CIN1, must be a 50 V part). | C49678 |
| 1 nF 0805, **C0G/NP0** | C5 | 1 | Small filter on the analog input line. Must be C0G/NP0 type, not X7R. | C1791 |
| 2.2 nF 0805 | CDV1 | 1 | eFuse soft-start capacitor. | C28260 |

## Parts you solder by hand

| Part | Refs | Qty | What it does | Where to buy |
|---|---|---|---|---|
| **ESP32-C3 Super Mini** module | U9 | 1 | The brain: reads voltages, runs the OLED, the buttons and the Wi-Fi page. Soldered on by its castellated edge pads. | Not sold at Mouser; the notes in the BOM suggest AliExpress. Check that your clone's pad labels match the board. |
| **0.96" SSD1306 OLED**, 128×64, I2C, 4-pin | OLED | 1 | Shows the six cell voltages. Pin order must be GND – VCC – SCL – SDA. | Not sold at Mouser; AliExpress is suggested in the BOM notes. |
| 1×4, 2.54 mm header or socket | J_OLED | 1 | Connects the OLED. The BOM suggests a Samtec SSW-104-01-T-S female socket or equivalent. | Mouser (Samtec SSW-104-01-T-S) or any 2.54 mm header supplier |
| 5.00 mm pitch 2-position screw terminal | J_CH1–J_CH6 | 6 | Where each cell connects (+ and –). The footprint is a KF301-2P type. The BOM notes suggest Phoenix Contact 1935161 as an equivalent; check its size against the silkscreen outline. | Mouser or any electronics supplier |
| 6×6 mm through-hole tactile switch | SW1 (SELECT), SW2 (SET) | 2 | The two buttons. Intended part: Omron B3F-1000. | Mouser, DigiKey and others |
| 220 µF 16 V radial electrolytic, 6.3 mm diameter, **2.5 mm** lead spacing | C1 | 1 | Bulk capacitor on the 5 V rail. Intended example: Rubycon 16PX220MEFC6.3X11. Don't order a 5 mm-pitch version. | Mouser, DigiKey and others |
| 10 µF 25 V X5R radial ceramic, **5.08 mm** (0.2") lead spacing | C12, C36, C45 | 3 | Extra bulk decoupling on the 5 V rail. Example: TDK FG28X5R1E106MRT06. | Mouser, DigiKey and others |
| M3 screws / standoffs | H1–H4 | 4 | Mounting holes (3.2 mm). Use a head or standoff no wider than 5.5 mm at H3. | Hardware store |

Not on the board and not in any BOM: the cells, the USB-C power supply, wires or holders to connect the cells.

## Notes on buying

- **JLCPCB's stock changes.** If a part is out of stock on the order page, compare packages and pinouts before choosing a substitute.
- **Mouser part numbers:** several rows in the Mouser BOM file say the listing "was not confirmed" when it was written. Search by manufacturer part number and check stock yourself.
- **Real parts only:** be careful with very cheap "genuine" 18650 cells and lookalike chips from unknown sellers. See [safety.md](safety.md).

See also: [ordering-pcb.md](ordering-pcb.md), [assembly-guide.md](assembly-guide.md).
