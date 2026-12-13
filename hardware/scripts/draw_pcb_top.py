#!/usr/bin/env python3
"""To-scale top-side placement drawing for the 6-channel charger PCB."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, FancyArrow, Polygon, Wedge, Arc, Ellipse
from matplotlib.lines import Line2D
import matplotlib.patheffects as pe

OUT = Path("/workspace/charger6/pcb_top_layout.png")

# Board size (mm) — under the 76.2 x 101.6 mm max
W, H = 74.0, 98.0   # 2.91 in x 3.86 in

PCB = "#1E6B3A"
PCB_EDGE = "#0A3D1E"
SILK = "#F4F1E8"
PAD = "#D7B356"
PAD_HOLE = "#1A1A1A"
COPPER = "#C4A035"
IC = "#1C1C1C"
IC_PIN = "#C9C4B0"
RES = "#C4A574"       # 0805 ceramic body
RES_END = "#D8D2C4"
SOT = "#151515"
TERM = "#C62828"
TERM_BODY = "#D32F2F"
TERM_EDGE = "#8B1515"
TERM_WELL = "#8E1B1B"
JACK = "#2A2A2A"
JACK_HOLE = "#111111"
PTC = "#C9A227"
TVS = "#1A1A1A"
EL_SLV = "#222222"
EL_TOP = "#C5C5C5"
OLED_BEZ = "#111111"
OLED_GLASS = "#0B1C3A"
BTN = "#333333"
ESP = "#1A1A1C"
ESP_USB = "#C0C0C0"
VIA = "#C9A227"
CER = "#E8E0C8"       # TH ceramic

fig, ax = plt.subplots(figsize=(11.2, 14.2), dpi=160)
# margins for dimension arrows
ax.set_xlim(-16, W + 16)
ax.set_ylim(-18, H + 16)
ax.set_aspect("equal")
ax.axis("off")
fig.patch.set_facecolor("#F3F0E8")
ax.set_facecolor("#F3F0E8")


def silk(x, y, s, size=6.5, ha="center", va="center", color=SILK, weight="bold", rot=0, z=8):
    ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, rotation=rot,
            fontweight=weight, fontfamily="DejaVu Sans", zorder=z, clip_on=False)


def rect(x, y, w, h, fc, ec="#111", lw=0.5, z=3, radius=0):
    if radius:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={radius}",
                                    facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z))
    else:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z))


def hole(x, y, r=0.45, z=6):
    ax.add_patch(Circle((x, y), r + 0.35, facecolor=PAD, edgecolor="#8A7018", lw=0.3, zorder=z))
    ax.add_patch(Circle((x, y), r, facecolor="#0E0E0E", edgecolor="none", zorder=z + 1))


# ---------------------------------------------------------------------------
# Board
# ---------------------------------------------------------------------------
# slight outer copper edge
ax.add_patch(FancyBboxPatch((-0.6, -0.6), W + 1.2, H + 1.2,
                            boxstyle="round,pad=0,rounding_size=1.6",
                            facecolor="#0C4A24", edgecolor="#083318", lw=1.2, zorder=1))
ax.add_patch(FancyBboxPatch((0, 0), W, H,
                            boxstyle="round,pad=0,rounding_size=1.4",
                            facecolor=PCB, edgecolor=PCB_EDGE, lw=1.4, zorder=2))

# faint mounting holes in corners (optional, 3.2mm)
for mx, my in [(3.5, 3.5), (W - 3.5, 3.5), (3.5, H - 3.5), (W - 3.5, H - 3.5)]:
    # skip if they collide with parts — ESP/OLED/jack may overlap.
    pass  # we'll add only if clear; skip to avoid collisions

silk(22.0, H - 1.15, "6-CH 18650 CHARGER", size=5.5, weight="bold")

# ---------------------------------------------------------------------------
# Helpers for parts
# ---------------------------------------------------------------------------
def ic_body(x, y, w, h, name, ref, pin_l=0.7, pin_n_long=8, pin_n_short=None, via=False):
    """Draw an IC at lower-left (x,y), size w x h including pin overhang.
    Pins on the long sides (left/right if h>w? we put pins on left and right).
    w = width (x), h = height (y). Pins on left and right edges.
    """
    # body slightly inset
    bw, bh = w - 2 * pin_l, h
    bx, by = x + pin_l, y
    # pins
    n = pin_n_long
    py0 = y + 0.6
    span = h - 1.2
    for i in range(n):
        py = py0 + (span * i / (n - 1) if n > 1 else 0) - 0.22
        rect(x, py, pin_l, 0.44, IC_PIN, "#888", 0.2, z=4)
        rect(x + w - pin_l, py, pin_l, 0.44, IC_PIN, "#888", 0.2, z=4)
    rect(bx, by, bw, bh, IC, "#000", 0.4, z=5, radius=0.15)
    # pin-1 notch
    ax.add_patch(Wedge((bx + 0.55, by + bh - 0.15), 0.45, 180, 360,
                       facecolor="#444", edgecolor="none", zorder=6))
    silk(bx + bw / 2, by + bh / 2 + 0.55, name, size=4.4, weight="bold")
    silk(bx + bw / 2, by + bh / 2 - 0.7, ref, size=4.2, weight="normal")
    if via:
        ax.add_patch(Circle((bx + bw / 2, by + 1.05), 0.55, facecolor=VIA, edgecolor="#7A5A10", lw=0.3, zorder=6))
        ax.add_patch(Circle((bx + bw / 2, by + 1.05), 0.22, facecolor="#0E0E0E", edgecolor="none", zorder=7))
        silk(bx + bw / 2, by + 1.9, "EP", size=3.2, weight="normal")


def sot23(x, y, ref, rot=0):
    """SOT-23 approx 2.9 x 2.4 mm, lower-left. Pins: 2 along bottom (G,S) 1 top (D) if rot=0, body 2.4 x 2.1."""
    w, h = 2.9, 2.4
    rect(x + 0.35, y + 0.15, 2.2, 2.1, SOT, "#000", 0.3, z=5, radius=0.12)
    # three pads
    rect(x, y, 0.7, 0.7, PAD, "#8A7018", 0.2, z=4)
    rect(x + 2.2, y, 0.7, 0.7, PAD, "#8A7018", 0.2, z=4)
    rect(x + 1.1, y + 1.7, 0.7, 0.7, PAD, "#8A7018", 0.2, z=4)
    silk(x + 1.45, y + 1.15, ref, size=3.6, weight="bold")


def r0805(x, y, ref, vertical=False):
    if vertical:
        w, h = 1.25, 2.0
        rect(x, y, w, 0.35, RES_END, "#999", 0.2, z=4)
        rect(x, y + h - 0.35, w, 0.35, RES_END, "#999", 0.2, z=4)
        rect(x, y + 0.3, w, h - 0.6, RES, "#6B4E2E", 0.25, z=5)
        silk(x + w / 2, y + h / 2, ref, size=3.1, rot=90, weight="normal")
    else:
        w, h = 2.0, 1.25
        rect(x, y, 0.35, h, RES_END, "#999", 0.2, z=4)
        rect(x + w - 0.35, y, 0.35, h, RES_END, "#999", 0.2, z=4)
        rect(x + 0.3, y, w - 0.6, h, RES, "#6B4E2E", 0.25, z=5)
        silk(x + w / 2, y + h / 2, ref, size=3.1, weight="normal")


def terminal_block(x, y, side, ch):
    """KF301-2P (red): 2-pin, 5.0 mm pitch, straight pins.
    Top-view body 10 mm (along edge) x 7.5 mm (into the board).
    Wire entry faces the board edge (left if side='L', right if side='R').
    (x, y) is the lower-left of the body. Low-y pin is −, high-y pin is +.
    Channel and polarity labels are white silkscreen ON the board,
    just inward of the block, next to the matching pin.
    """
    length, depth = 10.0, 7.5   # along edge, into board
    pitch = 5.0
    w, h = depth, length
    # red housing
    rect(x, y, w, h, TERM_BODY, TERM_EDGE, 0.7, z=5, radius=0.25)
    # slightly darker inner recess
    rect(x + 0.35, y + 0.35, w - 0.7, h - 0.7, "#C12626", "none", 0, z=5)
    # wire-entry openings on the outer edge
    if side == "L":
        ex = x - 0.15
    else:
        ex = x + w - 1.35
    for i in range(2):
        ey = y + 1.55 + i * pitch
        rect(ex, ey, 1.5, 1.9, "#1A0A0A", "#4A1010", 0.25, z=6, radius=0.15)
    # two metal screws, 5.0 mm pitch, centered in the 10 mm body
    for i in range(2):
        cy = y + 2.5 + i * pitch
        cx = x + w / 2
        ax.add_patch(Circle((cx, cy), 1.55, facecolor=TERM_WELL, edgecolor="#6A1010", lw=0.35, zorder=6))
        ax.add_patch(Circle((cx, cy), 1.18, facecolor="#D0D0D0", edgecolor="#555555", lw=0.35, zorder=7))
        ax.add_patch(Circle((cx, cy), 0.88, facecolor="#B0B0B0", edgecolor="none", zorder=8))
        # screwdriver slot
        rect(cx - 0.9, cy - 0.16, 1.8, 0.32, "#333333", "none", 0, z=9)

    # White silkscreen ON the green board, inward of the terminal.
    # CHn sits just above the block (in the inter-channel gap, still on the PCB);
    # + and − sit immediately beside the matching pins.
    if side == "L":
        lx = x + w + 1.25          # ~8.75 mm, on the board
        # CHn in the green just inward of the block, above the + pin
        silk(x + w + 2.3, y + h + 1.55, f"CH{ch}", size=9.5, ha="center",
             color=SILK, weight="bold", z=8)
        silk(lx, y + 2.5 + pitch, "+", size=11.5, ha="left", color=SILK, weight="bold", z=8)
        silk(lx, y + 2.5, "−", size=13.0, ha="left", color=SILK, weight="bold", z=8)
    else:
        lx = x - 1.25
        silk(x - 2.3, y + h + 1.55, f"CH{ch}", size=9.5, ha="center",
             color=SILK, weight="bold", z=8)
        silk(lx, y + 2.5 + pitch, "+", size=11.5, ha="right", color=SILK, weight="bold", z=8)
        silk(lx, y + 2.5, "−", size=13.0, ha="right", color=SILK, weight="bold", z=8)


def th_ceramic(x, y, ref):
    """Radial 10uF TH ceramic, ~5.5 x 5 mm body, 5.08 mm lead pitch, top view."""
    rect(x, y, 5.6, 4.2, CER, "#8A8048", 0.4, z=5, radius=0.4)
    hole(x + 1.3, y + 2.1, 0.4)
    hole(x + 4.3, y + 2.1, 0.4)
    silk(x + 2.8, y + 2.1, "10µF", size=3.6, color="#333", weight="bold")
    silk(x + 2.8, y - 1.15, ref, size=4.0)


# ---------------------------------------------------------------------------
# TOP: power input  (opening of jack faces UP / off the top edge)
# ---------------------------------------------------------------------------
# Jack DC-005: 9.0 mm wide x 14.2 mm deep, at top edge, left
# Pins from BOOMELE/LCSC C16214 datasheet (front face at top edge, centerline x=8.0)
jx, jw, jd = 3.5, 9.0, 14.2
jy = H - jd
rect(jx, jy, jw, jd, JACK, "#000", 0.6, z=5, radius=0.3)
# barrel opening at the top edge
ax.add_patch(Circle((jx + jw / 2, H + 0.15), 3.2, facecolor="#3A3A3A", edgecolor="#111", lw=0.5, zorder=6, clip_on=False))
ax.add_patch(Circle((jx + jw / 2, H + 0.15), 2.15, facecolor="#0A0A0A", edgecolor="#888", lw=0.4, zorder=7, clip_on=False))
ax.add_patch(Circle((jx + jw / 2, H + 0.15), 0.7, facecolor="#CCCCCC", edgecolor="none", zorder=8, clip_on=False))
# three blade-lug slots (drawing is Y-up, front face at y=H)
# tip/+ at (8.0, H-13.80), sleeve at (12.60, H-10.80), switch at (8.0, H-7.50)
cx = jx + jw / 2  # 8.0
for (px, py, w, h) in (
    (cx, H - 13.80, 1.5, 0.5),       # pin 1 tip, slot 3.0 x 1.0 across X
    (cx + 4.60, H - 10.80, 0.4, 1.5),  # pin 2 sleeve, slot 0.8 x 3.0 along Y
    (cx, H - 7.50, 1.5, 0.5),        # pin 3 switch
):
    ax.add_patch(Ellipse((px, py), w, h, facecolor="#111", edgecolor="none", zorder=8))
silk(jx + jw / 2, jy + 2.0, "DC-005", size=4.4)
silk(jx + jw / 2, jy - 1.35, "J1  5.5×2.1", size=4.6)
silk(jx + jw / 2, H + 4.0, "5 V IN", size=6.0, color="#1A1A1A", weight="bold")

# PTC JK30-250: disk Ø13.2 mm max, thickness 3.0 mm, lead pitch 5.1 mm
# Standing radial: top view is 13.2 x 3.0, but that's hard to see; draw the disk face-on
# slightly rotated standing — show as 13.2 mm along X, 3.8 mm thick with leads.
px, py = 15.5, H - 8.0
# body seen from top as a flattened disk: I'll draw a 13.2 x 3.8 rounded bar (edge-on is accurate)
# but edge-on is skinny; draw a yellow disk of d=13.2 sitting with leads, slightly face-tilted for readability
# Use realistic edge-on with a small visible disk: 13.2 long, 3.5 thick, label beside it.
rect(px, py, 13.2, 3.5, PTC, "#7A5E10", 0.5, z=5, radius=1.5)
hole(px + 4.05, py - 1.3, 0.4)
hole(px + 9.15, py - 1.3, 0.4)
silk(px + 6.6, py + 1.75, "JK30-250", size=4.0, color="#222", weight="bold")
silk(px + 6.6, py - 2.55, "F1  PTC  2.5 A", size=4.4)

# SMBJ5.0A  SMB  ~5.4 x 3.6 mm
sx, sy = 31.0, H - 8.0
rect(sx, sy, 5.4, 3.6, TVS, "#000", 0.4, z=5, radius=0.2)
rect(sx, sy + 0.6, 0.7, 2.4, PAD, "#8A7018", 0.2, z=6)
rect(sx + 4.7, sy + 0.6, 0.7, 2.4, PAD, "#8A7018", 0.2, z=6)
silk(sx + 2.7, sy + 1.8, "TVS", size=4.0, weight="bold")
silk(sx + 2.7, sy - 1.5, "D1  SMBJ5.0A", size=4.2)

# 220uF radial Ø6.3 mm
ex, ey = 39.5, H - 9.4
ax.add_patch(Circle((ex + 3.15, ey + 3.15), 3.15, facecolor=EL_SLV, edgecolor="#000", lw=0.5, zorder=5))
ax.add_patch(Circle((ex + 3.15, ey + 3.15), 2.2, facecolor=EL_TOP, edgecolor="#888", lw=0.3, zorder=6))
# polarity stripe
rect(ex + 0.15, ey + 0.7, 0.7, 4.9, "#888", "none", 0, z=7)
hole(ex + 1.9, ey - 0.2, 0.4)
hole(ex + 4.4, ey - 0.2, 0.4)
silk(ex + 3.15, ey + 3.15, "+", size=5.5, color="#111", weight="bold")
silk(ex + 3.15, ey - 2.4, "C1  220µF", size=4.4)

# ---------------------------------------------------------------------------
# Terminal blocks  (4-pin 5.0 mm, one per 2 cells)
# Left: CH1+CH2    Right: CH4+CH5    Top-right: CH3+CH6
# ---------------------------------------------------------------------------
# Channel vertical bands:
# After power row (~16 mm) and before bottom modules (~29 mm)
# Channel area y = 31 .. 81.5   (50.5 mm)  → 3 slots of ~16.8 mm
CH_TOP = 81.0
CH_H = 16.4
# CH1 / CH4 at top, then 2, then 3 / 6 at bottom of this band

# Six 2-pin 5.0 mm terminals, one per cell, aligned with each channel.
# Low-y pin = −, high-y pin = +  (labels are also drawn by terminal_block).
# Channel slot bottoms: y1 (CH1/4), y2 (CH2/5), y3 (CH3/6); each slot is CH_H tall.
TB_H = 10.5
TB_D = 11.0

# ---------------------------------------------------------------------------
# One channel group
# ---------------------------------------------------------------------------
def channel(x, y, n, mirror=False):
    """Place CH n parts. (x,y) is lower-left of a 18.5 x 15.8 mm cluster.
    If mirror=True (right side), parts are placed right-to-left so they sit next to the right terminal.
    """
    # silkscreen box
    rect(x - 0.3, y - 0.3, 18.8, 16.2, "none", SILK, 0.45, z=4)
    silk(x + (15.2 if not mirror else 3.4), y + 15.25, f"CH{n}", size=11.5, weight="bold")

    if not mirror:
        # TP4056 SOP-8 including pins ~ 6.0 x 5.0, long axis vertical (h=6)
        # actually SOP-8: 6.0 wide (with pins) x 5.0 tall if pins left/right and body 3.9 x 4.9
        ic_body(x + 0.2, y + 8.4, 6.0, 5.8, "TP4056", f"U{n}", pin_l=0.7, pin_n_long=4, via=True)
        sot23(x + 7.0, y + 11.6, f"Q{n}")       # AO3401
        sot23(x + 7.0, y + 8.4, f"QN{n}")       # MMBT3904
        silk(x + 11.6, y + 13.0, "3401", size=3.3, ha="left", weight="normal")
        silk(x + 11.6, y + 9.8, "3904", size=3.3, ha="left", weight="normal")
        # 6x 0805
        # row: PROG, Rgs, Rb
        r0805(x + 0.3, y + 5.6, f"RP{n}")
        r0805(x + 2.7, y + 5.6, f"RGS{n}")
        r0805(x + 5.1, y + 5.6, f"RB{n}")
        r0805(x + 0.3, y + 3.6, f"RH{n}")
        r0805(x + 2.7, y + 3.6, f"RL{n}")
        r0805(x + 5.1, y + 3.6, f"RCE{n}")
    else:
        # cluster aligned to the right of the box
        ic_body(x + 12.4, y + 8.4, 6.0, 5.8, "TP4056", f"U{n}", pin_l=0.7, pin_n_long=4, via=True)
        sot23(x + 8.8, y + 11.6, f"Q{n}")
        sot23(x + 8.8, y + 8.4, f"QN{n}")
        silk(x + 8.4, y + 13.0, "3401", size=3.3, ha="right", weight="normal")
        silk(x + 8.4, y + 9.8, "3904", size=3.3, ha="right", weight="normal")
        r0805(x + 16.2, y + 5.6, f"RP{n}")
        r0805(x + 13.8, y + 5.6, f"RGS{n}")
        r0805(x + 11.4, y + 5.6, f"RB{n}")
        r0805(x + 16.2, y + 3.6, f"RH{n}")
        r0805(x + 13.8, y + 3.6, f"RL{n}")
        r0805(x + 11.4, y + 3.6, f"RCE{n}")


# Left column starts after the 10.5 mm terminal
LX = 12.2
RX = W - 12.2 - 18.5  # 43.3 if W=74
# y bottoms of CH1, CH2, CH3
y1 = CH_TOP - CH_H
y2 = y1 - CH_H
y3 = y2 - CH_H

channel(LX, y1 + 0.3, 1, False)
channel(LX, y2 + 0.3, 2, False)
channel(LX, y3 + 0.3, 3, False)
channel(RX, y1 + 0.3, 4, True)
channel(RX, y2 + 0.3, 5, True)
channel(RX, y3 + 0.3, 6, True)

def _tb_y(slot_y):
    """Center a 10 mm KF301-2P in a ~16.2 mm channel slot (slot_y is the channel box bottom)."""
    return slot_y + 0.3 + (16.2 - 10.0) / 2

# 3 on the left edge (CH1–CH3), 3 on the right (CH4–CH6), aligned with each channel
# body is 7.5 mm deep, wire entry faces the outer edge
terminal_block(0.0,        _tb_y(y1), "L", 1)
terminal_block(0.0,        _tb_y(y2), "L", 2)
terminal_block(0.0,        _tb_y(y3), "L", 3)
terminal_block(W - 7.5,    _tb_y(y1), "R", 4)
terminal_block(W - 7.5,    _tb_y(y2), "R", 5)
terminal_block(W - 7.5,    _tb_y(y3), "R", 6)

# Shared 10uF TH ceramics — one per pair
# C12 between CH1 and CH2 on the left, just inside the terminal / at the gap

# ---------------------------------------------------------------------------
# MIDDLE: CD4051BNSR and PCF8574
# SO-16 NS: 10.3 x 7.8 overall (pins L/R) — body 10.3 x 5.3
# SOIC-16 300 mil: 10.3 x 10.3 overall — body 10.3 x 7.5
# Place in the center column, stacked.
# ---------------------------------------------------------------------------
MX = W / 2 - 4.0  # IC width ~8-10, center them
# available middle x: LX+18.8=31.0 to RX=43.3  → 12.3 mm. Tight!
# SO-16 NS with pins L/R: width = 7.8 mm, height (length) = 10.3 mm. Fits in 12.3 mm.
# SOIC-16 300mil with pins L/R: width = 10.3 mm, just fits.

# Recheck RX: W=74, RX = 74-12.2-18.5 = 43.3. Middle gap = 43.3 - (12.2+18.8) = 12.3 mm.
# PCF8574 SOIC-16 300mil is 10.3 mm wide with pins. OK with 1 mm silk clearance.

# Place ICs vertically (package length along Y)
# CD4051 NS: w=7.8, h=10.3
# PCF8574: w=10.3, h=10.3

cd_w, cd_h = 7.8, 10.3
pcf_w, pcf_h = 10.3, 10.3
# center of middle gap
mid_cx = (LX + 18.5 + RX) / 2  # 12.2+18.5=30.7, RX=43.3, mid=37.0

ic_body(mid_cx - cd_w / 2, y1 + 2.8, cd_w, cd_h, "CD4051", "U7", pin_l=1.15, pin_n_long=8)
ic_body(mid_cx - pcf_w / 2, y2 + 2.0, pcf_w, pcf_h, "PCF8574", "U8", pin_l=1.35, pin_n_long=8)

# Shared 10 uF TH ceramics stacked in the open mid gap between CH3 and CH6
th_ceramic(mid_cx - 8.8, y3 + 5.5, "C12")
th_ceramic(mid_cx - 2.8, y3 + 5.5, "C45")
th_ceramic(mid_cx + 3.2, y3 + 5.5, "C36")

# 4.7k pull-ups + 100nF near the ICs (in the remaining mid gap around them)
# Place two 0805 under/beside U7
r0805(mid_cx - 2.2, y1 + 0.9, "RPU1")
r0805(mid_cx + 0.3, y1 + 0.9, "RPU2")
silk(mid_cx, y1 + 0.15, "4.7k I²C", size=3.4, weight="normal")

# 100nF 0805 near U7 and U8
r0805_cap = r0805  # same body, we'll tint? keep beige and label C
# draw as 0805 but slightly different label
def c0805(x, y, ref):
    w, h = 2.0, 1.25
    rect(x, y, w, h, "#3A5F3A", "#1A3A1A", 0.25, z=5, radius=0.1)
    silk(x + w / 2, y + h / 2, ref, size=3.0, weight="normal")

c0805(mid_cx - 2.2, y2 + 0.5, "C3")
c0805(mid_cx + 0.3, y2 + 0.5, "C4")
silk(mid_cx, y2 - 0.25, "100nF", size=3.4, weight="normal")
# one more 100nF near ESP 5V later — C2 on the 5V rail near the jack
c0805(39.0, H - 13.2, "C2")
silk(42.2, H - 12.6, "100nF", size=3.4, ha="left", weight="normal")

# ---------------------------------------------------------------------------
# BOTTOM ROW: OLED, buttons, ESP32-C3
# ---------------------------------------------------------------------------
# 0.96" SSD1306 OLED module, 27 x 27 mm, bottom-left.
# Drawn to match a typical listing photo: blue PCB, glass nearly full width,
# black active area, 4-pin header at the top (GND VDD SCK SDA), corner holes,
# gold FPC ribbon and small parts at the bottom.
ox, oy = 2.2, 1.6
ow, oh = 27.0, 27.0
OLED_PCB = "#0C3A8F"
OLED_PCB_E = "#071E52"
rect(ox, oy, ow, oh, OLED_PCB, OLED_PCB_E, 0.55, z=5, radius=0.3)

# four corner mounting holes
hm = 1.65
for hx, hy in ((ox + hm, oy + hm), (ox + ow - hm, oy + hm),
               (ox + hm, oy + oh - hm), (ox + ow - hm, oy + oh - hm)):
    ax.add_patch(Circle((hx, hy), 1.15, facecolor="#D7B356", edgecolor="#8A7018", lw=0.3, zorder=7))
    ax.add_patch(Circle((hx, hy), 0.7, facecolor="#0E0E0E", edgecolor="none", zorder=8))

# 4-pin 2.54 mm header at the TOP of the module (toward the channels)
pitch = 2.54
pin_labs = ["GND", "VDD", "SCK", "SDA"]
pin0 = ox + ow / 2 - 1.5 * pitch
hdr_y = oy + oh - 2.5
rect(pin0 - 1.15, hdr_y, 3 * pitch + 2.3, 2.4, "#1A1A1A", "#000", 0.3, z=8, radius=0.1)
for i, lab in enumerate(pin_labs):
    px = pin0 + i * pitch
    # silver pin in the black housing
    ax.add_patch(Circle((px, hdr_y + 1.2), 0.36, facecolor="#D8D8D8", edgecolor="#555", lw=0.2, zorder=9))
    # labels on the blue PCB just below the header
    silk(px, hdr_y - 1.05, lab, size=3.2, color="#F4F1E8", weight="bold")

# Glass panel: nearly the full module width, sitting just below the pin labels
gx = ox + 0.5
gw = ow - 1.0
gy = oy + 5.15
gh = (hdr_y - 2.15) - gy
# metallic / glass edge
rect(gx, gy, gw, gh, "#2A2E36", "#9AA0A8", 0.6, z=6, radius=0.15)
# inner glass (dark smoky, not a small blue window)
rect(gx + 0.3, gy + 0.3, gw - 0.6, gh - 0.6, "#161A22", "none", 0, z=6)
# faint top reflection so it reads as glass
rect(gx + 0.8, gy + gh - 1.15, gw - 1.6, 0.4, "#3E4654", "none", 0, z=7)

# Black 128x64 active area (~21.7 x 10.9 mm), centered, toward the top of the glass
aw, ah = 21.7, 10.9
axx = gx + (gw - aw) / 2
ayy = gy + gh - 2.2 - ah
rect(axx, ayy, aw, ah, "#050506", "#0A0A0A", 0.25, z=7, radius=0.1)

# COG bond / trace strip along the bottom of the glass
rect(gx + 1.8, gy + 1.55, gw - 3.6, 1.7, "#0C0C10", "none", 0, z=7)
for i in range(16):
    fx = gx + 2.6 + i * ((gw - 5.2) / 15)
    rect(fx, gy + 1.65, 0.28, 1.35, "#C4A04A", "none", 0, z=8)

# Gold-brown FPC ribbon folding from the glass onto the PCB below
rib_y = oy + 2.2
rib_h = gy - rib_y + 0.25
rect(ox + 5.4, rib_y, 16.2, rib_h, "#C6A05A", "#8A6A30", 0.3, z=6, radius=0.12)
for i in range(10):
    fx = ox + 6.4 + i * 1.4
    rect(fx, rib_y + 0.2, 0.7, min(1.35, rib_h - 0.35), "#E6C86A", "none", 0, z=7)

# Small passives on the blue PCB at the bottom, between the corner holes and the ribbon
rect(ox + 3.3, oy + 2.35, 1.3, 0.8, "#F0E6C8", "#888", 0.2, z=7)
rect(ox + 22.4, oy + 2.35, 1.3, 0.8, "#F0E6C8", "#888", 0.2, z=7)
rect(ox + 3.3, oy + 3.4, 1.6, 1.2, "#111111", "#000", 0.2, z=7)

silk(ox + ow / 2, oy - 1.3, "U10  SSD1306  0.96\"  27×27 mm", size=4.6)

# ESP32-C3 Super Mini  18 mm wide x 22.5 mm tall, USB-C at/over the bottom edge
ew, eh = 18.0, 22.5
ex0 = W - 2.0 - ew   # 54.0
ey0 = -0.8            # USB slightly over the bottom edge
rect(ex0, ey0, ew, eh, ESP, "#000", 0.6, z=5, radius=0.35)
# castellated pads along left and right (7-8 per side)
for i in range(8):
    py = ey0 + 3.0 + i * 2.2
    rect(ex0 - 0.6, py, 1.2, 1.0, PAD, "#8A7018", 0.2, z=6)
    rect(ex0 + ew - 0.6, py, 1.2, 1.0, PAD, "#8A7018", 0.2, z=6)
# USB-C over the bottom edge
usb_w, usb_h = 8.0, 3.2
rect(ex0 + (ew - usb_w) / 2, ey0 - 0.4, usb_w, usb_h, ESP_USB, "#555", 0.4, z=7, radius=0.4)
ax.add_patch(FancyBboxPatch((ex0 + (ew - usb_w) / 2 + 0.7, ey0 - 0.15), usb_w - 1.4, 1.5,
                            boxstyle="round,pad=0,rounding_size=0.4",
                            facecolor="#111", edgecolor="none", zorder=8))
silk(ex0 + ew / 2, ey0 + eh / 2 + 2.2, "ESP32-C3", size=5.6, color="#EEE", weight="bold")
silk(ex0 + ew / 2, ey0 + eh / 2 - 0.2, "Super Mini", size=4.4, color="#CCC", weight="normal")
silk(ex0 + ew / 2, ey0 + eh / 2 - 2.4, "5V pin from jack", size=3.4, color="#BBB", weight="normal")
silk(ex0 + ew / 2, ey0 + eh / 2 - 4.0, "3V3 → OLED, U7, U8", size=3.4, color="#BBB", weight="normal")
silk(ex0 + ew / 2, ey0 + eh + 1.25, "U9  22.5×18 mm", size=4.6)
silk(ex0 + ew / 2, ey0 - 2.6, "USB-C  ↓", size=5.0, color="#1A1A1A", weight="bold")

# Two 6x6 mm TH tactile buttons between OLED and ESP32
# OLED ends at 2.2+27=29.2, ESP starts at 54.  Gap = 24.8 mm. Two 6mm + labels fit.
def button(x, y, name, sub):
    rect(x, y, 6.0, 6.0, "#2C2C2C", "#111", 0.5, z=5, radius=0.3)
    ax.add_patch(Circle((x + 3, y + 3), 1.7, facecolor="#4A4A4A", edgecolor="#222", lw=0.4, zorder=6))
    # 4 TH pins typical
    hole(x + 1.0, y + 1.0, 0.35)
    hole(x + 5.0, y + 1.0, 0.35)
    hole(x + 1.0, y + 5.0, 0.35)
    hole(x + 5.0, y + 5.0, 0.35)
    silk(x + 3, y + 7.3, name, size=5.5, weight="bold")
    silk(x + 3, y - 1.35, sub, size=3.5, weight="normal")

# Place buttons in the gap, vertically centered with a bit of air
button(32.0, 12.5, "SELECT", "cycle cells")
button(42.5, 12.5, "SET", "3.5–4.2 V, 0.1 V")
silk(40.2, 22.2, "SW1               SW2", size=4.4, weight="normal")

# ---------------------------------------------------------------------------
# Dimension arrows
# ---------------------------------------------------------------------------
def dim_h(x0, x1, y, label, side="down"):
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="<->", color="#222", lw=0.9), zorder=9, clip_on=False)
    ax.plot([x0, x0], [y - 1.2, y + 1.2], color="#222", lw=0.8, clip_on=False)
    ax.plot([x1, x1], [y - 1.2, y + 1.2], color="#222", lw=0.8, clip_on=False)
    silk((x0 + x1) / 2, y - 2.6 if side == "down" else y + 2.2, label, size=8.0, color="#111", weight="bold")

def dim_v(y0, y1, x, label, side="left"):
    ax.annotate("", xy=(x, y1), xytext=(x, y0),
                arrowprops=dict(arrowstyle="<->", color="#222", lw=0.9), zorder=9, clip_on=False)
    ax.plot([x - 1.2, x + 1.2], [y0, y0], color="#222", lw=0.8, clip_on=False)
    ax.plot([x - 1.2, x + 1.2], [y1, y1], color="#222", lw=0.8, clip_on=False)
    silk(x - 3.4 if side == "left" else x + 3.4, (y0 + y1) / 2, label, size=8.0, color="#111",
         weight="bold", rot=90)

dim_h(0, W, -8.5, f"{W:.0f} mm   ( {W/25.4:.2f} in )")
dim_v(0, H, -8.5, f"{H:.0f} mm   ( {H/25.4:.2f} in )")

# title
silk(W / 2, H + 10.0, "6-channel 18650 charger  —  top side  (to scale)", size=12.5, color="#111", weight="bold")
silk(W / 2, H + 6.2, "Placement drawing  ·  not a Gerber  ·  no copper routing shown", size=7.5, color="#333", weight="normal")

# footer note
silk(W / 2, -14.5,
     "Power: barrel jack → F1 PTC → rail.  ESP32-C3 5V pin from the 5 V rail; its 3V3 feeds the OLED, CD4051 and PCF8574.",
     size=6.2, color="#222", weight="normal")
silk(W / 2, -17.0,
     "Six KF301-2P terminals (10×7.5 mm, 5.0 mm pitch, wire entry at the board edge): CH1–CH3 left, CH4–CH6 right.  Shared 10 µF TH ceramics: C12, C45, C36.",
     size=6.2, color="#222", weight="normal")

fig.subplots_adjust(left=0.02, right=0.98, top=0.96, bottom=0.04)
fig.savefig(OUT, dpi=160, facecolor=fig.get_facecolor(), edgecolor="none")
print("wrote", OUT, "board", W, "x", H, "mm")
