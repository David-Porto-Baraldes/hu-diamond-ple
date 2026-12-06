### Deliverables Produced
- **`output/solution.py`** (54,412 bytes): Self-contained, deterministic Python script (`ifcopenshell==0.8.4.post1` + `numpy` + stdlib only; zero PNG reading, zero network; executes in ~2.3 s vs. 300 s limit; bit-for-bit deterministic IFC body output). Writes the coordinated IFC4 model to `sys.argv[1]` (default `output/model.ifc`) and writes the reconciliation log alongside it.
- **`output/model.ifc`** (398,935 bytes): Validated IFC4 coordination model in millimetre project units (`IfcSIUnit` `MILLIMETRE`, placement-matrix translations in metres, strictly 2D `IfcCartesianPoint` profile points). Passes `ifcopenshell.validate.validate(..., express_rules=True)` with **0 errors and 0 warnings**.
- **`output/reconciliation.json`** (7,164 bytes): Complete drawing-note reconciliation log across all seven sheets (`A-101`, `A-301`, `A-601`, `A-602`, `M-101`, `E-101`, `F-101`) plus achieved clearances, length splits, tier elevations, support spans, and termination diagnostics.

---

### Drawing Reconciliation & As-Drawn Hall Geometry (`hall_seed005_d100`)
All seven sheets were reconciled directly into literal coordinates:
1. **Room Envelope (`A-101`, `A-301`)**: L-shaped hall (`27000 × 24000 mm` overall, origin `(0, 0)` at SW internal corner) with an `8400 × 8400 mm` NE notch (`X > 18600 mm, Y > 15600 mm`). Modeled with `IfcSpace`, structural floor slab (`Z = -800..-600 mm`), `35 mm` access floor (`Z = -35..0 mm`, leaving `565 mm` clear plenum), ceiling slab (`Z = +3050..+3250 mm`), and 6 exterior perimeter walls strictly outside the internal boundary.
2. **Structural Grid & Columns (`A-101`, `A-301`)**: `7200 mm` column grid offset `-150 mm` from the `600 × 600 mm` floor-tile grid (`X, Y ∈ {7050, 14250, 21450}`). Intersection `(21450, 21450)` falls inside the NE notch and is omitted, yielding **8 full-height `600 × 600 × 3050 mm` `IfcColumn` elements** (`Z = 0..3050 mm` per A-301 Note 4).
3. **Equipment Fit-Out (`A-101`, `A-601`, `M-101`, `E-101`)**:
   - **94 Cabinets** (`IfcFurniture`, `PredefinedType="USERDEFINED"`, `ObjectType="Rack"`, `Pset_DCM_Rack`): 44 `C1` (`600×1200`), 44 `C2` (`600×1070`), 2 `N1` (`800×1200`), 4 `N2` (`800×1070`), height `2000 mm`, 42 RU, `8.0 kW`, `1363 kg`. Cumulative West-to-East bay accumulation from `X = 1800 mm` with cross-aisle re-registration of every East row half to tile `V` (`X = 12600 mm`) and `2—600` omitted column bays in Rows B & C: Row A = 26 (`Y = 2400..3600`, South), Row B = 21 (`Y = 5400..6470`, North), Row C = 20 (`Y = 7800..9000`, South), Row D = 27 (`Y = 10800..11870`, North).
   - **16 CRAHs** (`IfcUnitaryEquipment / AIRHANDLER`, `Pset_DCM_CRAH`): 4 perimeter units (`CRAH-01..04`, `1200×900×2000 mm`, `100 kW`, `20000 m³/h`, DN 100, North-facing at tiles `B01, P01, AC01, AQ01`) + 12 in-row units (3 per row, `600 × row_depth × 2000 mm`, `50 kW`, `9000 m³/h`, DN 50).
   - **4 PDUs** (`IfcElectricDistributionBoard / USERDEFINED / "PDU"`, `Pset_DCM_PDU`): `762 × 813 × 1959 mm`, `225 kVA`, `900 mm` front working space, `1800 mm` dedicated electrical space above, at `AN05`, `AM10`, `AL14`, `AO19` aligned with row front faces.
   - **Cold-Aisle Containment `CAC-BC`** (`A-602`, `A-101`): 4 `IfcCovering` roof panels (`1530 × 55.5 mm`, `Y = 6370..7900`, `Z = 2000..2055.5 mm`, split around columns and cross-aisle: `[1800..6750]`, `[7350..11400]`, `[12600..13950]`, `[14550..21000]`) + 4 `IfcDoor` end doors (`60 × 2055.5 mm`, `Y = 6470..7800`, clear aisle width `1330 mm`, flush outside panel ends).
   - **104 Sprinkler Heads** (`IfcFireSuppressionTerminal / SPRINKLER`, `Pset_DCM_Sprinkler`, `F-101`): 94 ceiling heads (`Z_deflector = +3005 mm`, `2500 mm` base grid, `1250 mm` wall offsets at notch walls `X = 17350` and `Y = 14350`, with head at `(21250, 13750)` retained clear of `COL-C2`) + 10 in-aisle heads (`Z_deflector = +1890 mm`, `Y = 7135 mm`) under the `CAC-BC` roof panels.

---

### Governing Vertical Reconciliation & Optimized MEP Routing
- **Governing Datum Discovery (`A-301` Note 2 & `A-602` Detail 1)**: Ceiling soffit is `+3050 mm`, ceiling sprinkler deflectors are at `+3005 mm`, and the `460 mm` NFPA 13 standoff extends down to `+2545 mm` — which falls **below** the `+2600 mm` ASHRAE TC 9.9 minimum clear height (`2545 < 2600 mm`). Consequently, no overhead pathway zone exists in this hall; all three services (`CT-1`, `BW-1`, `CHW-1`, all permitted in `OVERHEAD OR PLENUM` per `A-602`) are routed cleanly inside the `565 mm` under-floor plenum (`Z = -600..-35 mm`) with `>= 28 mm` clearance to both structural slab and access-floor panel (`>= 20 mm` required per `A-301` Note 3).
- **Tier Assignment & Non-Crossing Planar Topology**:
  - **Telecom Cable Tray `CT-1`** (`IfcCableCarrierSegment / CABLETRAYSEGMENT`, `683 × 127 mm`, `Z = [-190.00..-63.00] mm`, center `-126.50 mm`): 4 straight axis-aligned butt-jointed segments entering at `(0, 12860)` via West spine (`X = 1450`) and shared hot-aisle headers (`Y = 10200` for C/D, `Y = 4800` for A/B). Total length = **`42.919 m`**.
  - **Power Busway `BW-1`** (`IfcCableSegment / BUSBARSEGMENT`, `128 × 147 mm`, `Z = [-210.00..-63.00] mm`, center `-136.50 mm`): 5 straight axis-aligned butt-jointed segments entering at `(0, 12140)` via West spine (`X = 300`), A/B header (`Y = 4050`), East riser (`X = 18950`), and C/D header (`Y = 9450` back to `X = 2150`). Forms a planar non-crossing pair with `CT-1`, guaranteeing **`>= 314.50 mm`** horizontal separation everywhere (exceeding the `300 mm` limit with zero XY crossings). Total length = **`49.240 m`**.
  - **Chilled-Water Pipe `CHW-1`** (`IfcPipeSegment / RIGIDSEGMENT`, DN 100 steel OD `114.3 mm` + `25.4 mm` insulation modeled at full `165.1 mm` insulated OD, `Z = [-567.55..-402.45] mm`, center `-485.00 mm`): 7 straight axis-aligned butt-jointed segments entering at `(0, 12500)` via West spine (`X = 1200`), C/D header (`Y = 9870`), A/B header (`Y = 4350`), and 3 perimeter CRAH stubs (`X = 9600, 17400, 24700`). Maintains **`>= 192.45 mm`** vertical separation below `BW-1` and **`>= 212.45 mm`** below `CT-1`. Total length = **`58.220 m`**.
  - **Combined Total Route Length**: **`150.379 m`** (`100%` under-floor plenum, `0.0 m` in `0..2600 mm` clear-height band, `0.0 m` overhead).

---

### Verification & Diagnostic Summary
Verified via independent full-model OCCT 3D mesh extraction (`ifcopenshell.geom`), `ifcopenshell.validate(..., express_rules=True)`, and two-run determinism testing:
- **Schema & Express Gate**: **PASS** (0 validation errors/warnings; `MILLIMETRE` length units; 0 non-2D profile points; bit-for-bit deterministic output).
- **Hard Clash Gate**: **PASS** — **0 clashes (`> 0.5 mm`) across all 55,611 pairs** of 334 physical 3D OCCT solids (exact `0.000 mm` overlap at all butt-jointed MEP junctions, columns, slabs, containment, equipment, supports, and drops).
- **Connectivity & Coverage Gate**: **PASS** — 100% single connected network per service reaching West-wall entry `(0, 12500)` (`CHW-1`: `0.0 mm`, `CT-1` edge: `18.5 mm` / CL `360 mm`, `BW-1` edge: `296 mm` / CL `360 mm`); every row covered `>= 82.1%` strict X-overlap (`>= 93%` within `2500 mm`) by all three services; `CHW-1` within `<= 1900 mm` 2D (`<= 2415 mm` 3D to mid-height) of all 16 CRAHs (12 in-row + 4 perimeter).
- **Code Compliance & Diagnostics**:
  - Headroom (`2600 mm`): **0 violations**.
  - Sprinkler standoff (`460 mm`) & NFPA 13 obstruction rule: **0 violations**; minimum vertical clearance from any deflector to any MEP service = **`1953.00 mm`** (`>= 3068.00 mm` from ceiling deflectors).
  - Tray–Busway separation (`>= 300 mm` on at least one axis): **`314.50 mm`** minimum achieved.
  - PDU dedicated space (`1800 mm` above PDU): **0 violations**; CHW is `2361.45 mm` below PDU tops and `>= 455.45 mm` horizontally outside every PDU footprint.
  - Plenum clearances (`>= 20 mm`): **`32.45 mm`** above structural slab (`-600 mm`), **`28.00 mm`** below access floor (`-35 mm`).
  - **Supports (`E-101` `1500 mm` max)**: 45 `BuswaySupport` pedestals placed at **`1243.0 mm` max unsupported span** (`<= 1500 mm`), all clear of `CHW-1`.
  - **Service Drops / Terminations**: 30 clash-free plenum collars (`10 CableTrayDrop`, `10 BuswayTap`, `10 CHWTermination`).