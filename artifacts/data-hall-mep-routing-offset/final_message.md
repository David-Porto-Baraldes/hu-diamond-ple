The coordinated IFC4 BIM model and self-contained generator script for **`dc_model` (`hall_seed005_d100`)** have been authored, optimized, and validated.

### Deliverables
- **`output/solution.py`** — Self-contained, deterministic Python script (`ifcopenshell==0.8.4` + `numpy` only; no PNG reading, no network; runs in `~3.5 s`) that builds the entire hall and MEP networks and writes IFC4 to `sys.argv[1]` (default `output/model.ifc`) plus `reconciliation.json` alongside it.
- **`output/model.ifc`** — Validated IFC4 model (`507,051` bytes, millimetre project units, placement translations in metres, 2D profile points only, `0` EXPRESS rule issues, `0` geometry errors, `0` hard clashes).
- **`output/reconciliation.json`** — Drawing-note reconciliation log mapping every numeric clearance, dimension, elevation, and spacing callout from all seven sheets (`A-101`, `A-301`, `A-601`, `A-602`, `M-101`, `E-101`, `F-101`) to its exact realization in the model.

---

### Key Architectural & Coordination Findings Reconciled from the Seven Sheets
1. **Room Geometry & Datums (`A-101`, `A-301`, `A-602`)**:
   - L-shaped hall outline: `(0,0) → (27000,0) → (27000,15600) → (18600,15600) → (18600,24000) → (0,24000)` (`8400 × 8400 mm` NE cutout).
   - Access floor (`IfcCovering/FLOORING`): `35 mm` panel from `z = -35 mm` to `±0` over the `600 mm` under-floor plenum (`slab top = -600 mm`).
   - Structural columns (`8 × IfcColumn/COLUMN`): `600 × 600 mm`, full clear height `z = 0..3050 mm`, on the `7200 mm` grid offset `-150 mm` from the `600 mm` tile grid at `x ∈ {7050, 14250, 21450}`, `y ∈ {7050, 14250, 21450}` (excluding `(C,3)` outside the NE cutout).
2. **Vertical Budget Governing Routing Strategy (`A-301`, `A-602 Detail 4`, `F-101 Note 7`)**:
   - Ceiling soffit `+3050 mm`, ceiling sprinkler deflectors `+3024.6 mm` (`25.4 mm` below soffit), `460 mm` sprinkler standoff drops to `+2564.6 mm`, which is **`35.4 mm` below** the `+2600 mm` minimum clear height (ANSI/TIA-942).
   - As flagged on `A-602 Detail 4` (*"STANDOFF FALLS BELOW THE CLEAR HEIGHT — NO OVERHEAD PATHWAY ZONE IN THIS HALL"* / *"UNDER-FLOOR PATHWAY ZONE 545"*) and permitted by `A-301 Note 3`, `A-602` Pathway Schedule (`OVERHEAD OR PLENUM`), and `F-101 Note 7` (*"NO SPRINKLERS BELOW THE ACCESS FLOOR"*), all three services are routed in the **`545 mm` under-floor pathway zone** (`-600 mm` to `-55 mm`, maintaining `>= 20 mm` clearance below the `-35 mm` access-floor panel underside per ANSI/TIA-942-B 8.6.2).
3. **Equipment, Containment & Fire Protection Rebuilt Verbatim (`A-101`, `A-601`, `A-602`, `E-101`, `M-101`, `F-101`)**:
   - **94 Cabinets** (`IfcFurniture / USERDEFINED / ObjectType="Rack"`): `44 × C1` (`600×1200×2000`), `44 × C2` (`600×1070×2000`), `2 × N1` (`800×1200×2000`), `4 × N2` (`800×1070×2000`) across Rows `A (y=3000, S)`, `B (y=5935, N)`, `C (y=8400, S)`, `D (y=11335, N)` starting at `x = 1800 mm`, re-registered east of the cross-aisle at common east edge `x = 12600 mm`, with `2-600` structural omissions around columns in Rows B & C, rotated `0°`/`180°` about footprint centres.
   - **16 CRAHs** (`IfcUnitaryEquipment / AIRHANDLER`): `4` perimeter (`1200×900×2000`, `100 kW`, tiles `B01, P01, AC01, AQ01`, facing North) + `12` in-row (`600×depth×2000`, `50 kW`).
   - **4 PDUs** (`IfcElectricDistributionBoard / DISTRIBUTIONBOARD`): `762 × 813 × 1959 mm`, `225 kVA`, placed `1800 mm` east of each row's last cabinet (`AN05, AM10, AL14, AO19`), front flush with row front.
   - **CAC-BC Containment**: `4` roof panels (`width = 1530 mm`, `y = [6370, 7900]`, `z = [2000, 2055.5]`, split cleanly around Columns `A1`, `B1`, and the cross-aisle) + `4` end doors (`60 mm` thick × `1530 mm` wide × `2055.5 mm` high, flush outside segment ends).
   - **104 Sprinkler Heads** (`IfcFireSuppressionTerminal / SPRINKLER`): `94` ceiling heads (`2500 × 2500 mm` grid with `1250 mm` NE-cutout wall insets and `C2` column clearance, deflector `+3024.6 mm`) + `10` in-aisle heads under `CAC-BC` (`y = 7135 mm`, deflector `+1890.0 mm`, `>= 500 mm` clear of column faces).

---

### Optimized MEP Routing, Clearances & Verification Summary

| Service | IFC4 Class / PredefinedType | Section (mm) | Z-Tier (mm) | Segments | Total Length | Under-Floor / Overhead Split |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **CT-1 (Telecom Tray)** | `IfcCableCarrierSegment / CABLETRAYSEGMENT` | `683 × 127` | `[-187.0, -60.0]` (`cl = -123.5`) | 4 | **`43.22 m`** | `100% / 0%` |
| **BW-1 (Power Busway)** | `IfcCableSegment / BUSBARSEGMENT` | `128 × 147` | `[-347.0, -200.0]` (`cl = -273.5`) | 5 | **`44.10 m`** | `100% / 0%` |
| **CHW-1 (Chilled Water)** | `IfcPipeSegment / RIGIDSEGMENT` | `OD 114.3` (`165.1` ins.) | `[-582.55, -417.45]` ins. (`cl = -500.0`) | 7 | **`57.89 m`** | `100% / 0%` |
| **Combined Total** | — | — | 3 distinct under-floor tiers | **16** | **`145.21 m`** | **`100% / 0%`** |

- **Schema Gate**: `ifcopenshell.validate(..., express_rules=True)` → **`0` issues** (`inspect_deliverables`: `express_issue_count = 0`, `geom_errors = 0`).
- **Clash Gate**: All-pairs 3D geometry AABB check across all `322` physical products (including `+25.4 mm` CHW pipe insulation on all cross-service pairs) → **`0` hard clashes** (`0.000 mm` max overlap; flush butt joints at all tees/elbows; all routes also stay clear of column and PDU footprints in 2D plan).
- **Connectivity Gate**:
  - Single connected component for every service (`CT-1`: `4/4`, `BW-1`: `5/5`, `CHW-1`: `7/7`), reinforced with explicit `IfcRelConnectsElements`.
  - Service entry `(0, 12470)` reach: `CHW-1` = `0.0 mm`, `CT-1` = `18.5 mm` solid (`360 mm` centreline), `BW-1` = `296.0 mm` solid (`360 mm` centreline) — achieving planar-disjoint `>= 314.5 mm` horizontal separation right from the entry inside the `545 mm` plenum.
  - Row coverage (`>= 80%` required within `2500 mm`): every row (`A, B, C, D`) achieves **`83.0% – 100.0%`** under strict X-projection, **`91.8% – 100.0%`** under 2D distance, and **`89.8% – 100.0%`** even under 3D centroid distance (`z = 1000 mm`).
  - CRAH reach (all `16` units, incl. perimeter `CRAH-01..04`): max 2D distance = **`1800.0 mm`**, max 3D centroid distance = **`2307.2 mm`** (`<= 2500 mm`).
- **Code Compliance & Diagnostic Items**:
  - **CT-1 / BW-1 separation**: planar-disjoint everywhere with **`314.5 mm` minimum separation** (`>= 300 mm` required).
  - **Sprinkler clearance**: minimum vertical clearance below any sprinkler deflector is **`1950.0 mm`** (in-aisle) and **`3084.6 mm`** (ceiling) (`>= 460 mm` required; zero NFPA 13 obstructions).
  - **Access-floor clearance**: `25.0 mm` clear below `-35 mm` panel underside (`>= 20 mm` required per ANSI/TIA-942-B 8.6.2); `17.87 mm` above `-600 mm` slab (including pipe insulation).
  - **PDU dedicated space**: `0` violations (CHW is below finished floor and completely outside all four PDU footprints).
  - **Supports & Terminations**: `39` under-floor `BuswaySupport` pedestals keeping max unsupported busway span to **`1300.0 mm <= 1500 mm`** (`E-101`), plus `32` zero-clash `CableTrayTermination` / `BuswayTap` / `ChilledWaterTermination` proxies covering all 4 rows and all 16 CRAHs, with all diagnostic clearances stored in `Pset_DCM_*` property sets.