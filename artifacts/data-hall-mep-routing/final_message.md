The coordinated IFC4 model for data hall `hall_seed000_d000` has been authored from the seven-sheet drawing set (`A-101`, `A-301`, `A-601`, `A-602`, `M-101`, `E-101`, `F-101`), optimized for minimal clash-free overhead MEP routing, and verified against all schema, clash, connectivity, and code-compliance gates.

### Deliverables
- **`output/solution.py`** (35,832 bytes): Self-contained, deterministic Python script using only `ifcopenshell==0.8.4` and `numpy` (no PNG reads, no network). Runs in ~2.8 s and writes the IFC4 model to `sys.argv[1]` (default `output/model.ifc`).
- **`output/model.ifc`** (532,023 bytes, 9,281 entities, 429 geometric products): Validated IFC4 model in millimetre project units (with metre placement-matrix translations and 2D profile points only).
- **`output/reconciliation.json`** (6,957 bytes): Structured drawing-note reconciliation log documenting every dimension, elevation, spacing, and clearance extracted from all seven sheets and how each was applied.

---

### Reconciled Hall Geometry & Fit-Out Summary (Units: mm)
- **Room Envelope & Datums (`A-101`, `A-301`, `A-602`)**: Interior `27,000 × 21,000 mm` (`45 × 35` tiles on `600 × 600 mm` grid `A..AS × 01..35`, origin at SW interior corner); finished floor at `±0 mm`, `35 mm` access-floor panel (`Z ∈ [-35, 0]`), structural slab top at `-900 mm` (`865 mm` clear under-floor plenum), minimum clear height `+2,600 mm`, ceiling slab soffit `+3,600 mm`.
- **Structural Columns (`A-101` Note 6, `A-301` Note 4)**: 6 columns (`600 × 600 mm`, full clear height `Z ∈ [0, 3,600]`) at `X ∈ {8,400, 16,800, 25,200}` and `Y ∈ {8,400, 16,800}`.
- **Cabinets (`A-601`, `A-101`)**: 128 `IfcFurniture` (`USERDEFINED` / `"Rack"`) units across Rows A–F (`119 × C1` at `600 × 1,200 × 2,000 mm` + `9 × N1` at `800 × 1,200 × 2,000 mm`, 42U, 8.0 kW, 1,250 kg), with exact bay accumulation from `X = 1,800 mm` (west half) and common cross-aisle east edge `X = 11,400 mm` (east half), including column gaps in Rows C & F and spare (`SP`) positions; facing rotations applied about each footprint centre (Rows A/C/E South `-Y`; Rows B/D/F North `+Y`).
- **CRAH Units (`A-601`, `M-101`)**: 4 perimeter units (`CRAH-01..04`, `1,200 × 900 × 2,000 mm`, 100 kW, facing North at `Y ∈ [0, 900]` on tiles `B01, P01, AC01, AQ01`) + 18 in-row units (`CRAH-A01..F03`, `600 × 1,200 × 2,000 mm`, 50 kW, 3 per row).
- **PDUs (`A-601`, `E-101`, `A-101` Note 8)**: 6 `IfcElectricDistributionBoard` (`PDU-01..06`, `762 × 813 × 1,959 mm`, 225 kVA), placed `1,800 mm` east of each row's east end with front flush to its row's front face (`900 mm` front working clearance; `1,800 mm` dedicated electrical space above).
- **Cold-Aisle Containment (`A-602`, `A-101`)**: 4 roof panels (`CAC-BC` & `CAC-DE`, west `[1,800, 10,000]` and east `[11,400, 19,800]`, width `1,400 mm`, thickness `55.5 mm`, underside `+2,000 mm`) + 8 end doors (`60 × 1,200 × 2,055.5 mm`) flush at section ends with zero overlap.
- **Sprinklers (`F-101`, `A-301`)**: 63 ceiling pendent heads (`9 × 7` grid at `3,000 × 3,000 mm`, `9.0 m²/head ≤ 12.1 m²` OH1, deflector at `+3,574.6 mm = 3,600 - 25.4 mm`; heads at `(16,500, 16,500)` and `(25,500, 16,500)` offset `35 mm` off the corners of `Column-B2` and `Column-C2` per `F-101` to maintain `10 mm` solid clearance) + 16 in-aisle heads beneath the containment roofs (deflector at `+1,974.6 mm`).

---

### Optimized Overhead MEP Routing & Verification Results
All three services route 100% overhead from the west-wall service entry (`X = 0, Y = 9,900 mm`) along the three `1,800 mm`-wide hot aisles (`A/B`, `C/D`, `E/F`), eliminating column/containment conflicts and achieving a planar non-crossing Tray/Busway layout at the topological lower bound:

| Service | IFC Class / ObjectType | Section (mm) | Elevation Band `Z` (mm) | Segments | Connected | Overhead Length | Under-Floor Length |
|---|---|---|---|---:|---|---:|---:|
| **CT-1 (Telecom)** | `IfcCableCarrierSegment` / `CableTray` | `683 W × 127 H` | `[2,620.0, 2,747.0]` | 4 | 4/4 (58.5 mm to entry) | **58.46 m** | 0.00 m |
| **BW-1 (Power)** | `IfcCableSegment` / `Busway` | `126 W × 147 H` | `[2,620.0, 2,767.0]` | 5 | 5/5 (287.0 mm to entry) | **65.14 m** | 0.00 m |
| **CHW-1 (Chilled Water)** | `IfcPipeSegment` / `ChilledWaterPipe` | `DN100` (`114.3` + `2×25.4` insul = **`165.1 OD`**) | `[2,822.45, 2,987.55]` (`Z_ctr = 2,905`) | 9 | 9/9 (0.0 mm to entry) | **74.87 m** | 0.00 m |
| **Total** | | | | **18** | **100%** | **198.47 m** | **0.00 m** |

#### Gate & Code-Compliance Verification (measured directly on `ifcopenshell.geom` 3D solids)
- **Schema Gate (`ifcopenshell.validate(..., express_rules=True)`)**: **0 errors, 0 warnings**; deterministic output verified (`IDENTICAL` across repeated runs excluding `FILE_NAME` timestamp).
- **Clash Gate (all 429 products, all-pairs 3D solid check)**: **0 hard clashes (`> 2.0 mm`)** and **0 micro-overlaps (`> 0.1 mm`)**, including same-service segment joints and `25.4 mm` CHW pipe insulation.
- **Row Coverage (`≥ 80%` along row within `2,500 mm` across row)**:
  - `CT-1`: A `84.6%`, B `81.8%`, C `96.2%`, D `94.0%`, E `85.8%`, F `81.0%`
  - `BW-1`: A `85.8%`, B `82.8%`, C `86.0%`, D `84.0%`, E `95.0%`, F `89.4%`
  - `CHW-1`: A `95.8%`, B `82.4%`, C `92.6%`, D `89.6%`, E `86.6%`, F `82.0%`
- **CRAH Reach (`≤ 2,500 mm` to all 22 CRAHs)**: Maximum distance across all 4 perimeter and 18 in-row CRAHs is **`1,500.0 mm` (2D XY)**, **`1,710.7 mm` (3D to top)**, and **`2,360.5 mm` (3D to centroid)**.
- **Headroom (`≥ 2,600 mm`)**: Minimum overhead service bottom = **`2,620.0 mm`** (all overhead elements including supports/taps `≥ 2,600.0 mm`).
- **Sprinkler Clearances (`≥ 460 mm` standoff & `450 mm` NFPA 13 obstruction rule)**: Minimum vertical clearance from ceiling sprinkler deflectors (`3,574.6 mm`) to highest overhead service top (`CHW-1` at `2,987.55 mm`) = **`587.05 mm`** (`+127.05 mm` margin); all pathway widths `≤ 683 mm < 1,200 mm`.
- **Tray–Busway Separation (`≥ 300 mm` on ≥ 1 axis per ANSI/TIA-569-E)**: Achieved minimum separation = **`337.0 mm`** (`+37.0 mm` margin).
- **PDU Dedicated Electrical Space (`1,800 mm` above PDUs per NEC 110.26(E))**: **0 violations**; CHW stays south of `PDU-01` along `Y = 1,800 mm` with minimum XY clearance **`517.5 mm`** to every PDU footprint.
- **Diagnostics**: 50 `BuswaySupport` proxies (max spacing **`1,445.5 mm ≤ 1,500 mm`** per NEMA BU 1.1 / `E-101`), 43 `TraySupport` proxies, 42 `PipeHanger` proxies, plus 6 `BuswayTap`, 6 `TrayDrop`, and 4 `CHWTermination` proxies, all clash-free and within `[2,600, 2,988] mm`.