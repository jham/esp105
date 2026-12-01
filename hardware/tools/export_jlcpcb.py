"""Write JLCPCB BOM and placement (CPL) CSVs from the board.

Run with KiCad's bundled Python, from the hardware/ folder:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 tools/export_jlcpcb.py

Every footprint with an LCSC field is included; mounting holes and DNP parts are skipped.
Comment = the LCSC code itself: JLC's matcher searches the Comment text and flags names that
resemble other catalogue entries (TS-1187A-B-A-B vs TS-1187A-BAB) as ambiguous even when the
LCSC column is right, and the code is the one string that matches exactly one part. Coordinates are relative to the board's aux origin
(unset = page origin, which is what the Gerbers use), Y negated as in KiCad's own position files.
Rotation = KiCad's orientation minus ROT_CORRECTION[LCSC]: JLC places each part with its own
(EasyEDA) footprint, whose zero orientation can differ from KiCad's. See ROT_CORRECTION below.
"""
import collections, csv, os, re, sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)
OUT = os.path.join(HW, "production")
os.makedirs(OUT, exist_ok=True)

b = pcbnew.LoadBoard(os.path.join(HW, "cn105.kicad_pcb"))
T = pcbnew.ToMM
ao = b.GetDesignSettings().GetAuxOrigin()


# JLC rotation = KiCad rotation - ROT_CORRECTION[lcsc] (both counter-clockwise, viewed from the top).
# Each value is how far JLC's footprint for that LCSC part is turned, counter-clockwise, from ours,
# found by matching pad numbers and positions against the footprint in the JLCEDA/EasyEDA official
# library (https://easyeda.com, https://lceda.cn), fetched from
# https://easyeda.com/api/products/<LCSC>/components?version=6.5.42 on 2026-12-01. 0 means checked
# and the same. Every LCSC code the board uses must be listed here; the export stops on any that is
# not, so a new part gets checked before it is ordered. JLC's footprint origins match the CPL point
# for all of these (SMD: our origin; through-hole: centre of the pin pattern) within 0.07 mm.
ROT_CORRECTION = {
    "C720477": 0,     # TS-1088 button (RESET, BOOT)
    "C52923": 0, "C19702": 0, "C45783": 0, "C307331": 0, "C15008": 0,   # capacitors
    "C25744": 0, "C21190": 0, "C25905": 0, "C11702": 0, "C25091": 0,   # resistors
    "C25076": 0, "C25741": 0, "C22775": 0, "C25130": 0,
    "C191023": 0,     # 1N5819WS, SOD-323, cathode = pad 1 in both
    "C2925443": 0,    # SMAJ5.0A, SMA, cathode = pad 1 in both
    "C883110": 0,     # 0805 fuse
    "C489718": 0,     # JST S05B-PASK-2 (HVAC, TSTAT)
    "C5366877": 0,    # ESP32-C6-WROOM-1-N8
    "C165948": 0,     # HRO TYPE-C-31-M-12
    "C15127": 180,    # AO3401A, SOT-23: JLC has pins 1-2 on the right (0.3.0 order: corrected by JLC)
    "C5199224": 180,  # ESD5V0AP, SOT-23 (D4, D5)
    "C85364": 180,    # SRV05-4, SOT-23-6 (0.3.0 order: corrected by JLC)
    "C2297": 180,     # KENTO green 0805 LED (PWR1), LED0805-R-RD (0.3.0 order: corrected by JLC)
    "C965840": 180,   # XL-1615RGBC (MODE): JLC has pin 1 in the opposite corner (and numbers 3/4 the other way)
    "C5186957": 180,  # TXU0202, VSSOP-8 (U4, U5)
    "C51118": 90,     # AP2112K-3.3, SOT-23-5: JLC has pins 1-3 along the bottom, ours down the left side
}


def jlc_rotation(deg, lcsc):
    r = (deg - ROT_CORRECTION[lcsc]) % 360
    return r - 360 if r > 180 else r


def field(fp, name):
    return str(fp.GetFieldText(name)) if fp.HasField(name) else ""


def key(ref):
    m = re.match(r"([A-Za-z-]+)(\d*)", ref)
    return (m.group(1), int(m.group(2) or 0))


rows, skipped = [], []
for fp in b.GetFootprints():
    ref, lcsc = str(fp.GetReference()), field(fp, "LCSC")
    attrs = fp.GetAttributes()
    if not lcsc or attrs & pcbnew.FP_DNP or attrs & pcbnew.FP_EXCLUDE_FROM_BOM or attrs & pcbnew.FP_EXCLUDE_FROM_POS_FILES:
        skipped.append(ref)
        continue
    p = fp.GetPosition()
    if attrs & pcbnew.FP_THROUGH_HOLE:
        # KiCad puts a THT connector's origin on pin 1; JLC wants the centre of the pin pattern,
        # otherwise its preview draws the body shifted by half the connector.
        pads = [pd for pd in fp.Pads() if str(pd.GetNumber())]
        bb = pads[0].GetBoundingBox()
        for pd in pads[1:]:
            bb.Merge(pd.GetBoundingBox())
        p = bb.GetCenter()
    rows.append(dict(ref=ref, comment=lcsc, foot=str(fp.GetFPID().GetLibItemName()),
                     lcsc=lcsc, x=T(p.x - ao.x), y=-T(p.y - ao.y), rot=fp.GetOrientationDegrees(),
                     side="Top" if fp.GetLayer() == pcbnew.F_Cu else "Bottom"))
rows.sort(key=lambda r: key(r["ref"]))
unchecked = sorted({r["lcsc"] for r in rows} - set(ROT_CORRECTION))
if unchecked:
    sys.exit("No rotation check for %s: compare JLC's footprint and add it to ROT_CORRECTION." % ", ".join(unchecked))

with open(os.path.join(OUT, "cn105-cpl-jlcpcb.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for r in rows:
        w.writerow([r["ref"], "%.4fmm" % r["x"], "%.4fmm" % r["y"], r["side"], "%.1f" % jlc_rotation(r["rot"], r["lcsc"])])

groups = collections.OrderedDict()   # one BOM line per (footprint, LCSC number)
for r in rows:
    groups.setdefault((r["foot"], r["lcsc"]), (r["comment"], []))[1].append(r["ref"])
with open(os.path.join(OUT, "cn105-bom-jlcpcb.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for (foot, lcsc), (c, refs) in groups.items():
        w.writerow([c, ",".join(refs), foot, lcsc])

print("placed %d parts (%s), %d BOM lines, skipped: %s" % (len(rows), dict(collections.Counter(r["side"] for r in rows)), len(groups), ", ".join(skipped)))
