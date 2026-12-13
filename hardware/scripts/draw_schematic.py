#!/usr/bin/env python3
"""One simple, phone-readable wiring overview of the 6-channel 18650 charger."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

OUT = Path("/workspace/charger6/ESP32_6ch_charger_schematic.png")

NAVY = "#1b2a4a"
INK = "#1a1a1a"
MUTED = "#3f4a5a"
RED = "#b91c1c"
ORANGE = "#c2410c"
GREEN = "#15803d"
PURPLE = "#6d28d9"
BLUE = "#1d4ed8"
TEAL = "#0f766e"
AMBER = "#b45309"
BOX = "#1e293b"

fig_w, fig_h = 20.5, 14.0
fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=170)
ax.set_xlim(0, 100)
ax.set_ylim(0, 70)
ax.set_axis_off()
fig.patch.set_facecolor("white")
ax.set_facecolor("white")


def rbox(x, y, w, h, fill, lw=1.7, radius=0.4, ec=BOX, z=2):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.02,rounding_size={radius}",
        facecolor=fill, edgecolor=ec, linewidth=lw, zorder=z, clip_on=False,
    ))
    return x, y, w, h


def text(x, y, s, size=12, weight="normal", color=INK, ha="center", va="center", z=5):
    ax.text(
        x, y, s, fontsize=size, fontweight=weight, color=color,
        ha=ha, va=va, zorder=z, fontfamily="DejaVu Sans",
        linespacing=1.28, clip_on=False,
    )


def line(pts, color=BOX, lw=1.7, z=3, ls="-"):
    xs, ys = zip(*pts)
    ax.plot(
        xs, ys, color=color, lw=lw, zorder=z, solid_capstyle="round",
        solid_joinstyle="round", ls=ls, clip_on=False,
    )


def dot(x, y, color=BOX, r=0.18, z=4):
    ax.add_patch(Circle((x, y), r, facecolor=color, edgecolor=color, zorder=z, clip_on=False))


def arrow(x1, y1, x2, y2, color=BOX, lw=1.5, z=3):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                        mutation_scale=11, shrinkA=0, shrinkB=0),
        zorder=z, clip_on=False,
    )


# ---------------------------------------------------------------------------
# Title
# ---------------------------------------------------------------------------
text(50, 68.35, "6-channel 18650 charger  —  how it all connects",
     size=23, weight="bold", color=NAVY)
text(50, 66.15, "One board, hand-soldered parts.  The ESP32-C3 hosts a small website where you set the stop voltage.",
     size=12.5, color=MUTED)

# ===========================================================================
# TOP ROW
# ===========================================================================

# 5 V input
rbox(1.3, 52.2, 15.2, 12.4, "#fef2f2", lw=1.8, ec=RED)
text(8.9, 63.15, "5 V  INPUT", size=14, weight="bold", color=RED)
text(8.9, 61.35, "USB-C  or  pads", size=11.5, color=MUTED)
rbox(3.5, 57.55, 10.8, 2.7, "white", lw=1.2, radius=0.3, ec=RED)
text(8.9, 58.9, "VBUS          GND", size=11, weight="bold", color=RED)
text(8.9, 56.35, "C1  220 µF   +   C2  100 nF", size=11)
text(8.9, 54.85, "across 5 V and GND", size=10, color=MUTED)
text(8.9, 53.25, "USB-C: 5.1 kΩ on CC1 & CC2 to GND", size=8.8, color=MUTED)

# 5 V feed
line([(16.5, 58.9), (18.0, 58.9)], color=RED, lw=2.4)
dot(16.5, 58.9, RED, 0.2)
text(17.25, 59.85, "5 V", size=10, weight="bold", color=RED)

# ESP32  (wider so I/O labels stay inside the box)
rbox(18.0, 52.2, 38.0, 12.4, "#eff6ff", lw=1.9, ec=BLUE)
text(37.0, 63.15, "ESP32-C3  Super Mini", size=15, weight="bold", color=BLUE)
text(37.0, 61.5, "The brain  ·  5 V in, makes 3.3 V, hosts the website, reads voltages, stops each channel",
     size=9.3, color=MUTED)

items_l = [
    (RED,    "5 V pin",      "from the 5 V input"),
    (ORANGE, "3V3 out",      "to OLED, PCF8574, CD4051"),
    (MUTED,  "GND",          "common ground"),
]
items_r = [
    (GREEN,  "GPIO8  SDA",      "I²C data"),
    (GREEN,  "GPIO9  SCL",      "I²C clock"),
    (PURPLE, "GPIO0  ADC",      "mux COM + 100 nF"),
    (TEAL,   "GPIO1, 3, 4",     "mux select A, B, C"),
]
for i, (c, a, b) in enumerate(items_l):
    yy = 59.4 - i * 1.95
    text(19.3, yy, "●", size=10, color=c, ha="left")
    text(20.7, yy, a, size=11.2, weight="bold", color=c, ha="left")
    text(20.7, yy - 0.88, b, size=9.6, color=MUTED, ha="left")

for i, (c, a, b) in enumerate(items_r):
    yy = 59.55 - i * 1.55
    text(35.6, yy, "●", size=10, color=c, ha="left")
    text(37.0, yy, a, size=11.2, weight="bold", color=c, ha="left")
    text(46.4, yy, b, size=10, color=MUTED, ha="left")

text(37.0, 53.15, "4.7 kΩ pull-ups on SDA & SCL to 3.3 V  (GPIO8/9 stay HIGH at boot)",
     size=8.7, color=MUTED)

line([(16.5, 58.9), (18.0, 58.9)], color=RED, lw=2.4)
dot(18.0, 58.9, RED, 0.2)

# OLED + PCF  (shifted right to give the ESP32 room)
rbox(57.6, 58.35, 18.6, 6.25, "#f0fdf4", lw=1.8, ec=GREEN)
text(66.9, 63.35, "0.96\"  SSD1306 OLED", size=12.5, weight="bold", color=GREEN)
text(66.9, 61.85, "I²C  address  0x3C", size=11, color=MUTED)
text(66.9, 60.45, "GND  VDD (3.3 V)  SCK  SDA", size=10)
text(66.9, 59.15, "Shows all 6 cells on the screen", size=9.5, color=MUTED)

rbox(57.6, 52.2, 18.6, 5.7, "#f0fdf4", lw=1.8, ec=GREEN)
text(66.9, 56.8, "PCF8574  I/O expander", size=12.5, weight="bold", color=GREEN)
text(66.9, 55.35, "I²C  0x20    ·    VCC = 3.3 V", size=10.2, color=MUTED)
text(66.9, 53.95, "P0–P5  →  CE of channels 1–6", size=10.6, weight="bold")
text(66.9, 52.75, "P6, P7 spare  ·  default HIGH = on", size=9.1, color=MUTED)

# I2C ticks
line([(56.0, 61.5), (57.6, 61.5)], color=GREEN, lw=2.1)
line([(56.0, 55.1), (57.6, 55.1)], color=GREEN, lw=2.1)
line([(56.0, 55.1), (56.0, 61.5)], color=GREEN, lw=2.1)
text(56.15, 58.3, "I²C", size=8.8, weight="bold", color=GREEN, ha="left")

# How it behaves
rbox(77.6, 52.2, 21.1, 12.4, "#fffbeb", lw=1.8, ec="#b45309")
text(88.15, 63.2, "How it behaves", size=13.5, weight="bold", color="#92400e")
beh = (
    "Plug in a cell and it starts\n"
    "charging by itself.\n"
    "The ESP32 watches the voltage.\n"
    "At the stop voltage you set,\n"
    "it pulls that CE pin low and\n"
    "the TP4056 turns off.\n"
    "Set 3.7, 3.9, 4.1 V — whatever\n"
    "you need — on the ESP32’s own\n"
    "web page, from your phone.\n"
    "No internet.  It remembers."
)
ax.text(88.15, 61.85, beh, fontsize=10.0, fontweight="normal", color=INK,
        ha="center", va="top", zorder=5, fontfamily="DejaVu Sans",
        linespacing=1.18, clip_on=False)

# ===========================================================================
# MIDDLE: CD4051
# ===========================================================================
rbox(1.3, 33.6, 97.4, 17.3, "#faf5ff", lw=1.8, ec=PURPLE)

text(50, 49.5, "Voltage reading   —   one  CD4051  8-to-1 analog mux   (DIP-16 or SOIC-16)",
     size=15, weight="bold", color=PURPLE)
text(50, 47.55, "No ADS1115 modules.   The ESP32 ADC is good to about  ±0.05 V  after a simple software calibration.",
     size=11, color=MUTED)

# Y0-Y5
rbox(2.5, 35.0, 28.0, 11.2, "white", lw=1.35, radius=0.35, ec="#7c3aed")
text(16.5, 44.7, "Y0 – Y5    from each cell  B+", size=13, weight="bold", color=PURPLE)
text(16.5, 42.7, "100 kΩ / 100 kΩ  1% divider", size=12)
text(16.5, 40.85, "4.20 V  at the cell  →  2.10 V  at the mux", size=11)
text(16.5, 39.05, "safe for the 3.3 V chip", size=10.5, color=MUTED)
text(16.5, 37.15, "1N4148 clamp at each midpoint", size=11)
text(16.5, 35.7, "protects the mux if a cell is put in backwards", size=9.8, color=MUTED)

# CD4051 chip
rbox(35.0, 35.0, 30.0, 11.2, "white", lw=1.8, radius=0.35, ec=PURPLE)
text(50.0, 44.7, "CD4051", size=18, weight="bold", color=PURPLE)
text(50.0, 42.85, "VDD = 3.3 V     ·     VEE = VSS = GND     ·     INH = GND", size=10.8)
text(50.0, 40.85, "COM  →  ESP32  GPIO0  (ADC)   +  100 nF to GND", size=11.5, weight="bold", color=PURPLE)
text(50.0, 38.85, "Select  A, B, C  ←  GPIO  1, 3, 4", size=11.5, weight="bold", color=TEAL)
text(50.0, 37.0, "A is the least-significant bit", size=10, color=MUTED)
text(50.0, 35.7, "Y0=000 … Y7=111", size=10, color=MUTED)

arrow(30.5, 40.6, 35.0, 40.6, color=PURPLE, lw=1.7)
arrow(65.0, 42.2, 69.3, 42.2, color=PURPLE, lw=1.7)
arrow(65.0, 37.4, 69.3, 37.4, color=PURPLE, lw=1.7)

# Y6 Y7
rbox(69.3, 40.15, 28.1, 6.05, "white", lw=1.35, radius=0.35, ec="#7c3aed")
text(83.35, 44.85, "Y6    5 V input monitor", size=12.5, weight="bold", color=PURPLE)
text(83.35, 43.15, "20 kΩ / 10 kΩ  1% divider", size=11)
text(83.35, 41.5, "5 V  →  1.67 V   (under the ADC’s 2.5 V range)", size=10.3)

rbox(69.3, 35.0, 28.1, 4.75, "white", lw=1.35, radius=0.35, ec="#7c3aed")
text(83.35, 38.55, "Y7    board temperature", size=12.5, weight="bold", color=PURPLE)
text(83.35, 36.85, "3.3 V — 10 kΩ — Y7 — 10 kΩ NTC — GND", size=10.5)
text(83.35, 35.55, "can stop charging if the board gets too hot", size=9.8, color=MUTED)

# ===========================================================================
# BOTTOM: one channel + x5
# ===========================================================================
text(39.2, 32.15, "One charger channel, drawn in full    —    build this 6 times",
     size=15, weight="bold", color=TEAL)

rbox(1.3, 8.15, 74.4, 22.8, "#ecfdf5", lw=1.9, ec=TEAL)

text(13.5, 29.55, "CHANNEL  1  of  6", size=13.5, weight="bold", color=TEAL)

# 5V rail inside channel
line([(2.6, 30.3), (2.6, 27.7), (24.6, 27.7)], color=RED, lw=2.2)
dot(2.6, 30.3, RED, 0.16)
text(3.9, 28.55, "5 V", size=10.5, weight="bold", color=RED, ha="left")
line([(13.5, 27.7), (13.5, 26.85)], color=RED, lw=1.7)
dot(13.5, 27.7, RED, 0.14)

# TP4056
rbox(2.5, 9.0, 22.0, 17.85, "white", lw=1.7, radius=0.3, ec=NAVY)
text(13.5, 25.55, "TP4056    SOP-8", size=14, weight="bold", color=NAVY)
text(13.5, 24.15, "cheap, very common charger chip", size=9.5, color=MUTED)

pins = [
    ("1  TEMP",  "tie to GND"),
    ("2  PROG",  "2.4 kΩ to GND"),
    ("3  GND",   "ground"),
    ("4  VCC",   "5 V,  10 µF to GND"),
    ("5  BAT",   "MOSFET source,  10 µF to GND"),
    ("6  STDBY", "not connected  (no LEDs)"),
    ("7  CHRG",  "not connected  (no LEDs)"),
    ("8  CE",    "enable  —  see next box"),
]
for i, (a, b) in enumerate(pins):
    yy = 22.85 - i * 1.28
    text(3.3, yy, a, size=10.2, weight="bold", ha="left")
    text(10.4, yy, b, size=9.5, ha="left", color=MUTED)

text(13.5, 12.35, "I_charge  ≈  1200 / R_PROG", size=10, weight="bold")
text(13.5, 11.15, "2.4 kΩ  ≈  500 mA", size=10)
text(13.5, 9.7, "Solder the exposed pad from the back\nthrough a large via / hole", size=8.6, color=MUTED)

# CE box
rbox(26.0, 20.55, 23.4, 9.3, "white", lw=1.4, radius=0.3, ec=BLUE)
text(37.7, 28.65, "CE  —  to PCF8574  P0", size=12.5, weight="bold", color=BLUE)
text(37.7, 26.95, "10 kΩ pull-up to 3.3 V  (not 5 V)", size=10.8, weight="bold")
text(37.7, 25.4, "so the PCF8574 pins stay at 3.3 V.", size=10, color=MUTED)
text(37.7, 23.75, "PCF8574  P0  pulls CE low to stop.", size=10.5)
text(37.7, 22.1, "At power-up CE is high, so charging", size=10, color=MUTED)
text(37.7, 21.0, "starts as soon as a cell is plugged in.", size=10, color=MUTED)

# MOSFET + NPN gate control  (gate must NOT be tied to GND)
rbox(26.0, 9.0, 23.4, 10.9, "white", lw=1.4, radius=0.3, ec=AMBER)
text(37.7, 18.85, "AO3401  P-MOSFET   (SOT-23)", size=12, weight="bold", color=AMBER)
text(37.7, 17.45, "SOURCE  →  TP4056 BAT     DRAIN  →  cell B+", size=9.3)
text(37.7, 16.15, "GATE  →  100 kΩ to SOURCE  (OFF by default)", size=9.4, weight="bold")
text(37.7, 14.85, "Do not tie the gate to GND.", size=9.2, color=AMBER)
text(37.7, 13.45, "Qn  MMBT3904  NPN  (SOT-23)", size=10.5, weight="bold", color=AMBER)
text(37.7, 12.15, "C → gate    E → GND    B → 100 kΩ to cell B+", size=9.3)
text(37.7, 10.45, "Correct: NPN ON, gate at 0 V, P-FET ON.\nReversed or empty: NPN OFF, P-FET stays OFF.",
     size=8.8, color=MUTED)

# arrows from TP4056 to CE and MOSFET
arrow(24.5, 25.2, 26.0, 25.2, color=BLUE, lw=1.6)
arrow(24.5, 14.4, 26.0, 14.4, color=AMBER, lw=1.6)

# Cell
rbox(50.9, 15.55, 23.5, 14.3, "#fff7ed", lw=1.5, radius=0.3, ec="#c2410c")
text(62.65, 28.55, "18650 cell   (channel 1)", size=13, weight="bold", color="#c2410c")
text(62.65, 26.55, "B+   ←   MOSFET drain", size=12)
text(62.65, 24.75, "B−   =   board GND", size=12)
text(62.65, 22.55, "Sense divider  →  CD4051  Y0", size=11.2, weight="bold", color=PURPLE)
text(62.65, 20.75, "B+  —  100 kΩ  —  sense  —  100 kΩ  —  GND", size=10.3)
text(62.65, 19.0, "1N4148 from GND to the sense point", size=10.2)
text(62.65, 17.15, "This is how the ESP32 reads the cell.", size=9.7, color=MUTED)

arrow(49.4, 22.6, 50.9, 22.6, color="#c2410c", lw=1.6)


# leftover space under the cell, inside the green box: a tiny current/orientation reminder
rbox(50.9, 9.0, 23.5, 6.0, "white", lw=1.2, radius=0.3, ec="#94a3b8")
text(62.65, 13.7, "Why the old gate-to-GND wiring failed", size=9.8, weight="bold", color=AMBER)
text(62.65, 12.2, "Gate to GND turns the P-FET ON whenever", size=8.8)
text(62.65, 11.1, "BAT is ~4.2 V — even if the cell is reversed.", size=8.8)
text(62.65, 9.7, "Body diode: anode at DRAIN (B+), cathode at BAT.\nIt blocks a reversed cell only when the FET is OFF.",
     size=8.5, color=MUTED)

# Channels 2-6
rbox(76.5, 8.15, 22.2, 22.8, "#f8fafc", lw=1.8, ec=NAVY)
text(87.6, 29.55, "Channels  2 – 6", size=14, weight="bold", color=NAVY)
text(87.6, 27.85, "identical to channel 1", size=11, color=MUTED)

ch_map = [
    ("CH 2", "CE  ←  P1", "sense  →  Y1"),
    ("CH 3", "CE  ←  P2", "sense  →  Y2"),
    ("CH 4", "CE  ←  P3", "sense  →  Y3"),
    ("CH 5", "CE  ←  P4", "sense  →  Y4"),
    ("CH 6", "CE  ←  P5", "sense  →  Y5"),
]
for i, (ch, p, y) in enumerate(ch_map):
    yy = 25.35 - i * 2.85
    rbox(77.8, yy - 1.1, 19.6, 2.4, "white", lw=1.15, radius=0.28, ec="#64748b")
    text(79.3, yy, ch, size=12, weight="bold", ha="left", color=TEAL)
    text(84.55, yy, p, size=9.8, ha="center", color=BLUE)
    text(96.0, yy, y, size=9.8, ha="right", color=PURPLE)

text(87.6, 10.15, "Each slot: TP4056, AO3401, MMBT3904,\n100 k / 100 k divider and a clamp.",
     size=9.5, color=MUTED)

# ===========================================================================
# NOTES
# ===========================================================================
rbox(1.3, 0.45, 97.4, 7.1, "#f8fafc", lw=1.3, radius=0.35, ec="#94a3b8")
text(50, 6.45, "All parts are cheap and hand-solderable:  SOP-8,  SOT-23,  0805 or 1206,  DIP-16.    OLED and the ESP32 are ready-made modules; PCF8574 is an SOIC-16 chip.",
     size=10.8, weight="bold", color=NAVY)

text(50, 4.55,
     "Charge current:  I ≈ 1200 / R_PROG.   2.4 kΩ ≈ 500 mA per cell.   Six cells at 500 mA need a 5 V supply of about 3 A.   "
     "A 1 A USB supply only supports ≈ 160 mA each — use e.g. 7.5 kΩ.",
     size=10.3, color=INK)
text(50, 2.85,
     "CE pull-ups go to 3.3 V, not 5 V, to protect the PCF8574.    Mux select is GPIO 1, 3 and 4  "
     "(GPIO 2, 8 and 9 are strapping pins; 8 and 9 are I²C and stay HIGH through the 4.7 kΩ pull-ups).",
     size=10.3, color=INK)
text(50, 1.2,
     "Reverse protection: the P-FET gate is pulled to BAT (OFF) until an NPN sees a positive cell at B+.   "
     "Never charge cells that are still wired together in a series pack.   Accuracy about  ±0.05 V, calibrated in software.",
     size=10.0, color=INK)

fig.subplots_adjust(left=0.015, right=0.985, top=0.985, bottom=0.012)
fig.savefig(OUT, dpi=170, facecolor="white", edgecolor="none")
print("wrote", OUT)
