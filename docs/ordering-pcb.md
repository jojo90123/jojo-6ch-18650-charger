# Ordering the board from JLCPCB

This guide walks through ordering the bare board **and** having JLCPCB solder the small surface-mount parts for you. Website menus change from time to time, so option names may look slightly different, but the steps stay the same.

Prices change often and depend on your country and quantity, so none are listed here. JLCPCB shows the exact total before you pay.

## The files you need

All are in the [manufacturing](../manufacturing/) folder:

| File | What it is for |
|---|---|
| [ESP32_6ch_charger_gerbers.zip](../manufacturing/ESP32_6ch_charger_gerbers.zip) | The board itself (copper, solder mask, silkscreen, drill holes, outline). Upload this first. |
| [ESP32_6ch_charger_JLC_BOM.csv](../manufacturing/ESP32_6ch_charger_JLC_BOM.csv) | Bill of materials: which parts JLCPCB should solder, with their LCSC part numbers. |
| [ESP32_6ch_charger_JLC_CPL.csv](../manufacturing/ESP32_6ch_charger_JLC_CPL.csv) | "Component placement list": where each part goes and how it is rotated. |

The folder also contains older BOM files (see the note in [bill-of-materials.md](bill-of-materials.md#which-bom-file-should-i-use)). **For JLCPCB, use only the three files above.**

## Step 1: Upload the Gerber zip

1. Sign in at jlcpcb.com and click **Order now** (or **Instant Quote**).
2. Click **Add gerber file** and choose `ESP32_6ch_charger_gerbers.zip`. Do not unzip it.
3. Wait for the preview. You should see a rectangular board, about **74 × 98 mm**.

## Step 2: PCB options

The board data in the Gerber job file says: **2 layers, 1.6 mm thick**, 74 × 98 mm. Set:

| Option | Setting |
|---|---|
| Base material | FR-4 |
| Layers | 2 |
| Dimensions | detected automatically (about 74 × 98 mm) |
| PCB thickness | 1.6 mm |
| Surface finish | The default is fine. A flatter finish such as ENIG is nicer for the very small eFuse chip (U10), but not required by the design files. |
| Solder mask color | Your choice |
| Copper weight | 1 oz (the default) |
| Remove order number | Optional; choose "specify a location" only if you want to place it yourself |

You can leave the other options at their defaults. The design rules in the project use 0.2 mm clearances and traces, which are well inside normal JLCPCB capabilities.

## Step 3: Turn on assembly

1. Switch on **PCB Assembly** (SMT assembly).
2. Choose **Assembly side: Top**. Every assembled part is on the top side.
3. Choose how many boards to assemble (the minimum quantity is set by JLCPCB).
4. Leave **Tooling holes** on "Added by JLCPCB" unless you have a reason to change it.
5. Click **Next**.

## Step 4: Upload the BOM and CPL

1. Click **Add BOM file** and select `ESP32_6ch_charger_JLC_BOM.csv`.
2. Click **Add CPL file** and select `ESP32_6ch_charger_JLC_CPL.csv`.
3. Click **Process BOM & CPL**.

The BOM file lists **22 lines, 94 parts** in total. The page then shows a table of matched parts.

### Check the parts table

- Every row should show a matched LCSC part number (the numbers like `C16581` come from the BOM).
- **Check stock.** Parts marked as out of stock cannot be assembled. If something is out of stock, pick a substitute only after comparing its package and pinout with the original. The notes in [Mouser_BOM_full.csv](../manufacturing/ESP32_6ch_charger_Mouser_BOM_full.csv) warn about a few that cannot be swapped freely: for example, the **BAT54S** must not be replaced by BAT54A/BAT54C (different pinout), and the eFuse must be the **TPS259470A** variant, not the TPS259472.
- Some parts are "Extended" parts in JLCPCB's library. JLCPCB charges a small extra fee per unique extended part. The BOM notes call out these as extended: BAT54S, BZT52C5V1, the USB-C connector, the 74HC4051 mux, the TPS259470A and the 390 kΩ resistor. Library status and stock change over time, so trust what the order page shows.

### Check the placement preview

On the next page JLCPCB shows each part drawn over the board.

1. Zoom in and confirm each part sits on its pads, especially the **USB-C connector (J_USB)** and the **eFuse chip (U10)**.
2. If a part looks rotated wrongly, use JLCPCB's rotate buttons to fix it. Part orientation matters for the TP4056, transistors and diodes.
3. Pin-1 markers of the ICs should match the silkscreen. If unsure, compare with the [top-side layout picture](images/pcb_top_layout.png).

Then click **Save to cart**.

## Step 5: Parts that are NOT assembled by JLCPCB

These parts are in the design but deliberately **not** in the BOM/CPL. You buy and solder them yourself:

| Reference | Part |
|---|---|
| U9 | ESP32-C3 Super Mini module (soldered directly on its castellated edge pads) |
| J_OLED + the OLED module | 4-pin header or socket and the 0.96" SSD1306 display |
| J_CH1 to J_CH6 | 6 screw terminals, one per channel |
| SW1, SW2 | SELECT and SET push buttons |
| C1 | 220 µF electrolytic capacitor |
| C12, C36, C45 | three 10 µF radial ceramic capacitors |
| H1 to H4 | M3 screws/standoffs (mounting only, nothing to solder) |

Details and part numbers: [bill-of-materials.md](bill-of-materials.md).

> Because these parts are not in the CPL file, JLCPCB's order page may show them as "not selected" or ask whether you want to continue. That is expected; the through-hole parts are meant to be hand-soldered.

## Step 6: Finish the order

1. Review the PCB and assembly summary, including the part count and the final total.
2. Enter your shipping address and choose shipping.
3. Pay. JLCPCB will make an engineering check; if they have questions about a part they will message you.

## Before you click pay: quick checklist

- [ ] Gerber zip uploaded, 2 layers, 1.6 mm
- [ ] Assembly on **Top** side
- [ ] BOM and CPL uploaded, every part matched and in stock
- [ ] Preview checked: USB-C connector, eFuse and TP4056 chips look right
- [ ] You have separately bought the ESP32-C3 Super Mini, the OLED, screw terminals, buttons and capacitors from the hand-soldered list

Next: [assembly-guide.md](assembly-guide.md).
