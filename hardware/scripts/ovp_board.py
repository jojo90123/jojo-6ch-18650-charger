#!/usr/bin/env python3
"""OVP rework: remove the old DC input (J1 DC-005, F1 PTC, D1 SMBJ5.0A) and add
USB-C (J_USB) -> TPS259470A eFuse/OVP (U10) -> 5V rail.
Idempotent: always starts from backup_before_ovp and writes the live board."""
import os, sys, shutil, pcbnew
from pcbnew import FromMM as F, ToMM as T
SRC = "/workspace/charger6/backup_before_ovp/pcb/ESP32_6ch_charger/ESP32_6ch_charger.kicad_pcb"
DST = "/workspace/charger6/pcb/ESP32_6ch_charger/ESP32_6ch_charger.kicad_pcb"
LIB = "/workspace/charger6/pcb/Charger.pretty"
KLIB = "/usr/share/kicad/footprints"
DRY = "--dry" in sys.argv
b = pcbnew.LoadBoard(SRC)
V = lambda x, y: pcbnew.VECTOR2I(F(x), F(y))
for n in ("VBUS_IN", "CC1", "CC2", "OVP_EN", "OVP_OVLO", "OVP_ILM", "OVP_DVDT"):
    if not b.FindNet(n):
        b.Add(pcbnew.NETINFO_ITEM(b, n))
net = lambda n: b.FindNet(n)
TR = list(b.GetTracks())

def near(p, x, y, tol=0.03):
    return abs(T(p.x) - x) < tol and abs(T(p.y) - y) < tol

# ---------------- 1. remove old input ----------------
for r in ("J1", "F1", "D1"):
    b.Remove(b.FindFootprintByReference(r))
kill = [t for t in TR if t.GetNetname() == "VIN"]
for t in TR:   # D1 5V F.Cu stubs
    if t.Type() == pcbnew.PCB_TRACE_T and t.GetNetname() == "5V" and t.GetLayer() == pcbnew.F_Cu:
        s, e = t.GetStart(), t.GetEnd()
        if any(near(p, 135.7, 113.15) for p in (s, e)):
            kill.append(t)
VIA_KILL = [(107.5, 102), (112.5, 102), (117.5, 102), (122.5, 102), (127.5, 102), (132.5, 102),
            (120, 106.5), (125, 106.5), (130, 106.5), (115, 109), (110, 111.5), (105, 111.5),
            (125.5, 111.5), (107.5, 107.0), (102, 107.5)]
for t in TR:
    if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND":
        if any(near(t.GetPosition(), x, y) for x, y in VIA_KILL):
            kill.append(t)
print("removing", len(kill), "tracks/vias (", sum(1 for t in kill if t.Type()==pcbnew.PCB_VIA_T), "vias )")
for t in kill:
    b.Remove(t)
# old-input silkscreen (board-level items in the J1 corner)
rm = []
for d in b.GetDrawings():
    if d.GetLayer() not in (pcbnew.F_SilkS,):
        continue
    bb = d.GetBoundingBox()
    x0, y0, x1, y1 = T(bb.GetLeft()), T(bb.GetTop()), T(bb.GetRight()), T(bb.GetBottom())
    txt = d.GetText() if hasattr(d, "GetText") and d.Type() == pcbnew.PCB_TEXT_T else None
    if x1 <= 118.0 and y0 >= 104.0 and y1 <= 117.5 and x0 >= 99.0:
        rm.append(d); print("  rm silk", txt or d.GetClass(), round(x0,2), round(y0,2), round(x1,2), round(y1,2))
    elif txt == "UNPLUG DC BEFORE USB":
        d.SetText("UNPLUG PWR BEFORE USB"); print("  text -> UNPLUG PWR BEFORE USB")
for d in rm:
    b.Remove(d)

# ---------------- 2. new parts ----------------
def place(ref, lib, name, value, x, y, rot, nets, lcsc=None):
    f = pcbnew.FootprintLoad(lib, name)
    if f is None:
        raise SystemExit("no footprint " + name)
    f.SetReference(ref); f.SetValue(value)
    b.Add(f)
    f.SetPosition(V(x, y)); f.SetOrientationDegrees(rot)
    if lcsc:
        f.SetField("LCSC", lcsc)
        fl = f.GetFieldByName("LCSC"); fl.SetVisible(False); fl.SetLayer(pcbnew.F_Fab)
    for p in f.Pads():
        n = nets.get(p.GetNumber())
        if n: p.SetNet(net(n))
    f.Reference().SetTextSize(pcbnew.VECTOR2I(F(0.8), F(0.8))); f.Reference().SetTextThickness(F(0.15))
    if ref != "J_USB":
        f.Reference().SetLayer(pcbnew.F_Fab)   # tiny parts: ref on Fab (kept in CPL/BOM), silk would collide
        f.Reference().SetPosition(f.GetPosition())
    else:
        f.Reference().SetPosition(V(112.5, 110.3))
    return f

R = KLIB + "/Resistor_SMD.pretty"; C = KLIB + "/Capacitor_SMD.pretty"; D = KLIB + "/Diode_SMD.pretty"
G = "GND"
FP = {}
FP["J_USB"] = place("J_USB", LIB, "USB_C_HC-TYPE-C-6P-01A", "HC-TYPE-C-6P-01A", 112.5, 104.312, 180,
    {"A9": "VBUS_IN", "B9": "VBUS_IN", "A5": "CC1", "B5": "CC2", "A12": G, "B12": G,
     "S1": G, "S2": G, "S3": G, "S4": G}, "C2894893")
FP["U10"] = place("U10", LIB, "TI_RPW0010A_VQFN-HR-10_2x2mm_P0.45mm", "TPS259470ARPWR", 125.5, 104.5, 90,
    {"5": "VBUS_IN", "6": "5V", "1": "OVP_EN", "2": "OVP_OVLO", "8": G, "9": "OVP_ILM", "7": "OVP_DVDT"}, "C3662799")
# Two independent dividers (v4 C1): EN 390k/220k + DZ1; OVLO 390k/100k, no Zener
FP["ROV1"] = place("ROV1", R, "R_0805_2012Metric", "390k", 121.3, 107.3, 0, {"1": "VBUS_IN", "2": "OVP_EN"}, "C17656")
FP["ROV2"] = place("ROV2", R, "R_0805_2012Metric", "220k", 120.0, 111.0, 0, {"1": G, "2": "OVP_EN"}, "C17556")
FP["ROV3"] = place("ROV3", R, "R_0805_2012Metric", "390k", 118.85, 103.838, 270, {"1": "OVP_OVLO", "2": "VBUS_IN"}, "C17656")
FP["ROV4"] = place("ROV4", R, "R_0805_2012Metric", "100k", 125.85, 110.0, 270, {"1": "OVP_OVLO", "2": G}, "C149504")
# v4 M1: CIN1 100 nF 50 V at U10 IN (pin 5) to GND, between ROV3 and RILM1; pad 2 sits on the VBUS_IN trunk
FP["CIN1"] = place("CIN1", C, "C_0805_2012Metric", "100nF", 120.85, 103.6875, 270, {"1": G, "2": "VBUS_IN"}, "C49678")
FP["DZ1"] = place("DZ1", D, "D_SOD-123", "BZT52C5V1", 123.15, 110.65, 270, {"1": "OVP_EN", "2": G}, "C2117")
FP["RILM1"] = place("RILM1", R, "R_0805_2012Metric", "1.2k", 123.6, 101.9, 0, {"1": G, "2": "OVP_ILM"}, "C17379")
FP["CDV1"] = place("CDV1", C, "C_0805_2012Metric", "2.2nF", 128.1, 101.9, 0, {"1": "OVP_DVDT", "2": G}, "C28260")
FP["COUT1"] = place("COUT1", C, "C_0805_2012Metric", "10uF", 129.6, 106.0, 270, {"1": "5V", "2": G}, "C15850")
FP["RCC1"] = place("RCC1", R, "R_0805_2012Metric", "5.1k", 106.2, 109.6, 270, {"1": "CC1", "2": G}, "C27834")
FP["RCC2"] = place("RCC2", R, "R_0805_2012Metric", "5.1k", 108.9, 109.6, 270, {"1": "CC2", "2": G}, "C27834")

def pad(ref, n):
    ps = [p for p in FP[ref].Pads() if p.GetNumber() == n]
    return ps
def pc(ref, n):
    p = pad(ref, n)[0].GetPosition(); return (round(T(p.x), 4), round(T(p.y), 4))

if DRY:
    for ref, f in FP.items():
        for p in f.Pads():
            bb = p.GetBoundingBox()
            print(ref, p.GetNumber(), p.GetNetname(), "c", (round(T(p.GetPosition().x),3), round(T(p.GetPosition().y),3)),
                  "bb", round(T(bb.GetLeft()),3), round(T(bb.GetTop()),3), round(T(bb.GetRight()),3), round(T(bb.GetBottom()),3))
    sys.stdout.flush(); os._exit(0)

# ---------------- 3. routing ----------------
def add_track(pts, n, layer, w):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(V(x0, y0)); t.SetEnd(V(x1, y1))
        t.SetWidth(F(w)); t.SetLayer(layer); t.SetNet(net(n)); b.Add(t)

def add_via(x, y, n, d=0.6, drill=0.3):
    v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(F(d)); v.SetDrill(F(drill))
    v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net(n)); b.Add(v)

FC, BC = pcbnew.F_Cu, pcbnew.B_Cu
# VBUS_IN: USB-C A9/B9 -> trunk -> U10 IN bar; tap to divider top (ROV1)
add_track([(110.981, 106.39), (110.981, 109.0)], "VBUS_IN", FC, 0.7)
add_track([(114.02, 106.39), (114.02, 109.0)], "VBUS_IN", FC, 0.7)
add_track([(110.981, 109.0), (114.02, 109.0), (119.0, 109.0), (119.0, 107.3), (119.0, 104.75), (123.6, 104.75)], "VBUS_IN", FC, 1.0)
add_track([(123.6, 104.75), (124.6, 104.75)], "VBUS_IN", FC, 0.2)   # bridge under the M2 landing zone
add_track([(119.0, 107.3), (120.388, 107.3)], "VBUS_IN", FC, 0.3)
# EN node: ROV1 - DZ1(K) - ROV2 - U10.1  (DZ1 clamps EN only)
add_track([(122.213, 107.3), (123.15, 107.3)], "OVP_EN", FC, 0.25)
add_track([(123.15, 107.3), (123.15, 109.0)], "OVP_EN", FC, 0.25)
add_track([(124.75, 105.415), (124.75, 106.0), (123.15, 106.0), (123.15, 107.3)], "OVP_EN", FC, 0.25)
add_track([(122.213, 107.3), (122.213, 108.4), (120.912, 108.4), (120.912, 111.0)], "OVP_EN", FC, 0.25)
# OVLO node: ROV3 (on VBUS trunk) - B.Cu hop - U10.2 - ROV4  (no Zener)
add_track([(118.85, 102.926), (118.85, 101.2)], "OVP_OVLO", FC, 0.25)
add_via(118.85, 101.2, "OVP_OVLO")
add_track([(118.85, 101.2), (124.5, 101.2), (124.5, 107.3)], "OVP_OVLO", BC, 0.25)
add_via(124.5, 107.3, "OVP_OVLO")
add_track([(124.5, 107.3), (125.85, 107.3), (125.85, 106.1), (125.275, 106.1), (125.275, 105.405)], "OVP_OVLO", FC, 0.25)
add_track([(125.85, 107.3), (125.85, 109.088)], "OVP_OVLO", FC, 0.25)
add_track([(119.088, 111.0), (119.088, 112.3)], "GND", FC, 0.25)
# ILM -> RILM1, GND pin 8 -> via, DVDT -> CDV1
add_track([(125.275, 103.595), (125.275, 102.9), (124.513, 101.9)], "OVP_ILM", FC, 0.25)
add_track([(125.725, 103.595), (125.725, 102.9), (125.85, 101.55)], "GND", FC, 0.25)
add_via(125.85, 101.55, "GND")
add_track([(126.25, 103.585), (126.25, 103.0), (127.0, 102.3), (127.15, 101.9)], "OVP_DVDT", FC, 0.25)
# OUT -> 5V rail at C1 pad 1 (TH, joins the existing B.Cu 5V trunk)
add_track([(126.6, 104.25), (127.9, 104.25)], "5V", FC, 0.2)   # bridge under the M2 landing zone
add_track([(127.9, 104.25), (129.6, 104.25), (134.2, 104.25), (135.7, 105.75), (135.7, 107.2)], "5V", FC, 1.5)
add_track([(129.6, 104.25), (129.6, 105.05)], "5V", FC, 1.0)
# CC1 / CC2 -> 5.1k Rd
add_track([(112.0, 106.39), (112.0, 107.55)], "CC2", FC, 0.25); add_via(112.0, 107.55, "CC2")
add_track([(112.0, 107.55), (109.9, 107.55)], "CC2", BC, 0.25); add_via(109.9, 107.55, "CC2")
add_track([(109.9, 107.55), (108.9, 108.69)], "CC2", FC, 0.25)
add_track([(113.0, 106.39), (113.0, 107.55)], "CC1", FC, 0.25); add_via(113.0, 107.55, "CC1")
add_track([(113.0, 107.55), (112.25, 108.3), (107.6, 108.3)], "CC1", BC, 0.25); add_via(107.6, 108.3, "CC1")
add_track([(107.6, 108.3), (106.2, 108.69)], "CC1", FC, 0.25)
# v4 M2: wide VBUS_IN / 5V landings on U10 pads 5 / 6 (zone fill keeps 0.25 mm to the other U10 pads) + thermal/current vias
def add_zone(layer, n, pts, prio=5):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(net(n)); z.SetAssignedPriority(prio)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); z.SetMinThickness(F(0.2)); z.SetLocalClearance(F(0.22))
    ol = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in pts: ol.Append(F(x), F(y))
    ol.SetClosed(True); z.Outline().AddOutline(ol); b.Add(z)
add_zone(FC, "VBUS_IN", [(122.8, 103.95), (124.45, 103.95), (124.45, 105.6), (122.8, 105.6)])
add_zone(FC, "5V", [(126.5, 103.7), (128.4, 103.7), (128.4, 105.0), (126.5, 105.0)])
add_zone(BC, "VBUS_IN", [(121.9, 103.9), (124.1, 103.9), (124.1, 105.6), (121.9, 105.6)])
add_zone(BC, "5V", [(127.6, 103.4), (131.0, 103.4), (131.0, 105.0), (127.6, 105.0)])
for x, y in [(122.5, 104.75), (123.4, 104.75)]: add_via(x, y, "VBUS_IN")
for x, y in [(128.0, 104.25), (129.0, 104.25), (130.5, 104.25)]: add_via(x, y, "5V")
# GND stitching for the new parts
for x, y in [(106.2, 111.9), (108.9, 111.9), (131.3, 107.6), (121.2, 102.0), (130.4, 101.9), (124.4, 112.6), (119.088, 112.3)]:
    add_via(x, y, "GND")

# ---------------- 4. silkscreen ----------------
def silk(txt, x, y, s=0.7, th=0.15):
    t = pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetLayer(pcbnew.F_SilkS); t.SetPosition(V(x, y))
    t.SetTextSize(pcbnew.VECTOR2I(F(s), F(s))); t.SetTextThickness(F(th)); b.Add(t)
silk("USB-C", 102.9, 109.2, 0.8)
silk("5V", 102.9, 110.6, 0.8)
silk("ONLY", 102.9, 112.0, 0.8)
silk("OVP 6V", 102.9, 113.4, 0.8)
silk("CUT-OFF", 102.9, 114.8, 0.8)
silk("OVP", 128.0, 108.4, 0.8)

ok = b.Save("/tmp/ovp/out.kicad_pcb")
shutil.copy("/tmp/ovp/out.kicad_pcb", DST)
print("saved", DST)
sys.stdout.flush(); os._exit(0)
