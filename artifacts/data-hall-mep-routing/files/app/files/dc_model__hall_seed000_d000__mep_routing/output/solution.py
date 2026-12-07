"""Meridian Data Center Phase 1 — Data Hall 1 Coordinated IFC4 BIM Model.

Self-contained deterministic generator that rebuilds the 27,000 x 21,000 mm
data hall and its complete fit-out from the seven issued-for-construction
drawings (A-101, A-301, A-601, A-602, M-101, E-101, F-101) and routes the
three MEP services (power busway BW-1, telecom cable tray CT-1, chilled-water
pipe CHW-1) clash-free and code-compliant.

Usage:
    python3 output/solution.py [out_path]
Defaults to output/model.ifc when no CLI argument is provided.
"""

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
import ifcopenshell.api.unit
import ifcopenshell.guid


# =============================================================================
# 1. BAKED-IN ARCHITECTURAL & EQUIPMENT DATA (RECONCILED FROM 7 SHEETS)
# =============================================================================

HALL_WIDTH_MM = 27000.0        # A-101: 45 tiles x 600 mm (East-West, X)
HALL_DEPTH_MM = 21000.0        # A-101: 35 tiles x 600 mm (South-North, Y)
SOFFIT_Z_MM = 3600.0           # A-301 / A-602: structural soffit elevation
STRUCT_SLAB_Z_MM = -900.0      # A-301 / A-602: structural slab top
ACCESS_FLOOR_THK_MM = 35.0     # A-301 Detail 2 & Note 6: panel -35 .. 0 mm
UNDER_PANEL_CLR_MM = 20.0      # A-301 Detail 2: ANSI/TIA-942-B 8.6.2 (-55 mm max)
MIN_HEADROOM_MM = 2600.0       # A-301 / A-602: ANSI/TIA-942 clear height
CEIL_SPK_DEFLECTOR_MM = 3575.0 # A-602 / F-101: 25 mm below +3600 soffit
AISLE_SPK_DEFLECTOR_MM = 1890.0 # A-301 Detail 3 / F-101: 110 mm below +2000 roof
SPK_STANDOFF_MM = 460.0        # F-101 Note 4: NFPA 13 8.5.5.2 (+3115 mm ceiling zone top)

CROSS_AISLE_EAST_MM = 11400.0  # A-101 Note 5 & A-601: common east edge of cross aisle
SERVICE_ENTRY_XY = (0.0, 9900.0)  # M-101 / E-101: west wall at Y = 9900 mm

# Row schedule from A-101 & A-601:
# (row_id, y_center_mm, facing, bay_sequence)
ROW_SPECS = [
    ("A",  3000.0, "SOUTH", "4C1 · CU · 3C1 · N1 · 3C1 · CU · CA · 6C1 · SP · CU · 5C1"),
    ("B",  6000.0, "NORTH", "4C1 · CU · 5C1 · 2N1 · CU · CA · 7C1 · SP · CU · 5C1"),
    ("C",  8400.0, "SOUTH", "3C1 · CU · 6C1 · 2—600 · CU · CA · N1 · 4C1 · CU · SP · C1 · 2—600 · 3C1"),
    ("D", 11400.0, "NORTH", "4C1 · CU · 3C1 · 2N1 · 2C1 · CU · CA · 7C1 · SP · CU · 5C1"),
    ("E", 13800.0, "SOUTH", "4C1 · CU · 5C1 · N1 · C1 · CU · CA · 6C1 · SP · CU · 5C1"),
    ("F", 16800.0, "NORTH", "4C1 · CU · 5C1 · 2—600 · CU · CA · 2N1 · 5C1 · SP · —600 · CU · 4C1"),
]

# Perimeter CRAH gallery along south wall (A-101, A-601, M-101):
# (tag, tile, x0_mm) — 1200 W x 900 D x 2000 H, facing NORTH
PERIMETER_CRAHS = [
    ("CRAH-01", "B01",    600.0),
    ("CRAH-02", "P01",   9000.0),
    ("CRAH-03", "AC01", 16800.0),
    ("CRAH-04", "AQ01", 25200.0),
]

# Structural columns (A-101, A-301 Note 4): 600 x 600 mm, FFL (0) to soffit (+3600)
COLUMN_GRID_X = [("A", 8400.0), ("B", 16800.0), ("C", 25200.0)]
COLUMN_GRID_Y = [("1", 8400.0), ("2", 16800.0)]
COLUMN_SIZE_MM = 600.0

# Cold-aisle containment (A-101 Detail 2, A-602 Schedule):
# 2 roof panels (1800..10200 and 11400..19800, 1400 W x 55.5 H, Z=2000..2055.5)
# 4 end doors per aisle (60 T x 1400 W x 2055.5 H, Z=0..2055.5) flush outside ends
CAC_SPECS = [
    ("CAC-BC", "B/C",  7200.0),
    ("CAC-DE", "D/E", 12600.0),
]

# Pathway section dimensions (A-602, E-101, M-101):
BW_W_MM, BW_H_MM = 128.0, 147.0       # BW-1 busway
CT_W_MM, CT_H_MM = 683.0, 127.0       # CT-1 telecom ladder cable tray (outside dims)
CHW_BARE_OD_MM = 114.3                # DN100 (NPS 4) bare steel OD
CHW_INS_THK_MM = 25.4                 # 25 mm min / 1" insulation
CHW_OD_MM = 168.3                     # ASTM C585 jacketed OD coordinated for clash

# Coordinated Z-tier centerlines (mm relative to FFL +/- 0):
# - BW-1 OVERHEAD: Z_c = +2720 mm -> [2646.5, 2793.5] (>= 2600 headroom, <= 3115 sprinkler standoff)
# - CT-1 UNDER-FLOOR PLENUM: Z_c = -150 mm -> [-213.5, -86.5] (<= -55 under-panel clearance)
# - CHW-1 UNDER-FLOOR PLENUM: Z_c = -480 mm -> [-564.15, -395.85] (clear of CT-1 & slab -900)
# Tray-Busway vertical clear separation = 2646.5 - (-86.5) = 2733.0 mm >> 300 mm everywhere!
BW_Z_CENTER_MM = 2720.0
CT_Z_CENTER_MM = -150.0
CHW_Z_CENTER_MM = -480.0


# =============================================================================
# 2. GEOMETRY & IFC4 HELPER FUNCTIONS
# =============================================================================

_GUID_NS = uuid.UUID("a3f7d2c1-4b9e-48e0-9c52-1d8a7f0e3b11")


def det_guid(key: str) -> str:
    """Deterministic valid 22-char IFC compressed GUID from a unique key."""
    return ifcopenshell.guid.compress(uuid.uuid5(_GUID_NS, key).hex)


def mat_translate_rot_z(x_mm: float, y_mm: float, z_mm: float, angle_rad: float = 0.0) -> np.ndarray:
    """4x4 placement matrix with translations in METRES (IfcOpenShell 0.8.4 API contract)."""
    c = math.cos(angle_rad)
    s = math.sin(angle_rad)
    m = np.eye(4, dtype=float)
    m[0, 0], m[0, 1] = c, -s
    m[1, 0], m[1, 1] = s, c
    m[0, 3] = x_mm / 1000.0
    m[1, 3] = y_mm / 1000.0
    m[2, 3] = z_mm / 1000.0
    return m


def mat_axis_pipe(x_mm: float, y_mm: float, z_mm: float, axis: str) -> np.ndarray:
    """4x4 placement matrix orienting local +Z extrusion along world +X, +Y, or +Z."""
    m = np.eye(4, dtype=float)
    if axis == "X":
        # Local X=(0,1,0), Y=(0,0,1), Z=(1,0,0), det=+1
        m[:3, 0] = [0.0, 1.0, 0.0]
        m[:3, 1] = [0.0, 0.0, 1.0]
        m[:3, 2] = [1.0, 0.0, 0.0]
    elif axis == "Y":
        # Local X=(-1,0,0), Y=(0,0,1), Z=(0,1,0), det=+1
        m[:3, 0] = [-1.0, 0.0, 0.0]
        m[:3, 1] = [0.0, 0.0, 1.0]
        m[:3, 2] = [0.0, 1.0, 0.0]
    elif axis == "Z":
        pass
    else:
        raise ValueError(f"Unsupported axis: {axis}")
    m[0, 3] = x_mm / 1000.0
    m[1, 3] = y_mm / 1000.0
    m[2, 3] = z_mm / 1000.0
    return m


def make_box_rep(ifc, body_ctx, xdim_mm: float, ydim_mm: float, height_mm: float):
    """Create an IFC4 SweptSolid rectangular box centered in XY, extruded 0..height_mm along +Z."""
    pos2d = ifc.createIfcAxis2Placement2D(ifc.createIfcCartesianPoint((0.0, 0.0)))
    profile = ifc.createIfcRectangleProfileDef("AREA", None, pos2d, float(xdim_mm), float(ydim_mm))
    pos3d = ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)))
    direction = ifc.createIfcDirection((0.0, 0.0, 1.0))
    solid = ifc.createIfcExtrudedAreaSolid(profile, pos3d, direction, float(height_mm))
    shape = ifc.createIfcShapeRepresentation(body_ctx, "Body", "SweptSolid", [solid])
    return ifc.createIfcProductDefinitionShape(None, None, [shape])


def make_cyl_rep(ifc, body_ctx, radius_mm: float, length_mm: float):
    """Create an IFC4 SweptSolid cylinder centered in XY, extruded 0..length_mm along +Z."""
    pos2d = ifc.createIfcAxis2Placement2D(ifc.createIfcCartesianPoint((0.0, 0.0)))
    profile = ifc.createIfcCircleProfileDef("AREA", None, pos2d, float(radius_mm))
    pos3d = ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)))
    direction = ifc.createIfcDirection((0.0, 0.0, 1.0))
    solid = ifc.createIfcExtrudedAreaSolid(profile, pos3d, direction, float(length_mm))
    shape = ifc.createIfcShapeRepresentation(body_ctx, "Body", "SweptSolid", [solid])
    return ifc.createIfcProductDefinitionShape(None, None, [shape])


def add_pset(ifc, elem, name: str, props: dict):
    """Attach an IFC4 property set with typed values."""
    pset = ifcopenshell.api.pset.add_pset(ifc, product=elem, name=name)
    ifcopenshell.api.pset.edit_pset(ifc, pset=pset, properties=props)


# =============================================================================
# 3. EXPAND SCHEDULES & BUILD COORDINATED MEP SEGMENTS
# =============================================================================

def parse_hall_equipment():
    """Expand A-601 row bay sequences into exact rack, in-row CRAH, and PDU geometries."""
    racks = []
    inrow_crahs = []
    row_extents = {}

    for row_id, yc, facing, seq in ROW_SPECS:
        y0 = yc - 600.0
        y1 = yc + 600.0
        x = 1800.0
        rack_num = 0
        cu_num = 0
        row_x0 = None

        for tok in [t.strip() for t in seq.split("·")]:
            if tok == "CA":
                x = CROSS_AISLE_EAST_MM
            elif tok == "SP":
                x += 600.0
            elif "—" in tok:
                parts = tok.split("—")
                cnt = int(parts[0]) if parts[0] else 1
                w = float(parts[1])
                x += cnt * w
            elif tok == "CU":
                cu_num += 1
                inrow_crahs.append({
                    "tag": f"CRAH-{row_id}{cu_num:02d}",
                    "row": row_id, "facing": facing, "placement": "IN_ROW",
                    "x0": x, "x1": x + 600.0, "y0": y0, "y1": y1, "z0": 0.0, "z1": 2000.0,
                    "w": 600.0, "d": 1200.0, "h": 2000.0,
                    "kw": 50.0, "airflow": 9000.0, "service": "CHILLED WATER, DN50",
                })
                x += 600.0
            elif tok.endswith("C1") or tok.endswith("N1"):
                ctype = tok[-2:]
                cnt = int(tok[:-2]) if tok[:-2] else 1
                w = 600.0 if ctype == "C1" else 800.0
                for _ in range(cnt):
                    rack_num += 1
                    if row_x0 is None:
                        row_x0 = x
                    racks.append({
                        "tag": f"RACK-{row_id}{rack_num:02d}",
                        "row": row_id, "ctype": ctype, "facing": facing,
                        "x0": x, "x1": x + w, "y0": y0, "y1": y1, "z0": 0.0, "z1": 2000.0,
                        "w": w, "d": 1200.0, "h": 2000.0,
                    })
                    x += w
            else:
                raise ValueError(f"Unknown bay token: {tok}")

        row_extents[row_id] = (row_x0, x, yc, facing)

    # PDUs (6 total, 1800 mm east of each row's east end, flush with row front face)
    pdus = []
    for idx, (row_id, _, _, _) in enumerate(ROW_SPECS, 1):
        _, row_x1, yc, facing = row_extents[row_id]
        px0 = row_x1 + 1800.0
        px1 = px0 + 762.0
        if facing == "SOUTH":
            py0, py1 = yc - 600.0, yc - 600.0 + 813.0
        else:
            py1, py0 = yc + 600.0, yc + 600.0 - 813.0
        pdus.append({
            "tag": f"PDU-{idx:02d}", "row": row_id, "facing": facing,
            "x0": px0, "x1": px1, "y0": py0, "y1": py1, "z0": 0.0, "z1": 1959.0,
            "w": 762.0, "d": 813.0, "h": 1959.0, "kva": 225.0,
        })

    # Perimeter CRAHs (4 total along south wall)
    perim_crahs = []
    for tag, tile, x0 in PERIMETER_CRAHS:
        perim_crahs.append({
            "tag": tag, "row": "PERIMETER", "tile": tile,
            "facing": "NORTH", "placement": "PERIMETER",
            "x0": x0, "x1": x0 + 1200.0, "y0": 0.0, "y1": 900.0, "z0": 0.0, "z1": 2000.0,
            "w": 1200.0, "d": 900.0, "h": 2000.0,
            "kw": 100.0, "airflow": 20000.0, "service": "CHILLED WATER, DN100",
        })

    return racks, inrow_crahs, perim_crahs, pdus, row_extents


def build_butt_joined_comb(
    prefix: str,
    x_trunk: float,
    y_ab: float,
    y_cd: float,
    y_ef: float,
    xe_ab: float,
    xe_cd: float,
    xe_ef: float,
    z_center: float,
    width: float,
    height: float,
    y_perim: float = None,
    xe_perim: float = None,
):
    """Build flush butt-joined axis-aligned segments (0.0 mm overlap, 0.0 mm gap)."""
    hw = width / 2.0
    hh = height / 2.0
    y_bot = y_perim if y_perim is not None else y_ab
    segs = []

    def add(name, x0, x1, y0, y1, axis):
        segs.append({
            "tag": f"{prefix}-{name}",
            "axis": axis,
            "x0": x0, "x1": x1,
            "y0": y0, "y1": y1,
            "z0": z_center - hh, "z1": z_center + hh,
            "zc": z_center,
            "w": width, "h": height,
            "length": (x1 - x0) if axis == "X" else (y1 - y0),
        })

    # North-South trunk along X = x_trunk
    add("TRUNK-NS", x_trunk - hw, x_trunk + hw, y_bot - hw, y_ef + hw, "Y")
    # Entry stub from west wall (0, 9900) flush to trunk west face
    add("ENTRY-W", 0.0, x_trunk - hw, y_cd - hw, y_cd + hw, "X")
    # Three hot-aisle east branches flush to trunk east face
    add("BR-AB", x_trunk + hw, xe_ab, y_ab - hw, y_ab + hw, "X")
    add("BR-CD", x_trunk + hw, xe_cd, y_cd - hw, y_cd + hw, "X")
    add("BR-EF", x_trunk + hw, xe_ef, y_ef - hw, y_ef + hw, "X")
    # Optional south perimeter branch (for CHW serving CRAH-01..04)
    if y_perim is not None and xe_perim is not None:
        add("PERIM-E", x_trunk + hw, xe_perim, y_perim - hw, y_perim + hw, "X")

    return segs


def build_mep_routes():
    """Return optimized clash-free, code-compliant segment definitions for all 3 services."""
    # Power Busway BW-1 (OVERHEAD, Z_c = +2720 mm)
    bw_segs = build_butt_joined_comb(
        prefix="BW1", x_trunk=2100.0,
        y_ab=4800.0, y_cd=9900.0, y_ef=15000.0,
        xe_ab=17700.0, xe_cd=17900.0, xe_ef=18450.0,
        z_center=BW_Z_CENTER_MM, width=BW_W_MM, height=BW_H_MM,
    )
    # Telecom Cable Tray CT-1 (UNDER-FLOOR PLENUM, Z_c = -150 mm)
    ct_segs = build_butt_joined_comb(
        prefix="CT1", x_trunk=2100.0,
        y_ab=4800.0, y_cd=9900.0, y_ef=15000.0,
        xe_ab=17700.0, xe_cd=17900.0, xe_ef=18450.0,
        z_center=CT_Z_CENTER_MM, width=CT_W_MM, height=CT_H_MM,
    )
    # Chilled-Water Pipe CHW-1 (UNDER-FLOOR PLENUM, Z_c = -480 mm, OD = 168.3 mm insulated)
    # Trunk at X = 2700 mm reaches CRAH-01 (1200, 450) from (2700, 1500) at 2D = 1831 mm (3D_ctr = 2354 mm)
    # South perimeter branch extends to X = 24300 mm reaching CRAH-04 (25800, 450) at 2D = 1831 mm
    chw_segs = build_butt_joined_comb(
        prefix="CHW1", x_trunk=2700.0,
        y_ab=4800.0, y_cd=9900.0, y_ef=15000.0,
        xe_ab=18300.0, xe_cd=17900.0, xe_ef=18700.0,
        z_center=CHW_Z_CENTER_MM, width=CHW_OD_MM, height=CHW_OD_MM,
        y_perim=1500.0, xe_perim=24300.0,
    )
    return bw_segs, ct_segs, chw_segs


# =============================================================================
# 4. IFC4 MODEL ASSEMBLY
# =============================================================================

def build_ifc_model(out_path: str):
    ifc = ifcopenshell.api.project.create_file(version="IFC4")

    # Project & millimetre SI units
    project = ifcopenshell.api.root.create_entity(
        ifc, ifc_class="IfcProject", name="Meridian Data Center Phase 1"
    )
    project.GlobalId = det_guid("PROJECT")

    unit_len = ifcopenshell.api.unit.add_si_unit(ifc, unit_type="LENGTHUNIT", prefix="MILLI")
    unit_area = ifcopenshell.api.unit.add_si_unit(ifc, unit_type="AREAUNIT")
    unit_vol = ifcopenshell.api.unit.add_si_unit(ifc, unit_type="VOLUMEUNIT")
    unit_ang = ifcopenshell.api.unit.add_si_unit(ifc, unit_type="PLANEANGLEUNIT")
    ifcopenshell.api.unit.assign_unit(ifc, units=[unit_len, unit_area, unit_vol, unit_ang])

    # Geometric representation contexts
    ctx_model = ifcopenshell.api.context.add_context(ifc, context_type="Model")
    ctx_body = ifcopenshell.api.context.add_context(
        ifc,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=ctx_model,
    )

    # Spatial hierarchy: Project -> Site -> Building -> BuildingStorey -> Space
    site = ifcopenshell.api.root.create_entity(ifc, ifc_class="IfcSite", name="Meridian Site")
    site.GlobalId = det_guid("SITE")
    site.CompositionType = "ELEMENT"

    building = ifcopenshell.api.root.create_entity(
        ifc, ifc_class="IfcBuilding", name="Meridian Data Center"
    )
    building.GlobalId = det_guid("BUILDING")
    building.CompositionType = "ELEMENT"

    storey = ifcopenshell.api.root.create_entity(
        ifc, ifc_class="IfcBuildingStorey", name="Data Hall 1"
    )
    storey.GlobalId = det_guid("STOREY")
    storey.CompositionType = "ELEMENT"
    storey.Elevation = 0.0

    space = ifcopenshell.api.root.create_entity(
        ifc, ifc_class="IfcSpace", name="Data Hall 1", predefined_type="INTERNAL"
    )
    space.GlobalId = det_guid("SPACE")
    space.CompositionType = "ELEMENT"

    ifcopenshell.api.aggregate.assign_object(ifc, products=[site], relating_object=project)
    ifcopenshell.api.aggregate.assign_object(ifc, products=[building], relating_object=site)
    ifcopenshell.api.aggregate.assign_object(ifc, products=[storey], relating_object=building)
    ifcopenshell.api.aggregate.assign_object(ifc, products=[space], relating_object=storey)

    for spatial_obj in (site, building, storey, space):
        ifcopenshell.api.geometry.edit_object_placement(
            ifc, product=spatial_obj, matrix=np.eye(4, dtype=float)
        )

    add_pset(ifc, space, "Pset_DCM_Hall", {
        "HallName": "Data Hall 1",
        "ProjectNumber": "MDC-2026-014",
        "WidthMM": HALL_WIDTH_MM,
        "DepthMM": HALL_DEPTH_MM,
        "ClearHeightMM": MIN_HEADROOM_MM,
        "SoffitElevationMM": SOFFIT_Z_MM,
        "StructuralSlabElevationMM": STRUCT_SLAB_Z_MM,
        "AccessFloorThicknessMM": ACCESS_FLOOR_THK_MM,
        "ServiceEntryX_MM": SERVICE_ENTRY_XY[0],
        "ServiceEntryY_MM": SERVICE_ENTRY_XY[1],
    })

    storey_products = []
    space_products = []

    # -------------------------------------------------------------------------
    # A. Access Floor Panel (IfcCovering / FLOORING, Z = -35 .. 0 mm)
    # -------------------------------------------------------------------------
    access_floor = ifcopenshell.api.root.create_entity(
        ifc, ifc_class="IfcCovering", name="ACCESS-FLOOR", predefined_type="FLOORING"
    )
    access_floor.GlobalId = det_guid("ACCESS-FLOOR")
    access_floor.Representation = make_box_rep(
        ifc, ctx_body, HALL_WIDTH_MM, HALL_DEPTH_MM, ACCESS_FLOOR_THK_MM
    )
    ifcopenshell.api.geometry.edit_object_placement(
        ifc,
        product=access_floor,
        matrix=mat_translate_rot_z(HALL_WIDTH_MM / 2.0, HALL_DEPTH_MM / 2.0, -ACCESS_FLOOR_THK_MM),
    )
    add_pset(ifc, access_floor, "Pset_DCM_AccessFloor", {
        "PanelThicknessMM": ACCESS_FLOOR_THK_MM,
        "TileModuleMM": 600.0,
        "PlenumDepthMM": abs(STRUCT_SLAB_Z_MM),
        "UnderPanelClearanceMM": UNDER_PANEL_CLR_MM,
        "UsablePlenumTopMM": -(ACCESS_FLOOR_THK_MM + UNDER_PANEL_CLR_MM),
        "UsablePlenumBottomMM": STRUCT_SLAB_Z_MM,
    })
    storey_products.append(access_floor)

    # -------------------------------------------------------------------------
    # B. Structural Columns (6 x IfcColumn / COLUMN, 600 x 600, Z = 0 .. 3600)
    # -------------------------------------------------------------------------
    for gx_name, gx in COLUMN_GRID_X:
        for gy_name, gy in COLUMN_GRID_Y:
            tag = f"COL-{gx_name}{gy_name}"
            col = ifcopenshell.api.root.create_entity(
                ifc, ifc_class="IfcColumn", name=tag, predefined_type="COLUMN"
            )
            col.GlobalId = det_guid(tag)
            col.Representation = make_box_rep(
                ifc, ctx_body, COLUMN_SIZE_MM, COLUMN_SIZE_MM, SOFFIT_Z_MM
            )
            ifcopenshell.api.geometry.edit_object_placement(
                ifc, product=col, matrix=mat_translate_rot_z(gx, gy, 0.0)
            )
            add_pset(ifc, col, "Pset_DCM_Column", {
                "GridLocation": f"{gx_name}-{gy_name}",
                "WidthMM": COLUMN_SIZE_MM,
                "DepthMM": COLUMN_SIZE_MM,
                "HeightMM": SOFFIT_Z_MM,
            })
            storey_products.append(col)

    # -------------------------------------------------------------------------
    # C. Racks (128 x IfcFurniture / USERDEFINED / "Rack")
    # -------------------------------------------------------------------------
    racks, inrow_crahs, perim_crahs, pdus, _ = parse_hall_equipment()

    for r in racks:
        elem = ifcopenshell.api.root.create_entity(
            ifc, ifc_class="IfcFurniture", name=r["tag"], predefined_type="USERDEFINED"
        )
        elem.GlobalId = det_guid(r["tag"])
        elem.ObjectType = "Rack"
        elem.Representation = make_box_rep(ifc, ctx_body, r["w"], r["d"], r["h"])
        cx = 0.5 * (r["x0"] + r["x1"])
        cy = 0.5 * (r["y0"] + r["y1"])
        # Canonical unrotated cabinet has front rail at -Y (SOUTH = 0 rad, NORTH = pi rad)
        rot = 0.0 if r["facing"] == "SOUTH" else math.pi
        ifcopenshell.api.geometry.edit_object_placement(
            ifc, product=elem, matrix=mat_translate_rot_z(cx, cy, r["z0"], rot)
        )
        add_pset(ifc, elem, "Pset_DCM_Rack", {
            "Row": r["row"],
            "CabinetType": r["ctype"],
            "RackUnits": 42,
            "PowerKW": 8.0,
            "WeightKG": 1363.0,
            "Facing": r["facing"],
            "WidthMM": r["w"],
            "DepthMM": r["d"],
            "HeightMM": r["h"],
        })
        space_products.append(elem)

    # -------------------------------------------------------------------------
    # D. CRAH Units (22 x IfcUnitaryEquipment / AIRHANDLER: 4 perimeter + 18 in-row)
    # -------------------------------------------------------------------------
    for c in perim_crahs + inrow_crahs:
        elem = ifcopenshell.api.root.create_entity(
            ifc, ifc_class="IfcUnitaryEquipment", name=c["tag"], predefined_type="AIRHANDLER"
        )
        elem.GlobalId = det_guid(c["tag"])
        elem.Representation = make_box_rep(ifc, ctx_body, c["w"], c["d"], c["h"])
        cx = 0.5 * (c["x0"] + c["x1"])
        cy = 0.5 * (c["y0"] + c["y1"])
        rot = 0.0 if c["facing"] == "SOUTH" else math.pi
        ifcopenshell.api.geometry.edit_object_placement(
            ifc, product=elem, matrix=mat_translate_rot_z(cx, cy, c["z0"], rot)
        )
        add_pset(ifc, elem, "Pset_DCM_CRAH", {
            "PlacementType": c["placement"],
            "Row": c["row"],
            "CapacityKW": c["kw"],
            "AirflowM3H": c["airflow"],
            "Service": c["service"],
            "Facing": c["facing"],
            "WidthMM": c["w"],
            "DepthMM": c["d"],
            "HeightMM": c["h"],
        })
        space_products.append(elem)

    # -------------------------------------------------------------------------
    # E. PDUs (6 x IfcElectricDistributionBoard / DISTRIBUTIONBOARD)
    # -------------------------------------------------------------------------
    for p in pdus:
        elem = ifcopenshell.api.root.create_entity(
            ifc,
            ifc_class="IfcElectricDistributionBoard",
            name=p["tag"],
            predefined_type="DISTRIBUTIONBOARD",
        )
        elem.GlobalId = det_guid(p["tag"])
        elem.Representation = make_box_rep(ifc, ctx_body, p["w"], p["d"], p["h"])
        cx = 0.5 * (p["x0"] + p["x1"])
        cy = 0.5 * (p["y0"] + p["y1"])
        rot = 0.0 if p["facing"] == "SOUTH" else math.pi
        ifcopenshell.api.geometry.edit_object_placement(
            ifc, product=elem, matrix=mat_translate_rot_z(cx, cy, p["z0"], rot)
        )
        add_pset(ifc, elem, "Pset_DCM_PDU", {
            "ServesRow": p["row"],
            "RatingKVA": p["kva"],
            "Facing": p["facing"],
            "WorkingSpaceFrontMM": 900.0,
            "DedicatedSpaceAboveMM": 1800.0,
            "WidthMM": p["w"],
            "DepthMM": p["d"],
            "HeightMM": p["h"],
        })
        space_products.append(elem)

    # -------------------------------------------------------------------------
    # F. Cold-Aisle Containment (4 Roof Panels + 8 End Doors)
    # -------------------------------------------------------------------------
    for cac_tag, rows_pair, yc in CAC_SPECS:
        # 2 roof panels per aisle (West 1800..10200, East 11400..19800)
        for sec, (rx0, rx1) in [("W", (1800.0, 10200.0)), ("E", (11400.0, 19800.0))]:
            tag = f"{cac_tag}-ROOF-{sec}"
            elem = ifcopenshell.api.root.create_entity(
                ifc,
                ifc_class="IfcBuildingElementProxy",
                name=tag,
                predefined_type="USERDEFINED",
            )
            elem.GlobalId = det_guid(tag)
            elem.ObjectType = "ContainmentRoof"
            elem.Representation = make_box_rep(ifc, ctx_body, rx1 - rx0, 1400.0, 55.5)
            ifcopenshell.api.geometry.edit_object_placement(
                ifc, product=elem, matrix=mat_translate_rot_z(0.5 * (rx0 + rx1), yc, 2000.0)
            )
            add_pset(ifc, elem, "Pset_DCM_Containment", {
                "ContainmentTag": cac_tag,
                "ContainsRows": rows_pair,
                "ComponentType": "RoofPanel",
                "RoofWidthMM": 1400.0,
                "RoofThicknessMM": 55.5,
                "RoofUndersideMM": 2000.0,
            })
            space_products.append(elem)

        # 4 end doors per aisle (60 mm thick x 1400 mm wide x 2055.5 mm tall)
        for dname, (dx0, dx1) in [
            ("W1", (1740.0, 1800.0)),
            ("W2", (10200.0, 10260.0)),
            ("E1", (11340.0, 11400.0)),
            ("E2", (19800.0, 19860.0)),
        ]:
            tag = f"{cac_tag}-DOOR-{dname}"
            elem = ifcopenshell.api.root.create_entity(
                ifc,
                ifc_class="IfcBuildingElementProxy",
                name=tag,
                predefined_type="USERDEFINED",
            )
            elem.GlobalId = det_guid(tag)
            elem.ObjectType = "ContainmentDoor"
            elem.Representation = make_box_rep(ifc, ctx_body, dx1 - dx0, 1400.0, 2055.5)
            ifcopenshell.api.geometry.edit_object_placement(
                ifc, product=elem, matrix=mat_translate_rot_z(0.5 * (dx0 + dx1), yc, 0.0)
            )
            add_pset(ifc, elem, "Pset_DCM_Containment", {
                "ContainmentTag": cac_tag,
                "ContainsRows": rows_pair,
                "ComponentType": "EndDoor",
                "DoorThicknessMM": 60.0,
                "DoorHeightMM": 2055.5,
            })
            space_products.append(elem)

    # -------------------------------------------------------------------------
    # G. Sprinkler Heads (79 x IfcFireSuppressionTerminal / SPRINKLER)
    #    63 ceiling heads (deflector +3575, soffit +3600) + 16 in-aisle (+1890..+2000)
    # -------------------------------------------------------------------------
    spk_r = 25.0  # 50 mm diameter head envelope
    cnt_c = 0
    for j in range(7):
        gy = 1500.0 + 3000.0 * j
        for i in range(9):
            gx = 1500.0 + 3000.0 * i
            x, y = gx, gy
            relocated = False
            # Relocate heads at corners of Columns B2 (16800,16800) & C2 (25200,16800) per F-101
            if gx == 16500.0 and gy == 16500.0:
                x = 16435.0
                relocated = True
            elif gx == 25500.0 and gy == 16500.0:
                y = 16435.0
                relocated = True
            cnt_c += 1
            tag = f"SPK-C{cnt_c:02d}"
            elem = ifcopenshell.api.root.create_entity(
                ifc,
                ifc_class="IfcFireSuppressionTerminal",
                name=tag,
                predefined_type="SPRINKLER",
            )
            elem.GlobalId = det_guid(tag)
            elem.Representation = make_cyl_rep(
                ifc, ctx_body, spk_r, SOFFIT_Z_MM - CEIL_SPK_DEFLECTOR_MM
            )
            ifcopenshell.api.geometry.edit_object_placement(
                ifc, product=elem, matrix=mat_translate_rot_z(x, y, CEIL_SPK_DEFLECTOR_MM)
            )
            add_pset(ifc, elem, "Pset_DCM_Sprinkler", {
                "LocationType": "CEILING",
                "DeflectorElevationMM": CEIL_SPK_DEFLECTOR_MM,
                "StandoffMM": SPK_STANDOFF_MM,
                "ObstructionZoneMM": 450.0,
                "RelocatedForStructure": relocated,
            })
            space_products.append(elem)

    cnt_a = 0
    for cac_tag, _, yc in CAC_SPECS:
        for sec_xs in (
            [2300.0, 2300.0 + 7400.0 / 3.0, 2300.0 + 2.0 * 7400.0 / 3.0, 9700.0],
            [11900.0, 11900.0 + 7400.0 / 3.0, 11900.0 + 2.0 * 7400.0 / 3.0, 19300.0],
        ):
            for x in sec_xs:
                cnt_a += 1
                tag = f"SPK-A{cnt_a:02d}"
                elem = ifcopenshell.api.root.create_entity(
                    ifc,
                    ifc_class="IfcFireSuppressionTerminal",
                    name=tag,
                    predefined_type="SPRINKLER",
                )
                elem.GlobalId = det_guid(tag)
                elem.Representation = make_cyl_rep(
                    ifc, ctx_body, spk_r, 2000.0 - AISLE_SPK_DEFLECTOR_MM
                )
                ifcopenshell.api.geometry.edit_object_placement(
                    ifc, product=elem, matrix=mat_translate_rot_z(x, yc, AISLE_SPK_DEFLECTOR_MM)
                )
                add_pset(ifc, elem, "Pset_DCM_Sprinkler", {
                    "LocationType": "IN_AISLE",
                    "ContainmentTag": cac_tag,
                    "DeflectorElevationMM": AISLE_SPK_DEFLECTOR_MM,
                    "StandoffMM": SPK_STANDOFF_MM,
                })
                space_products.append(elem)

    # -------------------------------------------------------------------------
    # H. Routed MEP Services (Power Busway, Telecom Cable Tray, Chilled Water)
    # -------------------------------------------------------------------------
    bw_segs, ct_segs, chw_segs = build_mep_routes()

    # 1. Power Busway BW-1 (IfcCableSegment / BUSBARSEGMENT, OVERHEAD Z_c = +2720 mm)
    for s in bw_segs:
        elem = ifcopenshell.api.root.create_entity(
            ifc,
            ifc_class="IfcCableSegment",
            name=s["tag"],
            predefined_type="BUSBARSEGMENT",
        )
        elem.GlobalId = det_guid(s["tag"])
        cx = 0.5 * (s["x0"] + s["x1"])
        cy = 0.5 * (s["y0"] + s["y1"])
        rot = 0.0 if s["axis"] == "X" else math.pi / 2.0
        elem.Representation = make_box_rep(ifc, ctx_body, s["length"], s["w"], s["h"])
        ifcopenshell.api.geometry.edit_object_placement(
            ifc, product=elem, matrix=mat_translate_rot_z(cx, cy, s["z0"], rot)
        )
        add_pset(ifc, elem, "Pset_DCM_Busway", {
            "Service": "POWER",
            "SectionTag": "BW-1",
            "Zone": "OVERHEAD",
            "Axis": s["axis"],
            "WidthMM": s["w"],
            "HeightMM": s["h"],
            "LengthMM": s["length"],
            "CenterlineElevationMM": s["zc"],
            "BottomElevationMM": s["z0"],
            "TopElevationMM": s["z1"],
            "MaxSupportSpacingMM": 1500.0,
        })
        space_products.append(elem)

    # 2. Telecom Cable Tray CT-1 (IfcCableCarrierSegment / CABLETRAYSEGMENT, UNDER-FLOOR Z_c = -150 mm)
    for s in ct_segs:
        elem = ifcopenshell.api.root.create_entity(
            ifc,
            ifc_class="IfcCableCarrierSegment",
            name=s["tag"],
            predefined_type="CABLETRAYSEGMENT",
        )
        elem.GlobalId = det_guid(s["tag"])
        cx = 0.5 * (s["x0"] + s["x1"])
        cy = 0.5 * (s["y0"] + s["y1"])
        rot = 0.0 if s["axis"] == "X" else math.pi / 2.0
        elem.Representation = make_box_rep(ifc, ctx_body, s["length"], s["w"], s["h"])
        ifcopenshell.api.geometry.edit_object_placement(
            ifc, product=elem, matrix=mat_translate_rot_z(cx, cy, s["z0"], rot)
        )
        add_pset(ifc, elem, "Pset_DCM_CableTray", {
            "Service": "TELECOM",
            "SectionTag": "CT-1",
            "Zone": "UNDERFLOOR_PLENUM",
            "Axis": s["axis"],
            "NominalWidthMM": 610.0,
            "OutsideWidthMM": s["w"],
            "HeightMM": s["h"],
            "LengthMM": s["length"],
            "CenterlineElevationMM": s["zc"],
            "BottomElevationMM": s["z0"],
            "TopElevationMM": s["z1"],
            "PowerSeparationMM": 300.0,
        })
        space_products.append(elem)

    # 3. Chilled-Water Pipe CHW-1 (IfcPipeSegment / RIGIDSEGMENT, UNDER-FLOOR Z_c = -480 mm)
    chw_r = CHW_OD_MM / 2.0
    for s in chw_segs:
        elem = ifcopenshell.api.root.create_entity(
            ifc,
            ifc_class="IfcPipeSegment",
            name=s["tag"],
            predefined_type="RIGIDSEGMENT",
        )
        elem.GlobalId = det_guid(s["tag"])
        elem.Representation = make_cyl_rep(ifc, ctx_body, chw_r, s["length"])
        if s["axis"] == "X":
            mat = mat_axis_pipe(s["x0"], 0.5 * (s["y0"] + s["y1"]), s["zc"], "X")
        else:
            mat = mat_axis_pipe(0.5 * (s["x0"] + s["x1"]), s["y0"], s["zc"], "Y")
        ifcopenshell.api.geometry.edit_object_placement(ifc, product=elem, matrix=mat)
        add_pset(ifc, elem, "Pset_DCM_Pipe", {
            "Service": "CHILLED_WATER",
            "SectionTag": "CHW-1",
            "Zone": "UNDERFLOOR_PLENUM",
            "Axis": s["axis"],
            "NominalDiameterMM": 100.0,
            "BareOD_MM": CHW_BARE_OD_MM,
            "InsulationThicknessMM": CHW_INS_THK_MM,
            "InsulatedOD_MM": CHW_OD_MM,
            "LengthMM": s["length"],
            "CenterlineElevationMM": s["zc"],
            "BottomElevationMM": s["z0"],
            "TopElevationMM": s["z1"],
        })
        space_products.append(elem)

    # Assign spatial containment
    ifcopenshell.api.spatial.assign_container(
        ifc, products=storey_products, relating_structure=storey
    )
    ifcopenshell.api.spatial.assign_container(
        ifc, products=space_products, relating_structure=space
    )

    # Assign deterministic GlobalIds to all remaining IfcRoot entities (relationships, psets)
    for idx, root in enumerate(ifc.by_type("IfcRoot")):
        if root.is_a("IfcRelationship") or root.is_a("IfcPropertySet"):
            root.GlobalId = det_guid(f"{root.is_a()}-{idx}")

    out_dir = os.path.dirname(os.path.abspath(out_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    ifc.write(out_path)


if __name__ == "__main__":
    default_out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.ifc")
    target_path = sys.argv[1] if len(sys.argv) > 1 else default_out
    build_ifc_model(target_path)
