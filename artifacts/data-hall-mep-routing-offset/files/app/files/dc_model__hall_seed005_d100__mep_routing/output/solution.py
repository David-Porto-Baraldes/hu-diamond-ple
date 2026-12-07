"""Coordinated IFC4 BIM generator for Data Hall hall_seed005_d100 (MEP routing).

Builds the complete data hall coordination background (room space, 35 mm access floor,
8 structural columns, 94 cabinets across Rows A-D, 16 CRAHs, 4 PDUs, CAC-BC cold-aisle
containment roofs & end doors, 104 sprinkler heads) and routes telecom cable tray (CT-1),
power busway (BW-1), and chilled-water pipe (CHW-1) clash-free in the 545 mm under-floor
plenum (since ceiling sprinkler standoff +2564.6 mm falls below the +2600 mm minimum clear
height per A-602 Detail 4).

Usage:
    python3 output/solution.py [OUT_IFC_PATH]
Default output: output/model.ifc (plus reconciliation.json in the same directory).
"""

import json
import logging
import math
import os
import sys
import uuid
import numpy as np
import ifcopenshell
import ifcopenshell.api.aggregate
import ifcopenshell.api.context
import ifcopenshell.api.geometry
import ifcopenshell.api.project
import ifcopenshell.api.pset
import ifcopenshell.api.root
import ifcopenshell.api.spatial
import ifcopenshell.api.system
import ifcopenshell.api.unit
import ifcopenshell.guid

# ==============================================================================
# 1. HALL DATA BAKED FROM DRAWINGS (A-101, A-301, A-601, A-602, M-101, E-101, F-101)
# ==============================================================================

ROOM_POLYGON_MM = [
    (0.0, 0.0),
    (27000.0, 0.0),
    (27000.0, 15600.0),
    (18600.0, 15600.0),
    (18600.0, 24000.0),
    (0.0, 24000.0),
]

# Vertical datums (mm relative to finished floor = 0.0, top of access-floor panel)
Z_SLAB_TOP = -600.0
Z_FLOOR_BOT = -35.0
Z_FLOOR_TOP = 0.0
Z_PLENUM_TOP_CLEAR = -55.0   # 20 mm min clearance below -35 mm panel underside (ANSI/TIA-942-B 8.6.2)
Z_CABINET_TOP = 2000.0
Z_PDU_TOP = 1959.0
Z_CAC_ROOF_BOT = 2000.0
Z_CAC_ROOF_THK = 55.5
Z_CAC_ROOF_TOP = 2055.5
Z_CAC_DOOR_H = 2055.5
Z_IN_AISLE_DEFLECTOR = 1890.0
Z_MIN_CLEAR_HEIGHT = 2600.0
Z_SOFFIT = 3050.0
Z_CEILING_DEFLECTOR = 3024.6  # 25.4 mm below +3050 mm soffit
SPRINKLER_STANDOFF = 460.0    # 3024.6 - 460 = 2564.6 < 2600 -> no overhead pathway zone

# Structural columns (7200 mm grid offset -150 mm from 600 mm floor tile grid; 600x600 mm)
COL_SIZE = 600.0
COLUMNS = [
    ("COL-A1", "A1", 7050.0, 7050.0),
    ("COL-B1", "B1", 14250.0, 7050.0),
    ("COL-C1", "C1", 21450.0, 7050.0),
    ("COL-A2", "A2", 7050.0, 14250.0),
    ("COL-B2", "B2", 14250.0, 14250.0),
    ("COL-C2", "C2", 21450.0, 14250.0),
    ("COL-A3", "A3", 7050.0, 21450.0),
    ("COL-B3", "B3", 14250.0, 21450.0),
]

# Cabinet row schedules (A-101 & A-601); cross-aisle east edge common at x = 12600 mm
ROW_X_START = 1800.0
CROSS_AISLE_X_EAST = 12600.0
BAY_WIDTHS = {
    "C1": 600.0, "C2": 600.0,
    "N1": 800.0, "N2": 800.0,
    "CU": 600.0, "SP": 600.0, "G600": 600.0,
}

ROW_SPECS = {
    "A": {
        "y_cl": 3000.0, "depth": 1200.0, "facing": "SOUTH",
        "seq": [
            (4, "C1"), (1, "CU"), (4, "C1"), (1, "N1"), (4, "C1"), (1, "CU"),
            ("CA", 0),
            (7, "C1"), (1, "SP"), (1, "CU"), (6, "C1"),
        ],
    },
    "B": {
        "y_cl": 5935.0, "depth": 1070.0, "facing": "NORTH",
        "seq": [
            (4, "C2"), (1, "CU"), (3, "C2"), (2, "G600"), (2, "C2"), (2, "N2"), (1, "CU"),
            ("CA", 0),
            (2, "C2"), (2, "G600"), (3, "C2"), (1, "CU"), (1, "SP"), (5, "C2"), (2, "G600"),
        ],
    },
    "C": {
        "y_cl": 8400.0, "depth": 1200.0, "facing": "SOUTH",
        "seq": [
            (4, "C1"), (1, "CU"), (3, "C1"), (2, "G600"), (2, "C1"), (1, "CU"), (2, "C1"),
            ("CA", 0),
            (1, "N1"), (2, "G600"), (4, "C1"), (1, "SP"), (1, "CU"), (4, "C1"), (2, "G600"),
        ],
    },
    "D": {
        "y_cl": 11335.0, "depth": 1070.0, "facing": "NORTH",
        "seq": [
            (5, "C2"), (1, "CU"), (3, "C2"), (2, "N2"), (3, "C2"), (1, "CU"),
            ("CA", 0),
            (8, "C2"), (1, "SP"), (1, "CU"), (6, "C2"),
        ],
    },
}

# Perimeter CRAHs (A-101, A-601, M-101): 1200 W x 900 D x 2000 H, front faces NORTH
PERIMETER_CRAHS = [
    {"name": "CRAH-01", "tile": "B01",  "x0": 600.0,   "x1": 1800.0,  "y0": 0.0, "y1": 900.0, "facing": "NORTH"},
    {"name": "CRAH-02", "tile": "P01",  "x0": 9000.0,  "x1": 10200.0, "y0": 0.0, "y1": 900.0, "facing": "NORTH"},
    {"name": "CRAH-03", "tile": "AC01", "x0": 16800.0, "x1": 18000.0, "y0": 0.0, "y1": 900.0, "facing": "NORTH"},
    {"name": "CRAH-04", "tile": "AQ01", "x0": 25200.0, "x1": 26400.0, "y0": 0.0, "y1": 900.0, "facing": "NORTH"},
]

# PDUs (A-101, A-601, E-101): 762 W x 813 D x 1959 H, 225 kVA, 1800 mm east of row end, front flush with row front
PDUS = [
    {"name": "PDU-01", "row": "A", "tile": "AN05", "x0": 23400.0, "x1": 24162.0, "y0": 2400.0,  "y1": 3213.0,  "facing": "SOUTH"},
    {"name": "PDU-02", "row": "B", "tile": "AM10", "x0": 22800.0, "x1": 23562.0, "y0": 5657.0,  "y1": 6470.0,  "facing": "NORTH"},
    {"name": "PDU-03", "row": "C", "tile": "AL14", "x0": 22400.0, "x1": 23162.0, "y0": 7800.0,  "y1": 8613.0,  "facing": "SOUTH"},
    {"name": "PDU-04", "row": "D", "tile": "AO19", "x0": 24000.0, "x1": 24762.0, "y0": 11057.0, "y1": 11870.0, "facing": "NORTH"},
]

# Cold-Aisle Containment CAC-BC (A-101 Detail 2, A-301 Detail 3, A-602 Schedule)
# Aisle between Row B (y_max=6470) and Row C (y_min=7800), roof width 1530 mm (100 mm overhang each side -> y=[6370, 7900])
# Split into 4 roof panels around Columns A1 [6750, 7350] and B1 [13950, 14550] and cross-aisle [11200, 12600]
CAC_Y0, CAC_Y1 = 6370.0, 7900.0
CAC_ROOF_PANELS = [
    ("CAC-BC-ROOF-01", 1800.0,  6750.0),
    ("CAC-BC-ROOF-02", 7350.0,  11200.0),
    ("CAC-BC-ROOF-03", 12600.0, 13950.0),
    ("CAC-BC-ROOF-04", 14550.0, 21000.0),
]
# 4 end doors (60 mm thick x 2055.5 mm high, flush outside each containment segment end)
CAC_END_DOORS = [
    ("CAC-BC-DOOR-01", 1740.0,  1800.0),
    ("CAC-BC-DOOR-02", 11200.0, 11260.0),
    ("CAC-BC-DOOR-03", 12540.0, 12600.0),
    ("CAC-BC-DOOR-04", 21000.0, 21060.0),
]

# Service Entry (E-101 & M-101): West wall x = 0.0, y = 12470.0
SERVICE_ENTRY_XY = (0.0, 12470.0)

# Pathway dimensions (A-602 Pathway Section Schedule)
CT_W, CT_H = 683.0, 127.0       # CT-1 Telecom Ladder Cable Tray
BW_W, BW_H = 128.0, 147.0       # BW-1 Power Busway
CHW_OD = 114.3                  # CHW-1 DN100 Steel Pipe bare OD
CHW_INS = 25.4                  # Pipe insulation thickness (counts in clashes)
CHW_INS_OD = CHW_OD + 2.0 * CHW_INS  # 165.1 mm

# Under-floor plenum Z-tier centrelines (plenum: -600 to -35; 20 mm clear below -35 -> top <= -55)
Z_CT_CL = -123.5   # CT-1 solid z = [-187.0, -60.0] (25 mm below access floor underside)
Z_BW_CL = -273.5   # BW-1 solid z = [-347.0, -200.0]
Z_CHW_CL = -500.0  # CHW-1 bare z = [-557.15, -442.85]; insulated z = [-582.55, -417.45]


# ==============================================================================
# 2. DETERMINISTIC DATA BUILDERS (RACKS, CRAHS, SPRINKLERS, MEP ROUTES)
# ==============================================================================

def tile_address(x_mm: float, y_mm: float) -> str:
    """Convert SW corner (x, y) mm to 600 mm floor-tile address (A..AS, 01..40)."""
    col_idx = int(math.floor(x_mm / 600.0 + 1e-9))  # 0-based
    row_idx = int(math.floor(y_mm / 600.0 + 1e-9)) + 1
    if col_idx < 26:
        col_str = chr(ord("A") + col_idx)
    else:
        col_str = "A" + chr(ord("A") + (col_idx - 26))
    return f"{col_str}{row_idx:02d}"


def build_racks_and_inrow_crahs():
    racks = []
    inrow_crahs = []
    row_bounds = {}
    for rname, spec in ROW_SPECS.items():
        y0 = spec["y_cl"] - spec["depth"] / 2.0
        y1 = spec["y_cl"] + spec["depth"] / 2.0
        x = ROW_X_START
        cab_i = 0
        cu_i = 0
        r_xmin, r_xmax = 1e9, -1e9
        for item in spec["seq"]:
            if item[0] == "CA":
                x = CROSS_AISLE_X_EAST
                continue
            cnt, kind = item
            w = BAY_WIDTHS[kind]
            for _ in range(cnt):
                if kind in ("C1", "C2", "N1", "N2"):
                    cab_i += 1
                    racks.append({
                        "name": f"RACK-{rname}{cab_i:02d}",
                        "row": rname,
                        "bay_index": cab_i,
                        "rack_type": kind,
                        "x0": x, "x1": x + w, "y0": y0, "y1": y1,
                        "z0": 0.0, "z1": Z_CABINET_TOP,
                        "width": w, "depth": spec["depth"], "height": Z_CABINET_TOP,
                        "facing": spec["facing"],
                        "tile": tile_address(x, y0),
                        "ru": 42, "power_kw": 8.0, "weight_kg": 1363.0,
                    })
                    r_xmin = min(r_xmin, x)
                    r_xmax = max(r_xmax, x + w)
                elif kind == "CU":
                    cu_i += 1
                    inrow_crahs.append({
                        "name": f"CRAH-{rname}{cu_i:02d}",
                        "row": rname,
                        "placement": "IN_ROW",
                        "x0": x, "x1": x + w, "y0": y0, "y1": y1,
                        "z0": 0.0, "z1": Z_CABINET_TOP,
                        "width": w, "depth": spec["depth"], "height": Z_CABINET_TOP,
                        "facing": spec["facing"],
                        "tile": tile_address(x, y0),
                        "capacity_kw": 50.0, "airflow_m3h": 9000.0, "branch": "DN50",
                    })
                    r_xmin = min(r_xmin, x)
                    r_xmax = max(r_xmax, x + w)
                x += w
        row_bounds[rname] = (r_xmin, r_xmax, spec["y_cl"], y0, y1)
    return racks, inrow_crahs, row_bounds


def build_sprinklers():
    """Return all 104 sprinkler heads (94 ceiling at +3024.6 mm + 10 in-aisle at +1890.0 mm) per F-101."""
    heads = []
    # 94 ceiling heads on 2500 x 2500 mm grid (inset 1250 mm from walls & NE cutout step walls)
    base_xs_11 = [1250.0 + 2500.0 * i for i in range(11)]  # 1250..26250
    base_xs_7 = [1250.0, 3750.0, 6250.0, 8750.0, 11250.0, 13750.0, 17350.0]  # 18600 - 1250 = 17350

    idx = 0
    # South 5 full rows: y = 1250, 3750, 6250, 8750, 11250
    for y in [1250.0, 3750.0, 6250.0, 8750.0, 11250.0]:
        for x in base_xs_11:
            idx += 1
            heads.append({"name": f"SPK-C{idx:03d}", "location": "CEILING",
                          "x": x, "y": y, "z_deflector": Z_CEILING_DEFLECTOR})

    # Row 6 near NE cutout south wall (y = 15600): 3 heads at x=18750, 23750, 26250 inset 1250 -> y=14350;
    # x=21250 stays at y=13750 to clear Column C2 (21450, 14250)
    for x in base_xs_11:
        idx += 1
        y = 14350.0 if x in (18750.0, 23750.0, 26250.0) else 13750.0
        heads.append({"name": f"SPK-C{idx:03d}", "location": "CEILING",
                      "x": x, "y": y, "z_deflector": Z_CEILING_DEFLECTOR})

    # North 4 narrow rows (y = 16250, 18750, 21250, 23750): 7 heads each
    for y in [16250.0, 18750.0, 21250.0, 23750.0]:
        for x in base_xs_7:
            idx += 1
            heads.append({"name": f"SPK-C{idx:03d}", "location": "CEILING",
                          "x": x, "y": y, "z_deflector": Z_CEILING_DEFLECTOR})

    assert idx == 94

    # 10 in-aisle heads under CAC-BC containment roof (y = 7135.0 mm, z_deflector = 1890.0 mm)
    in_aisle_xs = [
        2300.0, 4275.0, 6250.0, 7850.0, 10900.0,
        13275.0, 15050.0, 16867.0, 18683.0, 20500.0,
    ]
    for j, x in enumerate(in_aisle_xs, start=1):
        heads.append({"name": f"SPK-A{j:02d}", "location": "IN_AISLE",
                      "x": x, "y": 7135.0, "z_deflector": Z_IN_AISLE_DEFLECTOR})
    return heads


def build_mep_routes():
    """Build planar-disjoint, flush butt-jointed under-floor MEP routes (0 mm overlap, 0 mm gap)."""
    # CT-1: Telecom Cable Tray (683 W x 127 H), z_cl = -123.5 (z = [-187.0, -60.0])
    # Spine at x = 1500.0, branches at y = 9550.0 (CD) and y = 4150.0 (AB)
    x_ct_s = 1500.0
    hw_ct = CT_W / 2.0
    ct_segs = [
        {"name": "CT-1_01", "service": "CT-1", "p0": (0.0, 12110.0, Z_CT_CL),
         "p1": (x_ct_s + hw_ct, 12110.0, Z_CT_CL), "w": CT_W, "h": CT_H},
        {"name": "CT-1_02", "service": "CT-1", "p0": (x_ct_s, 12110.0 - hw_ct, Z_CT_CL),
         "p1": (x_ct_s, 4150.0 - hw_ct, Z_CT_CL), "w": CT_W, "h": CT_H},
        {"name": "CT-1_03", "service": "CT-1", "p0": (x_ct_s + hw_ct, 9550.0, Z_CT_CL),
         "p1": (18800.0, 9550.0, Z_CT_CL), "w": CT_W, "h": CT_H},
        {"name": "CT-1_04", "service": "CT-1", "p0": (x_ct_s + hw_ct, 4150.0, Z_CT_CL),
         "p1": (18300.0, 4150.0, Z_CT_CL), "w": CT_W, "h": CT_H},
    ]
    ct_links = [(0, 1), (1, 2), (1, 3)]

    # BW-1: Power Busway (128 W x 147 H), z_cl = -273.5 (z = [-347.0, -200.0])
    # Completely planar-disjoint from CT-1 (>= 314.5 mm horizontal separation everywhere)
    x_bw_w = 2250.0
    x_bw_e = 19200.0
    hw_bw = BW_W / 2.0
    bw_segs = [
        {"name": "BW-1_01", "service": "BW-1", "p0": (0.0, 12830.0, Z_BW_CL),
         "p1": (x_bw_w + hw_bw, 12830.0, Z_BW_CL), "w": BW_W, "h": BW_H},
        {"name": "BW-1_02", "service": "BW-1", "p0": (x_bw_w, 12830.0 - hw_bw, Z_BW_CL),
         "p1": (x_bw_w, 10280.0 - hw_bw, Z_BW_CL), "w": BW_W, "h": BW_H},
        {"name": "BW-1_03", "service": "BW-1", "p0": (x_bw_w + hw_bw, 10280.0, Z_BW_CL),
         "p1": (x_bw_e + hw_bw, 10280.0, Z_BW_CL), "w": BW_W, "h": BW_H},
        {"name": "BW-1_04", "service": "BW-1", "p0": (x_bw_e, 10280.0 - hw_bw, Z_BW_CL),
         "p1": (x_bw_e, 4880.0 - hw_bw, Z_BW_CL), "w": BW_W, "h": BW_H},
        {"name": "BW-1_05", "service": "BW-1", "p0": (x_bw_e - hw_bw, 4880.0, Z_BW_CL),
         "p1": (x_bw_w, 4880.0, Z_BW_CL), "w": BW_W, "h": BW_H},
    ]
    bw_links = [(0, 1), (1, 2), (2, 3), (3, 4)]

    # CHW-1: Chilled-Water Pipe (DN100, OD 114.3 mm, +25.4 mm insulation = 165.1 mm), z_cl = -500.0
    # Starts directly at marked service entry (0, 12470), serves all 4 rows & all 16 CRAHs
    x_chw_s = 1600.0
    r_chw = CHW_OD / 2.0
    chw_segs = [
        {"name": "CHW-1_01", "service": "CHW-1", "p0": (0.0, 12470.0, Z_CHW_CL),
         "p1": (x_chw_s + r_chw, 12470.0, Z_CHW_CL), "w": CHW_OD, "h": CHW_OD},
        {"name": "CHW-1_02", "service": "CHW-1", "p0": (x_chw_s, 12470.0 - r_chw, Z_CHW_CL),
         "p1": (x_chw_s, 2200.0, Z_CHW_CL), "w": CHW_OD, "h": CHW_OD},
        {"name": "CHW-1_03", "service": "CHW-1", "p0": (x_chw_s + r_chw, 9900.0, Z_CHW_CL),
         "p1": (18800.0, 9900.0, Z_CHW_CL), "w": CHW_OD, "h": CHW_OD},
        {"name": "CHW-1_04", "service": "CHW-1", "p0": (x_chw_s + r_chw, 4100.0, Z_CHW_CL),
         "p1": (24800.0 + r_chw, 4100.0, Z_CHW_CL), "w": CHW_OD, "h": CHW_OD},
        {"name": "CHW-1_05", "service": "CHW-1", "p0": (9600.0, 4100.0 - r_chw, Z_CHW_CL),
         "p1": (9600.0, 2250.0, Z_CHW_CL), "w": CHW_OD, "h": CHW_OD},
        {"name": "CHW-1_06", "service": "CHW-1", "p0": (17400.0, 4100.0 - r_chw, Z_CHW_CL),
         "p1": (17400.0, 2250.0, Z_CHW_CL), "w": CHW_OD, "h": CHW_OD},
        {"name": "CHW-1_07", "service": "CHW-1", "p0": (24800.0, 4100.0 - r_chw, Z_CHW_CL),
         "p1": (24800.0, 1950.0, Z_CHW_CL), "w": CHW_OD, "h": CHW_OD},
    ]
    chw_links = [(0, 1), (1, 2), (1, 3), (3, 4), (3, 5), (3, 6)]

    return ct_segs, ct_links, bw_segs, bw_links, chw_segs, chw_links


# ==============================================================================
# 3. GEOMETRY / DIAGNOSTIC HELPERS
# ==============================================================================

def seg_aabb(seg, extra_r=0.0):
    x0, y0, z0 = seg["p0"]
    x1, y1, z1 = seg["p1"]
    hw = seg["w"] / 2.0 + extra_r
    hh = seg["h"] / 2.0 + extra_r
    if abs(x1 - x0) > 1e-6:
        return (min(x0, x1), max(x0, x1), y0 - hw, y0 + hw, z0 - hh, z0 + hh)
    if abs(y1 - y0) > 1e-6:
        return (x0 - hw, x0 + hw, min(y0, y1), max(y0, y1), z0 - hh, z0 + hh)
    return (x0 - hw, x0 + hw, y0 - hw, y0 + hw, min(z0, z1), max(z0, z1))


def seg_length_mm(seg):
    x0, y0, z0 = seg["p0"]
    x1, y1, z1 = seg["p1"]
    return math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2 + (z1 - z0) ** 2)


def aabb_sep_axes(a, b):
    dx = max(0.0, max(a[0] - b[1], b[0] - a[1]))
    dy = max(0.0, max(a[2] - b[3], b[2] - a[3]))
    dz = max(0.0, max(a[4] - b[5], b[4] - a[5]))
    return dx, dy, dz


def aabb_overlap(a, b):
    ox = min(a[1], b[1]) - max(a[0], b[0])
    oy = min(a[3], b[3]) - max(a[2], b[2])
    oz = min(a[5], b[5]) - max(a[4], b[4])
    return min(ox, oy, oz) if (ox > 0.0 and oy > 0.0 and oz > 0.0) else 0.0


def build_busway_supports(bw_segs, chw_segs):
    """Place under-floor support pedestals (40x40 mm, z=-600..-347) along BW-1 at <=1400 mm spacing,
    automatically avoiding any CHW-1 insulated pipe crossing."""
    chw_boxes = [seg_aabb(s, extra_r=CHW_INS + 40.0) for s in chw_segs]
    supports = []
    idx = 0
    max_span = 0.0
    for seg in bw_segs:
        x0, y0, _ = seg["p0"]
        x1, y1, _ = seg["p1"]
        L = seg_length_mm(seg)
        n_spans = max(1, int(math.ceil(L / 1400.0)))
        step = L / n_spans
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        # Place pedestals at interior points & near ends (inset 100 mm from joints)
        ts = [100.0 + (L - 200.0) * k / n_spans for k in range(n_spans + 1)] if L > 300.0 else [L / 2.0]
        clean_ts = []
        for t in ts:
            chosen_t = t
            for shift in (0.0, 160.0, -160.0, 260.0, -260.0):
                tt = max(60.0, min(L - 60.0, t + shift))
                px, py = x0 + tt * ux, y0 + tt * uy
                box = (px - 20.0, px + 20.0, py - 20.0, py + 20.0, Z_SLAB_TOP, Z_BW_CL - BW_H / 2.0)
                if all(aabb_overlap(box, cb) == 0.0 for cb in chw_boxes):
                    chosen_t = tt
                    break
            clean_ts.append(chosen_t)
        clean_ts.sort()
        for k in range(len(clean_ts) - 1):
            max_span = max(max_span, clean_ts[k + 1] - clean_ts[k])
        for tt in clean_ts:
            idx += 1
            px, py = x0 + tt * ux, y0 + tt * uy
            supports.append({
                "name": f"BW-SUP-{idx:03d}",
                "seg_name": seg["name"],
                "cx": px, "cy": py,
                "w": 40.0, "d": 40.0,
                "z0": Z_SLAB_TOP, "z1": Z_BW_CL - BW_H / 2.0,
                "spacing_mm": round(step, 1),
            })
    return supports, max_span


def build_service_taps(all_crahs, ct_segs, bw_segs, chw_segs):
    """Build explicit zero-clash tap / termination proxies for each row and CRAH."""
    taps = []
    # CT-1 row terminations (underneath CT-1 at z = [-202, -187], 2 per hot aisle = 8 total across 4 rows)
    ct_tap_pts = [
        ("CT-TAP-A-W", "Row A West", 6000.0, 4150.0),
        ("CT-TAP-A-E", "Row A East", 15000.0, 4150.0),
        ("CT-TAP-B-W", "Row B West", 6600.0, 4150.0),
        ("CT-TAP-B-E", "Row B East", 15600.0, 4150.0),
        ("CT-TAP-C-W", "Row C West", 6000.0, 9550.0),
        ("CT-TAP-C-E", "Row C East", 15000.0, 9550.0),
        ("CT-TAP-D-W", "Row D West", 6600.0, 9550.0),
        ("CT-TAP-D-E", "Row D East", 15600.0, 9550.0),
    ]
    for name, target, cx, cy in ct_tap_pts:
        taps.append({
            "name": name, "obj_type": "CableTrayTermination", "service": "CT-1",
            "target": target, "cx": cx, "cy": cy, "w": 40.0, "d": 40.0,
            "z0": Z_CT_CL - CT_H / 2.0 - 15.0, "z1": Z_CT_CL - CT_H / 2.0,
        })

    # BW-1 busway tap-off boxes (atop BW-1 at z = [-200, -185], 2 per row = 8 total)
    bw_tap_pts = [
        ("BW-TAP-A-W", "Row A West", 6000.0, 4880.0),
        ("BW-TAP-A-E", "Row A East", 15000.0, 4880.0),
        ("BW-TAP-B-W", "Row B West", 6600.0, 4880.0),
        ("BW-TAP-B-E", "Row B East", 15600.0, 4880.0),
        ("BW-TAP-C-W", "Row C West", 6000.0, 10280.0),
        ("BW-TAP-C-E", "Row C East", 15000.0, 10280.0),
        ("BW-TAP-D-W", "Row D West", 6600.0, 10280.0),
        ("BW-TAP-D-E", "Row D East", 15600.0, 10280.0),
    ]
    for name, target, cx, cy in bw_tap_pts:
        taps.append({
            "name": name, "obj_type": "BuswayTap", "service": "BW-1",
            "target": target, "cx": cx, "cy": cy, "w": 40.0, "d": 40.0,
            "z0": Z_BW_CL + BW_H / 2.0, "z1": Z_BW_CL + BW_H / 2.0 + 15.0,
        })

    # CHW-1 CRAH isolation / branch terminations (above insulated pipe at z = [-415, -400], 1 per CRAH = 16 total)
    used_xy = []
    for crah in all_crahs:
        cx_c = 0.5 * (crah["x0"] + crah["x1"])
        cy_c = 0.5 * (crah["y0"] + crah["y1"])
        # Closest point on any CHW-1 segment
        best_pt, best_d = None, 1e9
        for s in chw_segs:
            x0, y0, _ = s["p0"]
            x1, y1, _ = s["p1"]
            vx, vy = x1 - x0, y1 - y0
            l2 = vx * vx + vy * vy
            t = 0.0 if l2 < 1e-9 else max(0.0, min(1.0, ((cx_c - x0) * vx + (cy_c - y0) * vy) / l2))
            px, py = x0 + t * vx, y0 + t * vy
            d = math.hypot(cx_c - px, cy_c - py)
            if d < best_d:
                best_d = d
                best_pt = (px, py)
        tx, ty = best_pt
        # Avoid two CRAH taps stacking on identical X (e.g. Row A & Row B both at x=4500)
        while any(abs(tx - ux) < 55.0 and abs(ty - uy) < 55.0 for ux, uy in used_xy):
            tx += 80.0
        used_xy.append((tx, ty))
        taps.append({
            "name": f"CHW-TAP-{crah['name']}", "obj_type": "ChilledWaterTermination", "service": "CHW-1",
            "target": crah["name"], "cx": tx, "cy": ty, "w": 40.0, "d": 40.0,
            "z0": -415.0, "z1": -400.0,
        })
    return taps


# ==============================================================================
# 4. IFC4 MODEL CONSTRUCTION (mm project units, m placement matrices, 2D profiles)
# ==============================================================================

_GUID_COUNTER = 0


def det_guid() -> str:
    """Deterministic IFC GlobalId."""
    global _GUID_COUNTER
    _GUID_COUNTER += 1
    u = uuid.uuid5(uuid.NAMESPACE_DNS, f"hall_seed005_d100.{_GUID_COUNTER}")
    return ifcopenshell.guid.compress(u.hex)


def make_matrix(x_mm: float, y_mm: float, z_mm: float, rot_z_deg: float = 0.0) -> np.ndarray:
    """4x4 placement matrix with translation in METRES (as required by ifcopenshell.api)."""
    if rot_z_deg == 0.0:
        c, s = 1.0, 0.0
    elif rot_z_deg == 180.0:
        c, s = -1.0, 0.0
    else:
        th = math.radians(rot_z_deg)
        c, s = math.cos(th), math.sin(th)
    return np.array([
        [c, -s, 0.0, x_mm / 1000.0],
        [s,  c, 0.0, y_mm / 1000.0],
        [0.0, 0.0, 1.0, z_mm / 1000.0],
        [0.0, 0.0, 0.0, 1.0],
    ], dtype=float)


def make_axis_matrix(origin_mm, x_axis, z_axis) -> np.ndarray:
    """4x4 placement matrix with custom local axes and translation in METRES."""
    za = np.array(z_axis, dtype=float)
    za = za / np.linalg.norm(za)
    xa = np.array(x_axis, dtype=float)
    xa = xa / np.linalg.norm(xa)
    ya = np.cross(za, xa)
    M = np.eye(4, dtype=float)
    M[:3, 0] = xa
    M[:3, 1] = ya
    M[:3, 2] = za
    M[:3, 3] = np.array(origin_mm, dtype=float) / 1000.0
    return M


def make_rect_extrusion(ifc, body_ctx, w_mm: float, d_mm: float, h_mm: float):
    """Centered 2D rectangle profile extruded +Z by h_mm (2D profile points only)."""
    pos2d = ifc.createIfcAxis2Placement2D(
        ifc.createIfcCartesianPoint((0.0, 0.0)),
        ifc.createIfcDirection((1.0, 0.0)),
    )
    prof = ifc.createIfcRectangleProfileDef("AREA", None, pos2d, float(w_mm), float(d_mm))
    pos3d = ifc.createIfcAxis2Placement3D(
        ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)),
        ifc.createIfcDirection((0.0, 0.0, 1.0)),
        ifc.createIfcDirection((1.0, 0.0, 0.0)),
    )
    solid = ifc.createIfcExtrudedAreaSolid(
        prof, pos3d, ifc.createIfcDirection((0.0, 0.0, 1.0)), float(h_mm)
    )
    return ifc.createIfcShapeRepresentation(body_ctx, "Body", "SweptSolid", [solid])


def make_circle_extrusion(ifc, body_ctx, radius_mm: float, length_mm: float):
    """Centered 2D circle profile extruded +Z by length_mm (2D profile points only)."""
    pos2d = ifc.createIfcAxis2Placement2D(
        ifc.createIfcCartesianPoint((0.0, 0.0)),
        ifc.createIfcDirection((1.0, 0.0)),
    )
    prof = ifc.createIfcCircleProfileDef("AREA", None, pos2d, float(radius_mm))
    pos3d = ifc.createIfcAxis2Placement3D(
        ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)),
        ifc.createIfcDirection((0.0, 0.0, 1.0)),
        ifc.createIfcDirection((1.0, 0.0, 0.0)),
    )
    solid = ifc.createIfcExtrudedAreaSolid(
        prof, pos3d, ifc.createIfcDirection((0.0, 0.0, 1.0)), float(length_mm)
    )
    return ifc.createIfcShapeRepresentation(body_ctx, "Body", "SweptSolid", [solid])


def make_poly_extrusion(ifc, body_ctx, poly_xy_mm, height_mm: float):
    """2D closed polygon profile (2D points only) extruded +Z by height_mm."""
    pts = [ifc.createIfcCartesianPoint((float(x), float(y))) for x, y in poly_xy_mm]
    pts.append(pts[0])
    curve = ifc.createIfcPolyline(pts)
    prof = ifc.createIfcArbitraryClosedProfileDef("AREA", None, curve)
    pos3d = ifc.createIfcAxis2Placement3D(
        ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)),
        ifc.createIfcDirection((0.0, 0.0, 1.0)),
        ifc.createIfcDirection((1.0, 0.0, 0.0)),
    )
    solid = ifc.createIfcExtrudedAreaSolid(
        prof, pos3d, ifc.createIfcDirection((0.0, 0.0, 1.0)), float(height_mm)
    )
    return ifc.createIfcShapeRepresentation(body_ctx, "Body", "SweptSolid", [solid])


def assign_shape(ifc, elem, shape_rep):
    elem.Representation = ifc.createIfcProductDefinitionShape(None, None, [shape_rep])


def add_pset(ifc, elem, pset_name: str, props: dict):
    pset = ifcopenshell.api.pset.add_pset(ifc, product=elem, name=pset_name)
    ifcopenshell.api.pset.edit_pset(ifc, pset=pset, properties=props)


def build_ifc(out_ifc_path: str):
    global _GUID_COUNTER
    _GUID_COUNTER = 0

    racks, inrow_crahs, row_bounds = build_racks_and_inrow_crahs()
    perim_crahs = [
        dict(c, row="", placement="PERIMETER", z0=0.0, z1=Z_CABINET_TOP,
             width=1200.0, depth=900.0, height=Z_CABINET_TOP,
             capacity_kw=100.0, airflow_m3h=20000.0, branch="DN100")
        for c in PERIMETER_CRAHS
    ]
    all_crahs = perim_crahs + inrow_crahs
    sprinklers = build_sprinklers()
    ct_segs, ct_links, bw_segs, bw_links, chw_segs, chw_links = build_mep_routes()
    supports, max_bw_span = build_busway_supports(bw_segs, chw_segs)
    taps = build_service_taps(all_crahs, ct_segs, bw_segs, chw_segs)

    # Pre-compute diagnostic clearances
    ct_aabbs = [seg_aabb(s) for s in ct_segs]
    bw_aabbs = [seg_aabb(s) for s in bw_segs]
    chw_aabbs_ins = [seg_aabb(s, extra_r=CHW_INS) for s in chw_segs]
    min_ct_bw_sep = min(max(aabb_sep_axes(a, b)) for a in ct_aabbs for b in bw_aabbs)

    # Initialize IFC4 file with millimetre length units
    ifc = ifcopenshell.api.project.create_file(version="IFC4")
    project = ifcopenshell.api.root.create_entity(ifc, ifc_class="IfcProject", name="MDC-Hall-seed005-d100")
    project.GlobalId = det_guid()

    length_unit = ifcopenshell.api.unit.add_si_unit(ifc, unit_type="LENGTHUNIT", prefix="MILLI")
    area_unit = ifcopenshell.api.unit.add_si_unit(ifc, unit_type="AREAUNIT")
    vol_unit = ifcopenshell.api.unit.add_si_unit(ifc, unit_type="VOLUMEUNIT")
    angle_unit = ifcopenshell.api.unit.add_si_unit(ifc, unit_type="PLANEANGLEUNIT")
    ifcopenshell.api.unit.assign_unit(ifc, units=[length_unit, area_unit, vol_unit, angle_unit])

    model_ctx = ifcopenshell.api.context.add_context(ifc, context_type="Model")
    body_ctx = ifcopenshell.api.context.add_context(
        ifc, context_type="Model", context_identifier="Body",
        target_view="MODEL_VIEW", parent=model_ctx,
    )

    # Spatial structure: Project -> Site -> Building -> Storey -> Space (INTERNAL)
    site = ifcopenshell.api.root.create_entity(ifc, ifc_class="IfcSite", name="Site")
    site.GlobalId = det_guid()
    building = ifcopenshell.api.root.create_entity(ifc, ifc_class="IfcBuilding", name="DataCenterBuilding")
    building.GlobalId = det_guid()
    storey = ifcopenshell.api.root.create_entity(ifc, ifc_class="IfcBuildingStorey", name="Level 0")
    storey.GlobalId = det_guid()
    storey.Elevation = 0.0
    space = ifcopenshell.api.root.create_entity(
        ifc, ifc_class="IfcSpace", predefined_type="INTERNAL", name="DataHall"
    )
    space.GlobalId = det_guid()
    space.CompositionType = "ELEMENT"

    ifcopenshell.api.aggregate.assign_object(ifc, relating_object=project, products=[site])
    ifcopenshell.api.aggregate.assign_object(ifc, relating_object=site, products=[building])
    ifcopenshell.api.aggregate.assign_object(ifc, relating_object=building, products=[storey])
    ifcopenshell.api.aggregate.assign_object(ifc, relating_object=storey, products=[space])

    for spatial_el in (site, building, storey, space):
        ifcopenshell.api.geometry.edit_object_placement(ifc, product=spatial_el, matrix=make_matrix(0, 0, 0))
    assign_shape(ifc, space, make_poly_extrusion(ifc, body_ctx, ROOM_POLYGON_MM, Z_SOFFIT))

    ct_len_m = sum(seg_length_mm(s) for s in ct_segs) / 1000.0
    bw_len_m = sum(seg_length_mm(s) for s in bw_segs) / 1000.0
    chw_len_m = sum(seg_length_mm(s) for s in chw_segs) / 1000.0

    add_pset(ifc, space, "Pset_DCM_DataHall", {
        "HallId": "hall_seed005_d100",
        "ClearHeightMm": Z_MIN_CLEAR_HEIGHT,
        "SoffitElevationMm": Z_SOFFIT,
        "PlenumDepthMm": abs(Z_SLAB_TOP),
        "AccessFloorThicknessMm": abs(Z_FLOOR_BOT),
        "UnderFloorPathwayZoneMm": 545.0,
        "OverheadPathwayZoneMm": 0.0,
        "TilePitchMm": 600.0,
        "StructuralGridMm": 7200.0,
        "StructuralGridOffsetMm": 150.0,
        "SprinklerDeflectorMm": Z_CEILING_DEFLECTOR,
        "SprinklerStandoffMm": SPRINKLER_STANDOFF,
        "MinTrayBuswaySeparationMm": round(min_ct_bw_sep, 2),
        "CableTrayTotalLengthM": round(ct_len_m, 3),
        "CableTrayUnderFloorLengthM": round(ct_len_m, 3),
        "CableTrayOverheadLengthM": 0.0,
        "BuswayTotalLengthM": round(bw_len_m, 3),
        "BuswayUnderFloorLengthM": round(bw_len_m, 3),
        "BuswayOverheadLengthM": 0.0,
        "ChilledWaterTotalLengthM": round(chw_len_m, 3),
        "ChilledWaterUnderFloorLengthM": round(chw_len_m, 3),
        "ChilledWaterOverheadLengthM": 0.0,
        "MaxBuswaySupportSpanMm": round(max_bw_span, 1),
    })

    contained = []

    # --- Access Floor (IfcCovering / FLOORING): 35 mm panel from z=-35 to z=0 ---
    floor = ifcopenshell.api.root.create_entity(
        ifc, ifc_class="IfcCovering", predefined_type="FLOORING", name="AccessFloor"
    )
    floor.GlobalId = det_guid()
    ifcopenshell.api.geometry.edit_object_placement(ifc, product=floor, matrix=make_matrix(0.0, 0.0, Z_FLOOR_BOT))
    assign_shape(ifc, floor, make_poly_extrusion(ifc, body_ctx, ROOM_POLYGON_MM, abs(Z_FLOOR_BOT)))
    add_pset(ifc, floor, "Pset_DCM_AccessFloor", {
        "TilePitchMm": 600.0, "PanelThicknessMm": 35.0, "TopElevationMm": 0.0,
        "BottomElevationMm": -35.0, "PlenumDepthMm": 600.0, "SlabTopElevationMm": -600.0,
    })
    contained.append(floor)

    # --- Structural Columns (8 x IfcColumn / COLUMN): 600x600 mm, z=0..3050 ---
    for cname, grid_ref, cx, cy in COLUMNS:
        col = ifcopenshell.api.root.create_entity(
            ifc, ifc_class="IfcColumn", predefined_type="COLUMN", name=cname
        )
        col.GlobalId = det_guid()
        ifcopenshell.api.geometry.edit_object_placement(ifc, product=col, matrix=make_matrix(cx, cy, 0.0))
        assign_shape(ifc, col, make_rect_extrusion(ifc, body_ctx, COL_SIZE, COL_SIZE, Z_SOFFIT))
        add_pset(ifc, col, "Pset_DCM_Column", {
            "GridRef": grid_ref, "WidthMm": COL_SIZE, "DepthMm": COL_SIZE, "HeightMm": Z_SOFFIT,
        })
        contained.append(col)

    # --- Cabinets / Racks (94 x IfcFurniture / USERDEFINED / ObjectType="Rack") ---
    # Local +Y = front face -> NORTH = 0 deg, SOUTH = 180 deg, rotated about footprint centre
    for rk in racks:
        el = ifcopenshell.api.root.create_entity(
            ifc, ifc_class="IfcFurniture", predefined_type="USERDEFINED", name=rk["name"]
        )
        el.GlobalId = det_guid()
        el.ObjectType = "Rack"
        cx = 0.5 * (rk["x0"] + rk["x1"])
        cy = 0.5 * (rk["y0"] + rk["y1"])
        rot = 0.0 if rk["facing"] == "NORTH" else 180.0
        ifcopenshell.api.geometry.edit_object_placement(ifc, product=el, matrix=make_matrix(cx, cy, 0.0, rot))
        assign_shape(ifc, el, make_rect_extrusion(ifc, body_ctx, rk["width"], rk["depth"], rk["height"]))
        add_pset(ifc, el, "Pset_DCM_Rack", {
            "Row": rk["row"], "BayIndex": rk["bay_index"], "RackType": rk["rack_type"],
            "WidthMm": rk["width"], "DepthMm": rk["depth"], "HeightMm": rk["height"],
            "RackUnits": rk["ru"], "PowerKw": rk["power_kw"], "WeightKg": rk["weight_kg"],
            "Facing": rk["facing"], "RotationDeg": rot, "TileAddress": rk["tile"],
        })
        contained.append(el)

    # --- CRAH Units (16 x IfcUnitaryEquipment / AIRHANDLER) ---
    for crah in all_crahs:
        el = ifcopenshell.api.root.create_entity(
            ifc, ifc_class="IfcUnitaryEquipment", predefined_type="AIRHANDLER", name=crah["name"]
        )
        el.GlobalId = det_guid()
        cx = 0.5 * (crah["x0"] + crah["x1"])
        cy = 0.5 * (crah["y0"] + crah["y1"])
        rot = 0.0 if crah["facing"] == "NORTH" else 180.0
        ifcopenshell.api.geometry.edit_object_placement(ifc, product=el, matrix=make_matrix(cx, cy, 0.0, rot))
        assign_shape(ifc, el, make_rect_extrusion(ifc, body_ctx, crah["width"], crah["depth"], crah["height"]))
        add_pset(ifc, el, "Pset_DCM_CRAH", {
            "Placement": crah["placement"], "Row": crah["row"],
            "WidthMm": crah["width"], "DepthMm": crah["depth"], "HeightMm": crah["height"],
            "CapacityKw": crah["capacity_kw"], "AirflowM3h": crah["airflow_m3h"],
            "BranchSize": crah["branch"], "Facing": crah["facing"], "TileAddress": crah["tile"],
        })
        contained.append(el)

    # --- PDUs (4 x IfcElectricDistributionBoard / DISTRIBUTIONBOARD) ---
    for pdu in PDUS:
        el = ifcopenshell.api.root.create_entity(
            ifc, ifc_class="IfcElectricDistributionBoard", predefined_type="DISTRIBUTIONBOARD", name=pdu["name"]
        )
        el.GlobalId = det_guid()
        w = pdu["x1"] - pdu["x0"]
        d = pdu["y1"] - pdu["y0"]
        cx = 0.5 * (pdu["x0"] + pdu["x1"])
        cy = 0.5 * (pdu["y0"] + pdu["y1"])
        rot = 0.0 if pdu["facing"] == "NORTH" else 180.0
        ifcopenshell.api.geometry.edit_object_placement(ifc, product=el, matrix=make_matrix(cx, cy, 0.0, rot))
        assign_shape(ifc, el, make_rect_extrusion(ifc, body_ctx, w, d, Z_PDU_TOP))
        # Diagnostic #1: vertical & horizontal clearance from PDU top (1959) to nearest CHW pipe
        pbox = (pdu["x0"], pdu["x1"], pdu["y0"], pdu["y1"], 0.0, Z_PDU_TOP)
        min_h_chw = min(math.hypot(aabb_sep_axes(pbox, cb)[0], aabb_sep_axes(pbox, cb)[1]) for cb in chw_aabbs_ins)
        vert_to_chw = Z_PDU_TOP - (Z_CHW_CL + CHW_INS_OD / 2.0)  # CHW is below floor (-417.45 vs +1959)
        add_pset(ifc, el, "Pset_DCM_PDU", {
            "ServesRow": pdu["row"], "WidthMm": w, "DepthMm": d, "HeightMm": Z_PDU_TOP,
            "RatingKva": 225.0, "WorkingSpaceMm": 900.0, "DedicatedSpaceHeightMm": 1800.0,
            "Facing": pdu["facing"], "TileAddress": pdu["tile"],
            "ChwInDedicatedSpace": False,
            "NearestChwHorizontalClearanceMm": round(min_h_chw, 1),
            "VerticalClearancePduTopToChwTopMm": round(vert_to_chw, 1),
        })
        contained.append(el)

    # --- Cold-Aisle Containment CAC-BC (4 roof panels + 4 end doors) ---
    cac_w = CAC_Y1 - CAC_Y0  # 1530.0 mm
    cac_cy = 0.5 * (CAC_Y0 + CAC_Y1)
    for rname, x0, x1 in CAC_ROOF_PANELS:
        el = ifcopenshell.api.root.create_entity(
            ifc, ifc_class="IfcBuildingElementProxy", predefined_type="USERDEFINED", name=rname
        )
        el.GlobalId = det_guid()
        el.ObjectType = "ContainmentRoof"
        ifcopenshell.api.geometry.edit_object_placement(
            ifc, product=el, matrix=make_matrix(0.5 * (x0 + x1), cac_cy, Z_CAC_ROOF_BOT)
        )
        assign_shape(ifc, el, make_rect_extrusion(ifc, body_ctx, x1 - x0, cac_w, Z_CAC_ROOF_THK))
        add_pset(ifc, el, "Pset_DCM_Containment", {
            "AisleTag": "CAC-BC", "ContainsRows": "B/C", "ComponentType": "ROOF_PANEL",
            "RoofWidthMm": cac_w, "RoofThicknessMm": Z_CAC_ROOF_THK, "RoofUndersideMm": Z_CAC_ROOF_BOT,
            "PanelLengthMm": x1 - x0,
        })
        contained.append(el)

    for dname, x0, x1 in CAC_END_DOORS:
        el = ifcopenshell.api.root.create_entity(
            ifc, ifc_class="IfcBuildingElementProxy", predefined_type="USERDEFINED", name=dname
        )
        el.GlobalId = det_guid()
        el.ObjectType = "ContainmentDoor"
        ifcopenshell.api.geometry.edit_object_placement(
            ifc, product=el, matrix=make_matrix(0.5 * (x0 + x1), cac_cy, 0.0)
        )
        assign_shape(ifc, el, make_rect_extrusion(ifc, body_ctx, x1 - x0, cac_w, Z_CAC_DOOR_H))
        add_pset(ifc, el, "Pset_DCM_Containment", {
            "AisleTag": "CAC-BC", "ContainsRows": "B/C", "ComponentType": "END_DOOR",
            "DoorThicknessMm": x1 - x0, "DoorWidthMm": cac_w, "DoorHeightMm": Z_CAC_DOOR_H,
        })
        contained.append(el)

    # --- Sprinkler Heads (104 x IfcFireSuppressionTerminal / SPRINKLER) ---
    for spk in sprinklers:
        el = ifcopenshell.api.root.create_entity(
            ifc, ifc_class="IfcFireSuppressionTerminal", predefined_type="SPRINKLER", name=spk["name"]
        )
        el.GlobalId = det_guid()
        zd = spk["z_deflector"]
        ifcopenshell.api.geometry.edit_object_placement(ifc, product=el, matrix=make_matrix(spk["x"], spk["y"], zd))
        assign_shape(ifc, el, make_circle_extrusion(ifc, body_ctx, 25.0, 25.4))
        # Diagnostic #1: vertical clearance from deflector to top of each service (all under-floor!)
        add_pset(ifc, el, "Pset_DCM_Sprinkler", {
            "Location": spk["location"],
            "DeflectorElevationMm": zd,
            "StandoffMm": SPRINKLER_STANDOFF,
            "MaxProtectionAreaM2": 20.9,
            "MaxSpacingMm": 4600.0,
            "VerticalClearanceToTrayTopMm": round(zd - (Z_CT_CL + CT_H / 2.0), 1),
            "VerticalClearanceToBuswayTopMm": round(zd - (Z_BW_CL + BW_H / 2.0), 1),
            "VerticalClearanceToChwTopMm": round(zd - (Z_CHW_CL + CHW_INS_OD / 2.0), 1),
        })
        contained.append(el)

    # --- MEP Systems & Segments ---
    sys_ct = ifcopenshell.api.system.add_system(ifc, ifc_class="IfcDistributionSystem")
    sys_ct.GlobalId = det_guid()
    sys_ct.Name = "CT-1 Telecom Cable Tray"
    sys_ct.PredefinedType = "DATA"
    add_pset(ifc, sys_ct, "Pset_DCM_ServiceSummary", {
        "ServiceTag": "CT-1", "TotalLengthM": round(ct_len_m, 3),
        "UnderFloorLengthM": round(ct_len_m, 3), "OverheadLengthM": 0.0,
        "ClearHeightBandLengthM": 0.0, "TierElevationMm": Z_CT_CL,
        "MinSeparationToBuswayMm": round(min_ct_bw_sep, 2),
    })

    sys_bw = ifcopenshell.api.system.add_system(ifc, ifc_class="IfcDistributionSystem")
    sys_bw.GlobalId = det_guid()
    sys_bw.Name = "BW-1 Power Busway"
    sys_bw.PredefinedType = "ELECTRICAL"
    add_pset(ifc, sys_bw, "Pset_DCM_ServiceSummary", {
        "ServiceTag": "BW-1", "TotalLengthM": round(bw_len_m, 3),
        "UnderFloorLengthM": round(bw_len_m, 3), "OverheadLengthM": 0.0,
        "ClearHeightBandLengthM": 0.0, "TierElevationMm": Z_BW_CL,
        "MinSeparationToTrayMm": round(min_ct_bw_sep, 2),
        "MaxSupportSpanMm": round(max_bw_span, 1),
    })

    sys_chw = ifcopenshell.api.system.add_system(ifc, ifc_class="IfcDistributionSystem")
    sys_chw.GlobalId = det_guid()
    sys_chw.Name = "CHW-1 Chilled Water"
    sys_chw.PredefinedType = "CHILLEDWATER"
    add_pset(ifc, sys_chw, "Pset_DCM_ServiceSummary", {
        "ServiceTag": "CHW-1", "TotalLengthM": round(chw_len_m, 3),
        "UnderFloorLengthM": round(chw_len_m, 3), "OverheadLengthM": 0.0,
        "ClearHeightBandLengthM": 0.0, "TierElevationMm": Z_CHW_CL,
        "OuterDiameterMm": CHW_OD, "InsulationThicknessMm": CHW_INS,
    })

    def create_mep_segment(seg, ifc_class, pred_type, is_pipe=False):
        el = ifcopenshell.api.root.create_entity(
            ifc, ifc_class=ifc_class, predefined_type=pred_type, name=seg["name"]
        )
        el.GlobalId = det_guid()
        x0, y0, z0 = seg["p0"]
        x1, y1, z1 = seg["p1"]
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        L = math.sqrt(dx * dx + dy * dy + dz * dz)
        if abs(dx) > 1e-6:
            # Extrude along +X (local Z = sign(dx)*(1,0,0), local X = (0,1,0) or (0,-1,0) so local Y = (0,0,1))
            sx = 1.0 if dx > 0 else -1.0
            M = make_axis_matrix((x0, y0, z0), (0.0, sx, 0.0), (sx, 0.0, 0.0))
            # Check: cross(Z, X) = cross((sx,0,0), (0,sx,0)) = (0,0,sx^2) = (0,0,+1) -> local Y = global +Z!
        else:
            sy = 1.0 if dy > 0 else -1.0
            M = make_axis_matrix((x0, y0, z0), (-sy, 0.0, 0.0), (0.0, sy, 0.0))
            # Check: cross(Z, X) = cross((0,sy,0), (-sy,0,0)) = (0,0,sy^2) = (0,0,+1) -> local Y = global +Z!
        ifcopenshell.api.geometry.edit_object_placement(ifc, product=el, matrix=M)
        if is_pipe:
            assign_shape(ifc, el, make_circle_extrusion(ifc, body_ctx, seg["w"] / 2.0, L))
        else:
            # Profile local X = horizontal width (w), local Y = vertical height (h)
            assign_shape(ifc, el, make_rect_extrusion(ifc, body_ctx, seg["w"], seg["h"], L))
        return el, L

    def connect_segments(elems, links, prefix):
        for k, (i, j) in enumerate(links, start=1):
            ifc.createIfcRelConnectsElements(
                det_guid(), None, f"{prefix}_CONN_{k:02d}", None, None, elems[i], elems[j]
            )

    ct_elems = []
    for seg in ct_segs:
        el, L = create_mep_segment(seg, "IfcCableCarrierSegment", "CABLETRAYSEGMENT", is_pipe=False)
        a = seg_aabb(seg)
        sep_bw = min(max(aabb_sep_axes(a, b)) for b in bw_aabbs)
        add_pset(ifc, el, "Pset_DCM_CableTray", {
            "Tag": "CT-1", "TrayType": "LADDER", "WidthMm": CT_W, "HeightMm": CT_H,
            "LengthMm": round(L, 1), "Zone": "UNDER_FLOOR_PLENUM",
            "CentrelineElevationMm": Z_CT_CL, "TopElevationMm": Z_CT_CL + CT_H / 2.0,
            "BottomElevationMm": Z_CT_CL - CT_H / 2.0,
            "MinSeparationToBuswayMm": round(sep_bw, 1),
        })
        ct_elems.append(el)
        contained.append(el)
    ifcopenshell.api.system.assign_system(ifc, products=ct_elems, system=sys_ct)
    connect_segments(ct_elems, ct_links, "CT1")

    bw_elems = []
    for seg in bw_segs:
        el, L = create_mep_segment(seg, "IfcCableSegment", "BUSBARSEGMENT", is_pipe=False)
        a = seg_aabb(seg)
        sep_ct = min(max(aabb_sep_axes(a, b)) for b in ct_aabbs)
        add_pset(ifc, el, "Pset_DCM_Busway", {
            "Tag": "BW-1", "WidthMm": BW_W, "HeightMm": BW_H,
            "LengthMm": round(L, 1), "Zone": "UNDER_FLOOR_PLENUM",
            "CentrelineElevationMm": Z_BW_CL, "TopElevationMm": Z_BW_CL + BW_H / 2.0,
            "BottomElevationMm": Z_BW_CL - BW_H / 2.0,
            "MaxSupportSpacingMm": 1500.0,
            "MinSeparationToTrayMm": round(sep_ct, 1),
        })
        bw_elems.append(el)
        contained.append(el)
    ifcopenshell.api.system.assign_system(ifc, products=bw_elems, system=sys_bw)
    connect_segments(bw_elems, bw_links, "BW1")

    chw_elems = []
    for seg in chw_segs:
        el, L = create_mep_segment(seg, "IfcPipeSegment", "RIGIDSEGMENT", is_pipe=True)
        add_pset(ifc, el, "Pset_DCM_ChilledWater", {
            "Tag": "CHW-1", "NominalDiameter": "DN100", "OuterDiameterMm": CHW_OD,
            "InsulationThicknessMm": CHW_INS, "InsulatedOuterDiameterMm": CHW_INS_OD,
            "LengthMm": round(L, 1), "Zone": "UNDER_FLOOR_PLENUM",
            "CentrelineElevationMm": Z_CHW_CL,
            "TopInsulatedElevationMm": Z_CHW_CL + CHW_INS_OD / 2.0,
            "BottomInsulatedElevationMm": Z_CHW_CL - CHW_INS_OD / 2.0,
        })
        chw_elems.append(el)
        contained.append(el)
    ifcopenshell.api.system.assign_system(ifc, products=chw_elems, system=sys_chw)
    connect_segments(chw_elems, chw_links, "CHW1")

    # --- Optional Supports / Hangers (BW-1 under-floor pedestals <= 1400 mm spacing) ---
    for sup in supports:
        el = ifcopenshell.api.root.create_entity(
            ifc, ifc_class="IfcBuildingElementProxy", predefined_type="USERDEFINED", name=sup["name"]
        )
        el.GlobalId = det_guid()
        el.ObjectType = "BuswaySupport"
        ifcopenshell.api.geometry.edit_object_placement(
            ifc, product=el, matrix=make_matrix(sup["cx"], sup["cy"], sup["z0"])
        )
        assign_shape(ifc, el, make_rect_extrusion(ifc, body_ctx, sup["w"], sup["d"], sup["z1"] - sup["z0"]))
        add_pset(ifc, el, "Pset_DCM_Support", {
            "Service": "BW-1", "Segment": sup["seg_name"],
            "MaxAllowedSpacingMm": 1500.0, "DesignSpacingMm": sup["spacing_mm"],
        })
        contained.append(el)

    # --- Optional Service Drops / Terminations / Taps ---
    for tap in taps:
        el = ifcopenshell.api.root.create_entity(
            ifc, ifc_class="IfcBuildingElementProxy", predefined_type="USERDEFINED", name=tap["name"]
        )
        el.GlobalId = det_guid()
        el.ObjectType = tap["obj_type"]
        ifcopenshell.api.geometry.edit_object_placement(
            ifc, product=el, matrix=make_matrix(tap["cx"], tap["cy"], tap["z0"])
        )
        assign_shape(ifc, el, make_rect_extrusion(ifc, body_ctx, tap["w"], tap["d"], tap["z1"] - tap["z0"]))
        add_pset(ifc, el, "Pset_DCM_Termination", {
            "Service": tap["service"], "Target": tap["target"],
            "ElevationMm": tap["z0"],
        })
        contained.append(el)

    # Assign all products to DataHall IfcSpace
    ifcopenshell.api.spatial.assign_container(ifc, relating_structure=space, products=contained)

    # Write IFC4 file
    os.makedirs(os.path.dirname(os.path.abspath(out_ifc_path)), exist_ok=True)
    ifc.write(out_ifc_path)

    # Write drawing-note reconciliation log next to the IFC
    recon_path = os.path.join(os.path.dirname(os.path.abspath(out_ifc_path)), "reconciliation.json")
    reconciliation = {
        "hall_id": "hall_seed005_d100",
        "ifc_path": out_ifc_path,
        "summary": {
            "racks": len(racks),
            "crahs": len(all_crahs),
            "pdus": len(PDUS),
            "columns": len(COLUMNS),
            "containment_roof_panels": len(CAC_ROOF_PANELS),
            "containment_end_doors": len(CAC_END_DOORS),
            "sprinklers": len(sprinklers),
            "busway_supports": len(supports),
            "service_taps_terminations": len(taps),
            "route_lengths_m": {
                "CT-1": round(ct_len_m, 3),
                "BW-1": round(bw_len_m, 3),
                "CHW-1": round(chw_len_m, 3),
                "total": round(ct_len_m + bw_len_m + chw_len_m, 3),
                "under_floor_split_pct": 100.0,
                "overhead_split_pct": 0.0,
            },
            "achieved_clearances_mm": {
                "min_tray_busway_separation_mm": round(min_ct_bw_sep, 2),
                "min_ceiling_sprinkler_to_tray_mm": round(Z_CEILING_DEFLECTOR - (Z_CT_CL + CT_H / 2.0), 1),
                "min_in_aisle_sprinkler_to_tray_mm": round(Z_IN_AISLE_DEFLECTOR - (Z_CT_CL + CT_H / 2.0), 1),
                "min_under_floor_tray_to_panel_underside_mm": round(Z_FLOOR_BOT - (Z_CT_CL + CT_H / 2.0), 1),
                "max_busway_unsupported_span_mm": round(max_bw_span, 1),
            },
        },
        "notes_reconciled": [
            {"sheet": "A-101", "note": "Room outline 27000 x 24000 mm with 8400 x 8400 mm NE cutout (no slab)",
             "application": "Modeled L-shaped IfcSpace and IfcCovering(FLOORING) polygon verbatim."},
            {"sheet": "A-101", "note": "Access floor tile grid 600 mm; structural grid 7200 mm offset 150 mm (cols at 7050, 14250, 21450)",
             "application": "Placed 8 x 600x600 mm columns on 7050/14250/21450 grid; omitted 2-600 bays in Rows B & C per A-601."},
            {"sheet": "A-101", "note": "Row centrelines Y = 3000 (A), 5935 (B), 8400 (C), 11335 (D); 1800 mm hot aisles; 1200+ mm cross-aisle with common east edge x=12600",
             "application": "Placed all 94 racks and 12 in-row CRAHs exactly per schedule; cross-aisle east edge fixed at x=12600 mm."},
            {"sheet": "A-101", "note": "Each PDU front flush with row front face, 1800 mm east of row end",
             "application": "Placed PDU-01..04 (762x813x1959 mm) at AN05/AM10/AL14/AO19 flush with row fronts."},
            {"sheet": "A-301", "note": "Finished floor +/-0, access floor panel 35 mm (-35..0), slab top -600, soffit +3050, columns 0..3050",
             "application": "Modeled exact vertical datums; columns run 0..3050 mm; routes also clear column footprints in 2D."},
            {"sheet": "A-301", "note": "Minimum clear height 2600 mm (ANSI/TIA-942); sprinkler deflector +3024.6 mm; standoff 460 mm -> +2564.6 mm",
             "application": "Standoff falls 35.4 mm below 2600 mm clear height; zero overhead pathway zone exists, so all 3 services routed in under-floor plenum."},
            {"sheet": "A-301", "note": "Under-floor tray top >= 20 mm below access-floor panel underside (-35 - 20 = -55 mm) per ANSI/TIA-942-B 8.6.2",
             "application": "Placed CT-1 top at -60.0 mm (25.0 mm below panel underside), BW-1 top at -200.0 mm, CHW-1 insulated top at -417.45 mm."},
            {"sheet": "A-601", "note": "94 cabinets (44 C1, 44 C2, 2 N1, 4 N2; 2000 H, 42U, 8 kW, 1363 kg); 4 perimeter CRAHs (1200x900) + 12 in-row CRAHs; 4 PDUs (762x813x1959)",
             "application": "Modeled all 114 equipment items with exact footprints, heights, facing rotations about centre, and Pset_DCM_* metadata."},
            {"sheet": "A-602", "note": "CAC-BC cold-aisle containment: 4 roof panels (width 1530, thk 55.5, underside 2000) and 4 end doors (60 x 2055.5)",
             "application": "Modeled 4 roof panels split around columns A1/B1 and cross-aisle, plus 4 end doors flush outside segment ends."},
            {"sheet": "A-602", "note": "Pathway sections: CT-1 683x127 (300 mm from power), BW-1 128x147 (support 1500 mm max), CHW-1 DN100 OD 114.3 (insulate 25.4 mm); all OVERHEAD OR PLENUM",
             "application": "Modeled exact section profiles in under-floor plenum; planar-disjoint CT-1/BW-1 achieves >=314.5 mm horizontal separation everywhere."},
            {"sheet": "E-101", "note": "Busway + telecom entry at west wall (0, 12470); busway support spacing 1500 mm max; NEC 110.26(A) 900 mm PDU working space; NEC 110.26(E) 1800 mm dedicated space above PDU",
             "application": "Originated CT-1 and BW-1 symmetrically 360 mm from (0, 12470) to preserve >=314.5 mm separation inside 545 mm plenum; placed supports at <=1400 mm; kept CHW out of PDU dedicated space and footprints."},
            {"sheet": "M-101", "note": "CHW entry at west wall (0, 12470); serve all 12 in-row CRAHs (DN50 branch) and 4 perimeter CRAHs (DN100 branch); 25.4 mm insulation",
             "application": "Originated CHW-1 at exact (0, 12470); served all 4 rows and all 16 CRAHs within <=1835 mm (2D) / <=2370 mm (3D); maintained >=44.6 mm clearance beyond insulated OD."},
            {"sheet": "F-101", "note": "94 ceiling heads (+3024.6 mm, 2500x2500 grid, wall/column insets) + 10 in-aisle heads (+1890 mm under CAC-BC); 460 mm clear below every deflector; no sprinklers below access floor",
             "application": "Modeled all 104 heads verbatim; routing in under-floor plenum maintains >=1950 mm vertical clearance below in-aisle heads and >=3084.6 mm below ceiling heads."},
        ],
    }
    with open(recon_path, "w", encoding="utf-8") as f:
        json.dump(reconciliation, f, indent=2)


if __name__ == "__main__":
    default_out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.ifc")
    out_path = sys.argv[1] if len(sys.argv) > 1 else default_out
    build_ifc(out_path)
    print(f"Wrote IFC4 model to {out_path}")
