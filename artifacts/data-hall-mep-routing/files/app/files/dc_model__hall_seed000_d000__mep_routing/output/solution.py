"""Coordinated 3D IFC4 model generator for Data Hall 1 (hall_seed000_d000).

Rebuilds the architectural shell, access floor, structural columns, 128 racks,
4 perimeter CRAHs, 18 in-row CRAHs, 6 PDUs, cold-aisle containment roofs and
end doors, 63 ceiling + 16 in-aisle sprinkler heads, and routes the three
overhead MEP services (CT-1 cable tray, BW-1 power busway, CHW-1 insulated
chilled-water pipe) clash-free and code-compliant.

All geometry and specifications are baked in as literals reconciled from sheets
A-101, A-301, A-601, A-602, M-101, E-101, and F-101. Runs deterministically
using only ifcopenshell==0.8.4 and numpy.
"""
import hashlib
import math
import os
import sys
import numpy as np
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.guid


OUT_PATH = (
    sys.argv[1]
    if len(sys.argv) > 1
    else os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.ifc")
)

# =============================================================================
# 1. BAKED-IN HALL PARAMETERS (reconciled from A-101..F-101, units: mm)
# =============================================================================
HALL_X = 27000.0
HALL_Y = 21000.0
WALL_THK = 200.0
SLAB_THK = 200.0

SOFFIT_Z = 3600.0
MIN_CLEAR_Z = 2600.0
ACCESS_FLOOR_THK = 35.0
STRUCT_SLAB_TOP_Z = -900.0
TILE_PITCH = 600.0

SPR_DEFLECTOR_OFFSET = 25.4
CEIL_SPR_Z = SOFFIT_Z - SPR_DEFLECTOR_OFFSET      # 3574.6 mm
AISLE_SPR_Z = 2000.0 - SPR_DEFLECTOR_OFFSET       # 1974.6 mm
SPR_STANDOFF = 460.0
SPR_RADIUS = 25.0

COL_SIZE = 600.0
COLUMNS = [
    ("Column-A1", "A-1", 8400.0, 8400.0),
    ("Column-B1", "B-1", 16800.0, 8400.0),
    ("Column-C1", "C-1", 25200.0, 8400.0),
    ("Column-A2", "A-2", 8400.0, 16800.0),
    ("Column-B2", "B-2", 16800.0, 16800.0),
    ("Column-C2", "C-2", 25200.0, 16800.0),
]

# Perimeter CRAHs (A-601 & A-101: 1200 x 900 x 2000, back flush at Y=0, face North)
PERIM_CRAHS = [
    ("CRAH-01", "B01", 600.0, 0.0, 1200.0, 900.0, 2000.0, "North"),
    ("CRAH-02", "P01", 9000.0, 0.0, 1200.0, 900.0, 2000.0, "North"),
    ("CRAH-03", "AC01", 16800.0, 0.0, 1200.0, 900.0, 2000.0, "North"),
    ("CRAH-04", "AQ01", 25200.0, 0.0, 1200.0, 900.0, 2000.0, "North"),
]

# Row bay sequences (A-601 & A-101): west starts X=1800 (D), east starts X=11400 (T)
ROW_SPECS = [
    ("A", 3000.0, "South", "AJ05",
     [("C1", 4), ("CU", 1), ("C1", 3), ("N1", 1), ("C1", 3), ("CU", 1)],
     [("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5)]),
    ("B", 6000.0, "North", "AK10",
     [("C1", 4), ("CU", 1), ("C1", 5), ("N1", 2), ("CU", 1)],
     [("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5)]),
    ("C", 8400.0, "South", "AJ14",
     [("C1", 3), ("CU", 1), ("C1", 6), ("GAP", 1200.0), ("CU", 1)],
     [("N1", 1), ("C1", 4), ("CU", 1), ("SP", 1), ("C1", 1), ("GAP", 1200.0), ("C1", 3)]),
    ("D", 11400.0, "North", "AK19",
     [("C1", 4), ("CU", 1), ("C1", 3), ("N1", 2), ("C1", 2), ("CU", 1)],
     [("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5)]),
    ("E", 13800.0, "South", "AJ23",
     [("C1", 4), ("CU", 1), ("C1", 5), ("N1", 1), ("C1", 1), ("CU", 1)],
     [("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5)]),
    ("F", 16800.0, "North", "AK28",
     [("C1", 4), ("CU", 1), ("C1", 5), ("GAP", 1200.0), ("CU", 1)],
     [("N1", 2), ("C1", 5), ("GAP", 1200.0), ("CU", 1), ("C1", 4)]),
]

# Cold-aisle containment roofs (A-602 & A-101): width 1400 mm, thk 55.5 mm, underside +2000 mm
CAC_ROOFS = [
    ("CAC-BC-West", "CAC-BC", "B/C", 1800.0, 10000.0, 7200.0, 1400.0, 2000.0, 55.5),
    ("CAC-BC-East", "CAC-BC", "B/C", 11400.0, 19800.0, 7200.0, 1400.0, 2000.0, 55.5),
    ("CAC-DE-West", "CAC-DE", "D/E", 1800.0, 10000.0, 12600.0, 1400.0, 2000.0, 55.5),
    ("CAC-DE-East", "CAC-DE", "D/E", 11400.0, 19800.0, 12600.0, 1400.0, 2000.0, 55.5),
]

# Containment end doors (A-602: 60 mm thick x 1200 mm clear aisle x 2055.5 mm high)
# Placed flush outside roof ends so zero overlap with roof or racks
CAC_DOORS = [
    ("CAC-BC-Door-01", "CAC-BC", "B/C", 1740.0, 1800.0, 7200.0, 1200.0, 2055.5),
    ("CAC-BC-Door-02", "CAC-BC", "B/C", 10000.0, 10060.0, 7200.0, 1200.0, 2055.5),
    ("CAC-BC-Door-03", "CAC-BC", "B/C", 11340.0, 11400.0, 7200.0, 1200.0, 2055.5),
    ("CAC-BC-Door-04", "CAC-BC", "B/C", 19800.0, 19860.0, 7200.0, 1200.0, 2055.5),
    ("CAC-DE-Door-01", "CAC-DE", "D/E", 1740.0, 1800.0, 12600.0, 1200.0, 2055.5),
    ("CAC-DE-Door-02", "CAC-DE", "D/E", 10000.0, 10060.0, 12600.0, 1200.0, 2055.5),
    ("CAC-DE-Door-03", "CAC-DE", "D/E", 11340.0, 11400.0, 12600.0, 1200.0, 2055.5),
    ("CAC-DE-Door-04", "CAC-DE", "D/E", 19800.0, 19860.0, 12600.0, 1200.0, 2055.5),
]

# Sprinkler coordinates (F-101): 63 ceiling heads + 16 in-aisle heads
# Heads at (16500, 16500) and (25500, 16500) sit on the exact SW/SE corners of
# 600x600 columns B2 (16800, 16800) and C2 (25200, 16800); offset 35 mm away
# from column corner (as shown on F-101) so 50 mm sprinkler heads stay 10 mm clear.
CEIL_SPR_XS = [1500.0 + 3000.0 * i for i in range(9)]
CEIL_SPR_YS = [1500.0 + 3000.0 * j for j in range(7)]
CEIL_SPR_OFFSETS = {
    (16500.0, 16500.0): (-35.0, -35.0),
    (25500.0, 16500.0): (35.0, -35.0),
}
AISLE_SPR_XS = [
    2300.0, 2300.0 + 7400.0 / 3.0, 2300.0 + 14800.0 / 3.0, 9700.0,
    11900.0, 11900.0 + 7400.0 / 3.0, 11900.0 + 14800.0 / 3.0, 19300.0,
]
AISLE_SPR_YS = [7200.0, 12600.0]

# =============================================================================
# 2. OPTIMIZED OVERHEAD MEP ROUTING (100% OVERHEAD, ZERO CLASH, ZERO CROSSING)
# =============================================================================
CT_W, CT_H = 683.0, 127.0          # A-602 CT-1
BW_W, BW_H = 126.0, 147.0          # A-602 BW-1
CHW_PIPE_OD = 114.3                # A-602 CHW-1 DN100 steel pipe OD
CHW_INSUL = 25.4                   # M-101 / prompt: 25.4 mm insulation
CHW_OD = CHW_PIPE_OD + 2.0 * CHW_INSUL  # 165.1 mm solid clash envelope
CHW_R = CHW_OD / 2.0               # 82.55 mm

# Unambiguous vertical tiers (all >= 2600 mm clear height, all <= 3114.6 mm standoff)
CT_Z_BOT = 2620.0                  # Z in [2620.0, 2747.0] -> 827.6 mm below ceil spr
BW_Z_BOT = 2620.0                  # Z in [2620.0, 2767.0] -> 807.6 mm below ceil spr
CHW_Z_CTR = 2905.0                 # Z in [2822.45, 2987.55] -> 587.05 mm below ceil spr

# Cable Tray CT-1 (4 segments, planar east spine at X=18400, flush face contacts)
CT_SEGMENTS = [
    ("CT-1-Seg-01", (0.0, 9500.0), (18400.0 - CT_W / 2.0, 9500.0)),
    ("CT-1-Seg-02", (18400.0, 4900.0 - CT_W / 2.0), (18400.0, 14900.0 + CT_W / 2.0)),
    ("CT-1-Seg-03", (18400.0 - CT_W / 2.0, 4900.0), (3300.0, 4900.0)),
    ("CT-1-Seg-04", (18400.0 - CT_W / 2.0, 14900.0), (3100.0, 14900.0)),
]

# Power Busway BW-1 (5 segments, planar non-crossing wraparound, >= 337 mm from CT-1)
BW_SEGMENTS = [
    ("BW-1-Seg-01", (0.0, 10250.0), (16800.0, 10250.0)),
    ("BW-1-Seg-02", (2700.0, 10250.0 + BW_W / 2.0), (2700.0, 15650.0 + BW_W / 2.0)),
    ("BW-1-Seg-03", (2700.0 + BW_W / 2.0, 15650.0), (19200.0 + BW_W / 2.0, 15650.0)),
    ("BW-1-Seg-04", (19200.0, 15650.0 - BW_W / 2.0), (19200.0, 4150.0 - BW_W / 2.0)),
    ("BW-1-Seg-05", (19200.0 - BW_W / 2.0, 4150.0), (4200.0, 4150.0)),
]

# Chilled Water CHW-1 (9 segments, upper tier Z_ctr=2905, serves all 6 rows + 22 CRAHs)
# Stays strictly south of PDU-01 (Y=1800 vs PDU-01 Y=[2400, 3213]) -> 0 PDU dedicated-space violations
CHW_SEGMENTS = [
    ("CHW-1-Seg-01", (0.0, 9900.0), (3300.0 - CHW_R, 9900.0)),
    ("CHW-1-Seg-02", (3300.0, 1450.0 - CHW_R), (3300.0, 15300.0 + CHW_R)),
    ("CHW-1-Seg-03", (3300.0 - CHW_R, 1450.0), (2350.0, 1450.0)),
    ("CHW-1-Seg-04", (3300.0 + CHW_R, 4500.0), (18000.0 + CHW_R, 4500.0)),
    ("CHW-1-Seg-05", (3300.0 + CHW_R, 9900.0), (18100.0, 9900.0)),
    ("CHW-1-Seg-06", (3300.0 + CHW_R, 15300.0), (18500.0, 15300.0)),
    ("CHW-1-Seg-07", (9600.0, 4500.0 - CHW_R), (9600.0, 1950.0)),
    ("CHW-1-Seg-08", (18000.0, 4500.0 - CHW_R), (18000.0, 1800.0 - CHW_R)),
    ("CHW-1-Seg-09", (18000.0 + CHW_R, 1800.0), (25150.0, 1800.0)),
]

# Connectivity pairs (for IfcRelConnectsElements)
CT_LINKS = [(0, 1), (1, 2), (1, 3)]
BW_LINKS = [(0, 1), (1, 2), (2, 3), (3, 4)]
CHW_LINKS = [(0, 1), (1, 2), (1, 3), (1, 4), (1, 5), (3, 6), (3, 7), (7, 8)]


# =============================================================================
# 3. DETERMINISTIC IFC4 HELPER FUNCTIONS
# =============================================================================
def det_guid(key: str) -> str:
    """Return a deterministic, schema-valid 22-char IFC GlobalId."""
    h = hashlib.md5(f"hall_seed000_d000::{key}".encode("utf-8")).hexdigest()
    return ifcopenshell.guid.compress(h)


def placement_matrix(cx_mm: float, cy_mm: float, cz_mm: float, yaw_rad: float = 0.0) -> np.ndarray:
    """4x4 homogeneous transform with translation in METRES (millimetre project units)."""
    c = math.cos(yaw_rad)
    s = math.sin(yaw_rad)
    m = np.eye(4, dtype=float)
    m[0, 0] = c
    m[0, 1] = -s
    m[1, 0] = s
    m[1, 1] = c
    m[0, 3] = cx_mm / 1000.0
    m[1, 3] = cy_mm / 1000.0
    m[2, 3] = cz_mm / 1000.0
    return m


def pipe_matrix(x0_mm: float, y0_mm: float, z0_mm: float, x1_mm: float, y1_mm: float) -> tuple[np.ndarray, float]:
    """4x4 transform placing local +Z along horizontal axis-aligned pipe segment."""
    dx = x1_mm - x0_mm
    dy = y1_mm - y0_mm
    length = math.hypot(dx, dy)
    m = np.eye(4, dtype=float)
    if abs(dx) >= abs(dy):
        if dx >= 0.0:
            # local X -> +Y, local Y -> +Z, local Z -> +X
            m[:3, 0] = [0.0, 1.0, 0.0]
            m[:3, 1] = [0.0, 0.0, 1.0]
            m[:3, 2] = [1.0, 0.0, 0.0]
        else:
            # local X -> -Y, local Y -> +Z, local Z -> -X
            m[:3, 0] = [0.0, -1.0, 0.0]
            m[:3, 1] = [0.0, 0.0, 1.0]
            m[:3, 2] = [-1.0, 0.0, 0.0]
    else:
        if dy >= 0.0:
            # local X -> -X, local Y -> +Z, local Z -> +Y
            m[:3, 0] = [-1.0, 0.0, 0.0]
            m[:3, 1] = [0.0, 0.0, 1.0]
            m[:3, 2] = [0.0, 1.0, 0.0]
        else:
            # local X -> +X, local Y -> +Z, local Z -> -Y
            m[:3, 0] = [1.0, 0.0, 0.0]
            m[:3, 1] = [0.0, 0.0, 1.0]
            m[:3, 2] = [0.0, -1.0, 0.0]
    m[0, 3] = x0_mm / 1000.0
    m[1, 3] = y0_mm / 1000.0
    m[2, 3] = z0_mm / 1000.0
    return m, length


def make_box_rep(model, body_ctx, w_mm: float, d_mm: float, h_mm: float):
    """Centered 2D rectangle profile extruded vertically by h_mm (2D profile point only)."""
    pos2d = model.create_entity(
        "IfcAxis2Placement2D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0)),
    )
    prof = model.create_entity(
        "IfcRectangleProfileDef",
        ProfileType="AREA",
        Position=pos2d,
        XDim=float(w_mm),
        YDim=float(d_mm),
    )
    extrude_dir = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=prof,
        ExtrudedDirection=extrude_dir,
        Depth=float(h_mm),
    )
    return model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )


def make_cyl_rep(model, body_ctx, radius_mm: float, length_mm: float):
    """Centered 2D circle profile extruded along local +Z by length_mm (2D profile point only)."""
    pos2d = model.create_entity(
        "IfcAxis2Placement2D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0)),
    )
    prof = model.create_entity(
        "IfcCircleProfileDef",
        ProfileType="AREA",
        Position=pos2d,
        Radius=float(radius_mm),
    )
    extrude_dir = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=prof,
        ExtrudedDirection=extrude_dir,
        Depth=float(length_mm),
    )
    return model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )


def add_product(
    model,
    storey,
    body_ctx,
    ifc_class: str,
    name: str,
    predefined_type: str | None,
    object_type: str | None,
    matrix: np.ndarray,
    shape_rep,
    pset_name: str | None = None,
    pset_props: dict | None = None,
):
    """Create, place, assign container, attach shape and Pset deterministically."""
    kwargs = {"ifc_class": ifc_class, "name": name}
    if predefined_type is not None:
        kwargs["predefined_type"] = predefined_type
    elem = ifcopenshell.api.run("root.create_entity", model, **kwargs)
    elem.GlobalId = det_guid(f"{ifc_class}::{name}")
    if object_type is not None:
        elem.ObjectType = object_type
    ifcopenshell.api.run("spatial.assign_container", model, products=[elem], relating_structure=storey)
    ifcopenshell.api.run("geometry.edit_object_placement", model, product=elem, matrix=matrix)
    elem.Representation = model.create_entity(
        "IfcProductDefinitionShape",
        Representations=[shape_rep],
    )
    if pset_name and pset_props:
        pset = ifcopenshell.api.run("pset.add_pset", model, product=elem, name=pset_name)
        pset.GlobalId = det_guid(f"Pset::{name}::{pset_name}")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties=pset_props)
    return elem


def build_model(out_path: str) -> None:
    model = ifcopenshell.api.run("project.create_file", version="IFC4")

    # Spatial structure: Project -> Site -> Building -> BuildingStorey -> Space
    project = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcProject", name="hall_seed000_d000")
    project.GlobalId = det_guid("Project::hall_seed000_d000")
    ifcopenshell.api.run("unit.assign_unit", model, length={"is_metric": True, "raw": "MILLIMETRES"})

    ctx_model = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body_ctx = ifcopenshell.api.run(
        "context.add_context",
        model,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=ctx_model,
    )

    site = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSite", name="Data Center Site")
    site.GlobalId = det_guid("Site::Main")
    building = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuilding", name="Data Center Building")
    building.GlobalId = det_guid("Building::Main")
    storey = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuildingStorey", name="Data Hall 1 Floor")
    storey.GlobalId = det_guid("Storey::DataHall1")
    storey.Elevation = 0.0
    space = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSpace", name="Data Hall 1", predefined_type="INTERNAL")
    space.GlobalId = det_guid("Space::DataHall1")
    space.ObjectType = "DataHall"

    ifcopenshell.api.run("aggregate.assign_object", model, products=[site], relating_object=project)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[building], relating_object=site)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[storey], relating_object=building)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[space], relating_object=storey)

    # Set deterministic origins on spatial elements
    for sp in (site, building, storey, space):
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=sp, matrix=np.eye(4))

    hall_pset = ifcopenshell.api.run("pset.add_pset", model, product=space, name="Pset_DCM_Hall")
    hall_pset.GlobalId = det_guid("Pset::DataHall1::Pset_DCM_Hall")
    ifcopenshell.api.run(
        "pset.edit_pset",
        model,
        pset=hall_pset,
        properties={
            "HallWidth_mm": HALL_X,
            "HallDepth_mm": HALL_Y,
            "CeilingSoffit_mm": SOFFIT_Z,
            "MinClearHeight_mm": MIN_CLEAR_Z,
            "AccessFloorThickness_mm": ACCESS_FLOOR_THK,
            "UnderfloorPlenumDepth_mm": abs(STRUCT_SLAB_TOP_Z),
            "TilePitch_mm": TILE_PITCH,
            "CabinetCount": 128,
        },
    )

    # -------------------------------------------------------------------------
    # A. ARCHITECTURAL SHELL (Slabs, Perimeter Walls, Access Floor, Columns)
    # -------------------------------------------------------------------------
    # Structural slab: Z in [-1100, -900]
    add_product(
        model, storey, body_ctx, "IfcSlab", "Slab-Structural", "BASESLAB", "StructuralSlab",
        placement_matrix(HALL_X / 2.0, HALL_Y / 2.0, STRUCT_SLAB_TOP_Z - SLAB_THK),
        make_box_rep(model, body_ctx, HALL_X, HALL_Y, SLAB_THK),
    )
    # Ceiling slab: Z in [3600, 3800]
    add_product(
        model, storey, body_ctx, "IfcSlab", "Slab-Ceiling", "ROOF", "CeilingSlab",
        placement_matrix(HALL_X / 2.0, HALL_Y / 2.0, SOFFIT_Z),
        make_box_rep(model, body_ctx, HALL_X, HALL_Y, SLAB_THK),
    )
    # Access floor panel: Z in [-35, 0]
    add_product(
        model, storey, body_ctx, "IfcCovering", "AccessFloor-01", "FLOORING", "AccessFloor",
        placement_matrix(HALL_X / 2.0, HALL_Y / 2.0, -ACCESS_FLOOR_THK),
        make_box_rep(model, body_ctx, HALL_X, HALL_Y, ACCESS_FLOOR_THK),
        "Pset_DCM_AccessFloor",
        {
            "TilePitch_mm": TILE_PITCH,
            "PanelThickness_mm": ACCESS_FLOOR_THK,
            "PlenumDepth_mm": abs(STRUCT_SLAB_TOP_Z),
            "ClearUnderPanel_mm": abs(STRUCT_SLAB_TOP_Z) - ACCESS_FLOOR_THK,
            "TopElevation_mm": 0.0,
            "SlabTopElevation_mm": STRUCT_SLAB_TOP_Z,
        },
    )
    # Perimeter walls (strictly outside interior [0, 27000] x [0, 21000], Z in [-900, 3600])
    wall_h = SOFFIT_Z - STRUCT_SLAB_TOP_Z
    wall_defs = [
        ("Wall-West", -WALL_THK / 2.0, HALL_Y / 2.0, WALL_THK, HALL_Y),
        ("Wall-East", HALL_X + WALL_THK / 2.0, HALL_Y / 2.0, WALL_THK, HALL_Y),
        ("Wall-South", HALL_X / 2.0, -WALL_THK / 2.0, HALL_X + 2.0 * WALL_THK, WALL_THK),
        ("Wall-North", HALL_X / 2.0, HALL_Y + WALL_THK / 2.0, HALL_X + 2.0 * WALL_THK, WALL_THK),
    ]
    for wname, cx, cy, wx, wy in wall_defs:
        add_product(
            model, storey, body_ctx, "IfcWall", wname, "SOLIDWALL", "PerimeterWall",
            placement_matrix(cx, cy, STRUCT_SLAB_TOP_Z),
            make_box_rep(model, body_ctx, wx, wy, wall_h),
        )
    # 6 Structural columns (600 x 600, Z in [0, 3600] per A-301 Note 4 & A-101 Note 6)
    for cname, gref, cx, cy in COLUMNS:
        add_product(
            model, storey, body_ctx, "IfcColumn", cname, "COLUMN", "StructuralColumn",
            placement_matrix(cx, cy, 0.0),
            make_box_rep(model, body_ctx, COL_SIZE, COL_SIZE, SOFFIT_Z),
            "Pset_DCM_Column",
            {"GridRef": gref, "Width_mm": COL_SIZE, "Depth_mm": COL_SIZE, "Height_mm": SOFFIT_Z},
        )

    # -------------------------------------------------------------------------
    # B. EQUIPMENT FIT-OUT (128 Racks, 22 CRAHs, 6 PDUs, Containment, 79 Sprinklers)
    # -------------------------------------------------------------------------
    # Perimeter CRAHs (facing North +Y => yaw = 0.0)
    for tag, tile, x0, y0, w, d, h, faces in PERIM_CRAHS:
        yaw = 0.0 if faces == "North" else math.pi
        add_product(
            model, storey, body_ctx, "IfcUnitaryEquipment", tag, "AIRHANDLER", "CRAH",
            placement_matrix(x0 + w / 2.0, y0 + d / 2.0, 0.0, yaw),
            make_box_rep(model, body_ctx, w, d, h),
            "Pset_DCM_CRAH",
            {
                "CRAHType": "Perimeter",
                "Row": "Perimeter",
                "Tile": tile,
                "Width_mm": w,
                "Depth_mm": d,
                "Height_mm": h,
                "CoolingCapacity_kW": 100.0,
                "Airflow_m3h": 20000.0,
                "FrontFaces": faces,
                "Service": "CHW DN100",
            },
        )

    # Racks, In-Row CRAHs, and PDUs across Rows A..F
    for r_idx, (rname, yc, faces, pdu_tile, w_toks, e_toks) in enumerate(ROW_SPECS, 1):
        yaw = 0.0 if faces == "North" else math.pi
        y0 = yc - 600.0
        y1 = yc + 600.0
        cab_num = 0
        cu_num = 0
        row_x_max = 1800.0

        for x_start, toks in [(1800.0, w_toks), (11400.0, e_toks)]:
            x = x_start
            for kind, val in toks:
                if kind in ("C1", "N1"):
                    w = 600.0 if kind == "C1" else 800.0
                    for _ in range(int(val)):
                        cab_num += 1
                        rtag = f"Rack-{rname}{cab_num:02d}"
                        add_product(
                            model, storey, body_ctx, "IfcFurniture", rtag, "USERDEFINED", "Rack",
                            placement_matrix(x + w / 2.0, yc, 0.0, yaw),
                            make_box_rep(model, body_ctx, w, 1200.0, 2000.0),
                            "Pset_DCM_Rack",
                            {
                                "Row": rname,
                                "EnclosureType": kind,
                                "Width_mm": w,
                                "Depth_mm": 1200.0,
                                "Height_mm": 2000.0,
                                "RackUnits": 42,
                                "FrontFaces": faces,
                                "PowerLoad_kW": 8.0,
                                "Weight_kg": 1250.0,
                            },
                        )
                        x += w
                elif kind == "CU":
                    for _ in range(int(val)):
                        cu_num += 1
                        ctag = f"CRAH-{rname}{cu_num:02d}"
                        add_product(
                            model, storey, body_ctx, "IfcUnitaryEquipment", ctag, "AIRHANDLER", "CRAH",
                            placement_matrix(x + 300.0, yc, 0.0, yaw),
                            make_box_rep(model, body_ctx, 600.0, 1200.0, 2000.0),
                            "Pset_DCM_CRAH",
                            {
                                "CRAHType": "InRow",
                                "Row": rname,
                                "Tile": f"Row-{rname}",
                                "Width_mm": 600.0,
                                "Depth_mm": 1200.0,
                                "Height_mm": 2000.0,
                                "CoolingCapacity_kW": 50.0,
                                "Airflow_m3h": 9000.0,
                                "FrontFaces": faces,
                                "Service": "CHW DN50",
                            },
                        )
                        x += 600.0
                elif kind == "SP":
                    x += 600.0 * val
                elif kind == "GAP":
                    x += float(val)
            row_x_max = x

        # PDU for this row (1800 mm east of row end, front flush with row front face)
        pdu_w, pdu_d, pdu_h = 762.0, 813.0, 1959.0
        px0 = row_x_max + 1800.0
        py0 = y0 if faces == "South" else (y1 - pdu_d)
        add_product(
            model, storey, body_ctx, "IfcElectricDistributionBoard", f"PDU-{r_idx:02d}",
            "DISTRIBUTIONBOARD", "PDU",
            placement_matrix(px0 + pdu_w / 2.0, py0 + pdu_d / 2.0, 0.0, yaw),
            make_box_rep(model, body_ctx, pdu_w, pdu_d, pdu_h),
            "Pset_DCM_PDU",
            {
                "ServesRow": rname,
                "Tile": pdu_tile,
                "Width_mm": pdu_w,
                "Depth_mm": pdu_d,
                "Height_mm": pdu_h,
                "Rating_kVA": 225.0,
                "FrontFaces": faces,
                "WorkingClearance_mm": 900.0,
                "DedicatedSpaceAbove_mm": 1800.0,
            },
        )

    # Cold-aisle containment roofs & end doors
    for name, tag, aisle, x0, x1, yc, w, z0, thk in CAC_ROOFS:
        add_product(
            model, storey, body_ctx, "IfcCovering", name, "USERDEFINED", "ContainmentRoof",
            placement_matrix((x0 + x1) / 2.0, yc, z0),
            make_box_rep(model, body_ctx, x1 - x0, w, thk),
            "Pset_DCM_Containment",
            {
                "Tag": tag,
                "Aisle": aisle,
                "Length_mm": x1 - x0,
                "Width_mm": w,
                "Thickness_mm": thk,
                "UndersideElevation_mm": z0,
            },
        )
    for name, tag, aisle, x0, x1, yc, w, h in CAC_DOORS:
        add_product(
            model, storey, body_ctx, "IfcDoor", name, "DOOR", "ContainmentDoor",
            placement_matrix((x0 + x1) / 2.0, yc, 0.0),
            make_box_rep(model, body_ctx, x1 - x0, w, h),
            "Pset_DCM_Containment",
            {
                "Tag": tag,
                "Aisle": aisle,
                "Thickness_mm": x1 - x0,
                "Width_mm": w,
                "Height_mm": h,
            },
        )

    # 63 Ceiling sprinklers + 16 In-aisle sprinklers (bottom face at exact deflector Z)
    spr_idx = 0
    for y in CEIL_SPR_YS:
        for x in CEIL_SPR_XS:
            spr_idx += 1
            dx_off, dy_off = CEIL_SPR_OFFSETS.get((x, y), (0.0, 0.0))
            add_product(
                model, storey, body_ctx, "IfcFireSuppressionTerminal", f"SPR-C-{spr_idx:02d}",
                "SPRINKLER", "CeilingSprinkler",
                placement_matrix(x + dx_off, y + dy_off, CEIL_SPR_Z),
                make_cyl_rep(model, body_ctx, SPR_RADIUS, SPR_DEFLECTOR_OFFSET),
                "Pset_DCM_Sprinkler",
                {
                    "MountType": "Ceiling",
                    "DeflectorElevation_mm": CEIL_SPR_Z,
                    "Standoff_mm": SPR_STANDOFF,
                    "NFPA13ObstructionZone_mm": 450.0,
                    "HazardClass": "OH1",
                    "ProtectionArea_m2": 9.0,
                    "MaxSpacing_mm": 4600.0,
                },
            )

    aisle_idx = 0
    for y in AISLE_SPR_YS:
        for x in AISLE_SPR_XS:
            aisle_idx += 1
            add_product(
                model, storey, body_ctx, "IfcFireSuppressionTerminal", f"SPR-A-{aisle_idx:02d}",
                "SPRINKLER", "InAisleSprinkler",
                placement_matrix(x, y, AISLE_SPR_Z),
                make_cyl_rep(model, body_ctx, SPR_RADIUS, SPR_DEFLECTOR_OFFSET),
                "Pset_DCM_Sprinkler",
                {
                    "MountType": "InAisle",
                    "DeflectorElevation_mm": AISLE_SPR_Z,
                    "Standoff_mm": SPR_STANDOFF,
                    "NFPA13ObstructionZone_mm": 450.0,
                    "HazardClass": "OH1",
                    "ProtectionArea_m2": 3.0,
                    "MaxSpacing_mm": 4600.0,
                },
            )

    # -------------------------------------------------------------------------
    # C. OVERHEAD MEP PATHWAYS (CT-1, BW-1, CHW-1) + CONNECTIVITY RELATIONS
    # -------------------------------------------------------------------------
    def connect_segments(elems, links, prefix):
        for idx, (i, j) in enumerate(links, 1):
            rel = model.create_entity(
                "IfcRelConnectsElements",
                GlobalId=det_guid(f"Conn::{prefix}::{idx}"),
                RelatingElement=elems[i],
                RelatedElement=elems[j],
            )
            _ = rel

    # 1. Telecom Cable Tray (CT-1)
    ct_elems = []
    for name, (x0, y0), (x1, y1) in CT_SEGMENTS:
        length = math.hypot(x1 - x0, y1 - y0)
        is_x = abs(x1 - x0) >= abs(y1 - y0)
        wx, wy = (length, CT_W) if is_x else (CT_W, length)
        el = add_product(
            model, storey, body_ctx, "IfcCableCarrierSegment", name,
            "CABLELADDERSEGMENT", "CableTray",
            placement_matrix((x0 + x1) / 2.0, (y0 + y1) / 2.0, CT_Z_BOT),
            make_box_rep(model, body_ctx, wx, wy, CT_H),
            "Pset_DCM_Pathway",
            {
                "Tag": "CT-1",
                "Service": "Telecom",
                "PathwayType": "CableTray",
                "Width_mm": CT_W,
                "Height_mm": CT_H,
                "BottomElevation_mm": CT_Z_BOT,
                "CenterElevation_mm": CT_Z_BOT + CT_H / 2.0,
                "TopElevation_mm": CT_Z_BOT + CT_H,
                "Zone": "Overhead",
                "MinBuswaySeparation_mm": 300.0,
                "Length_mm": length,
            },
        )
        ct_elems.append(el)
    connect_segments(ct_elems, CT_LINKS, "CT")

    # 2. Power Busway (BW-1)
    bw_elems = []
    for name, (x0, y0), (x1, y1) in BW_SEGMENTS:
        length = math.hypot(x1 - x0, y1 - y0)
        is_x = abs(x1 - x0) >= abs(y1 - y0)
        wx, wy = (length, BW_W) if is_x else (BW_W, length)
        el = add_product(
            model, storey, body_ctx, "IfcCableSegment", name,
            "BUSBARSEGMENT", "Busway",
            placement_matrix((x0 + x1) / 2.0, (y0 + y1) / 2.0, BW_Z_BOT),
            make_box_rep(model, body_ctx, wx, wy, BW_H),
            "Pset_DCM_Pathway",
            {
                "Tag": "BW-1",
                "Service": "Power",
                "PathwayType": "Busway",
                "Width_mm": BW_W,
                "Height_mm": BW_H,
                "BottomElevation_mm": BW_Z_BOT,
                "CenterElevation_mm": BW_Z_BOT + BW_H / 2.0,
                "TopElevation_mm": BW_Z_BOT + BW_H,
                "Zone": "Overhead",
                "MaxSupportSpacing_mm": 1500.0,
                "MinTraySeparation_mm": 300.0,
                "Length_mm": length,
            },
        )
        bw_elems.append(el)
    connect_segments(bw_elems, BW_LINKS, "BW")

    # 3. Chilled Water Pipe (CHW-1, DN100 OD 114.3 + 25.4 mm insulation = 165.1 mm OD)
    chw_elems = []
    for name, (x0, y0), (x1, y1) in CHW_SEGMENTS:
        mat, length = pipe_matrix(x0, y0, CHW_Z_CTR, x1, y1)
        el = add_product(
            model, storey, body_ctx, "IfcPipeSegment", name,
            "RIGIDSEGMENT", "ChilledWaterPipe",
            mat,
            make_cyl_rep(model, body_ctx, CHW_R, length),
            "Pset_DCM_Pathway",
            {
                "Tag": "CHW-1",
                "Service": "ChilledWater",
                "PathwayType": "ChilledWaterPipe",
                "NominalDiameter": "DN100",
                "OuterDiameter_mm": CHW_PIPE_OD,
                "InsulationThickness_mm": CHW_INSUL,
                "InsulatedOD_mm": CHW_OD,
                "BottomElevation_mm": CHW_Z_CTR - CHW_R,
                "CenterElevation_mm": CHW_Z_CTR,
                "TopElevation_mm": CHW_Z_CTR + CHW_R,
                "Zone": "Overhead",
                "Length_mm": length,
            },
        )
        chw_elems.append(el)
    connect_segments(chw_elems, CHW_LINKS, "CHW")

    # -------------------------------------------------------------------------
    # D. DIAGNOSTIC SUPPORTS & HANGERS (<= 1500 mm centres per E-101 / A-602)
    #    Compact trapeze saddle bars flush beneath each service (Z >= 2600 mm,
    #    zero clash, zero intrusion into 460 mm sprinkler standoff zone)
    # -------------------------------------------------------------------------
    def add_supports(segments, width_mm: float, z_top_mm: float, obj_type: str, prefix: str, max_spacing: float):
        sup_h = 20.0
        sup_t = 40.0
        sup_z0 = z_top_mm - sup_h
        sup_idx = 0
        for _, (x0, y0), (x1, y1) in segments:
            length = math.hypot(x1 - x0, y1 - y0)
            if length < 600.0:
                continue
            is_x = abs(x1 - x0) >= abs(y1 - y0)
            # Place supports inset 300 mm from ends, spaced <= max_spacing
            usable = max(0.0, length - 600.0)
            n_spans = max(1, int(math.ceil(usable / max_spacing)))
            for k in range(n_spans + 1):
                frac = (300.0 + usable * (k / n_spans)) / length
                sx = x0 + frac * (x1 - x0)
                sy = y0 + frac * (y1 - y0)
                sup_idx += 1
                wx, wy = (sup_t, width_mm) if is_x else (width_mm, sup_t)
                add_product(
                    model, storey, body_ctx, "IfcBuildingElementProxy", f"{prefix}-{sup_idx:03d}",
                    "USERDEFINED", obj_type,
                    placement_matrix(sx, sy, sup_z0),
                    make_box_rep(model, body_ctx, wx, wy, sup_h),
                    "Pset_DCM_Support",
                    {
                        "Service": prefix,
                        "MaxSpacing_mm": max_spacing,
                        "BottomElevation_mm": sup_z0,
                        "TopElevation_mm": z_top_mm,
                    },
                )

    add_supports(BW_SEGMENTS, BW_W, BW_Z_BOT, "BuswaySupport", "SUP-BW", 1450.0)
    add_supports(CT_SEGMENTS, CT_W, CT_Z_BOT, "TraySupport", "SUP-CT", 1500.0)
    add_supports(CHW_SEGMENTS, CHW_OD, CHW_Z_CTR - CHW_R, "PipeHanger", "SUP-CHW", 2400.0)

    # -------------------------------------------------------------------------
    # E. DIAGNOSTIC SERVICE TERMINATIONS / TAP-OFF BOXES (zero clash, >= 2600 mm)
    # -------------------------------------------------------------------------
    # Busway tap-off boxes (2 per hot aisle, sitting flush on top of BW-1 at Z=2767..2797)
    tap_coords = [
        ("TAP-BW-AB-W", 7000.0, 4150.0), ("TAP-BW-AB-E", 15000.0, 4150.0),
        ("TAP-BW-CD-W", 7000.0, 10250.0), ("TAP-BW-CD-E", 15000.0, 10250.0),
        ("TAP-BW-EF-W", 7000.0, 15650.0), ("TAP-BW-EF-E", 15000.0, 15650.0),
    ]
    for tname, tx, ty in tap_coords:
        add_product(
            model, storey, body_ctx, "IfcBuildingElementProxy", tname,
            "USERDEFINED", "BuswayTap",
            placement_matrix(tx, ty, BW_Z_BOT + BW_H),
            make_box_rep(model, body_ctx, 120.0, 100.0, 30.0),
        )

    # Tray drop-out waterfalls (2 per hot aisle, flush on top of CT-1 at Z=2747..2777)
    drop_coords = [
        ("DROP-CT-AB-W", 7000.0, 4900.0), ("DROP-CT-AB-E", 15000.0, 4900.0),
        ("DROP-CT-CD-W", 7000.0, 9500.0), ("DROP-CT-CD-E", 15000.0, 9500.0),
        ("DROP-CT-EF-W", 7000.0, 14900.0), ("DROP-CT-EF-E", 15000.0, 14900.0),
    ]
    for dname, dx, dy in drop_coords:
        add_product(
            model, storey, body_ctx, "IfcBuildingElementProxy", dname,
            "USERDEFINED", "TrayDrop",
            placement_matrix(dx, dy, CT_Z_BOT + CT_H),
            make_box_rep(model, body_ctx, 150.0, 150.0, 30.0),
        )

    # CHW valve/termination stubs at perimeter CRAH drops (flush below CHW-1 at Z=2772.45..2822.45)
    chw_terms = [
        ("TERM-CHW-CRAH01", 2350.0, 1450.0),
        ("TERM-CHW-CRAH02", 9600.0, 1950.0),
        ("TERM-CHW-CRAH03", 18000.0, 1800.0),
        ("TERM-CHW-CRAH04", 25150.0, 1800.0),
    ]
    for cname, cx, cy in chw_terms:
        add_product(
            model, storey, body_ctx, "IfcBuildingElementProxy", cname,
            "USERDEFINED", "CHWTermination",
            placement_matrix(cx, cy, CHW_Z_CTR - CHW_R - 50.0),
            make_box_rep(model, body_ctx, 100.0, 100.0, 50.0),
        )

    # Normalize all remaining IfcRoot GlobalIds and set orderings deterministically
    rel_idx = 0
    for ent in model.by_type("IfcRelationship"):
        rel_idx += 1
        ent.GlobalId = det_guid(f"Rel::{ent.is_a()}::{rel_idx}")
    for ua in model.by_type("IfcUnitAssignment"):
        ua.Units = tuple(sorted(ua.Units, key=lambda u: u.id()))
    for rel in model.by_type("IfcRelContainedInSpatialStructure"):
        rel.RelatedElements = tuple(sorted(rel.RelatedElements, key=lambda e: e.id()))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    model.write(out_path)


if __name__ == "__main__":
    build_model(OUT_PATH)
