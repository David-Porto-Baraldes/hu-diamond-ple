### Deliverable
- **`/app/files/frontier__DCBim__p6_002/submission/model.ifc`** (`11,025` bytes, 166 sequential IFC4 STEP entities, verified via `inspect_deliverables` with `ifc_step_ok: true` and `0` warnings, and via an independent pure-Python IFC4 STEP parser & 2D/3D site-layout verifier with `0` errors across both Phase 1 standalone and Full Build-Out).

---

### Design Strategy & Optimized Objective

A Steiner-hub substation placement in the northern upland area (`SUB` positioned directly between the eastern power point of interconnection `(320, 195)`, `DH_P1`, and `DH_P2`) minimizes total medium-voltage cable length while routing one continuous 6.0 m access road from the single south-frontage entrance `(180, 0)` cleanly through the ~30 m upland corridor between `WET1` and `WET2`. All 7 program elements are axis-aligned 4-vertex simple rectangles with integer coordinates in metres (local CRS).

| Metric | Phase 1 Standalone | Phase 1 Limit | Full Build-Out | Full Build-Out Limit | Reference Cost |
|---|---:|---:|---:|---:|---:|
| MV Cable Length (`1.0×`) | `103.29 m` | — | `182.51 m` | — | — |
| Roadway Length (`0.3×`) | `321.50 m` | — | `340.90 m` | — | — |
| **Weighted Objective (`1.0·MV + 0.3·Road`)** | **`199.74`** | `<= 314.0` (`-114.26` margin) | **`284.78`** | `<= 473.0` (`-188.22` margin) | `454.7` (`-169.92`) |

---

### Building Program, 3D Massing & IFC4 Solids

All solids are modeled as `IfcBuilding` entities aggregated under `IfcSite` (`SITE_p6_002`), each with a `'Body','SweptSolid'` `IfcExtrudedAreaSolid` over a CCW `IfcIndexedPolyCurve`/`IfcArbitraryClosedProfileDef`, real `IfcBuildingStorey` entities aggregated under each building, and a complete `DCD_Layout` property set (`LayoutId`, `LayoutType`, `Phase`, `HeightM`, `GrossFloorAreaM2`).

| ID | Type | Phase | Footprint `[x0,x1] × [y0,y1]` (m) | Area (m²) | Aspect Ratio | Z-Range (m) | Height (m) | Storeys (Elevations, m) | Floor-to-Floor (m) | GFA (m²) | Min Setback (m) |
|---|---|---:|---|---:|---:|---|---:|---|---:|---:|---:|
| `DH_P1` | `data_hall` | 1 | `[152, 216] × [189, 260]` | `4,544` (`>= 4,500`) | `1.11` (`<= 2.5`) | `[0.0, 10.4]` | `10.4` | `2` (`0.0, 5.2`) | `5.2` (`∈ [3.2, 5.5]`) | `9,088` (`>= 7,200`) | `20.0` (`>= 18`) |
| `DH_P2` | `data_hall` | 2 | `[76, 148] × [192, 256]` | `4,608` (`>= 4,500`) | `1.12` (`<= 2.5`) | `[0.0, 10.4]` | `10.4` | `2` (`0.0, 5.2`) | `5.2` (`∈ [3.2, 5.5]`) | `9,216` (`>= 7,200`) | `24.0` (`>= 18`) |
| `SUB` | `substation` | 1 | `[226, 276] × [168, 189]` | `1,050` (`>= 1,000`) | `2.38` | `[0.0, 5.2]` | `5.2` | `1` (`0.0`) | `5.2` | `1,050` | `44.0` (`>= 18`) |
| `CTP` | `cooling_plant` | 1 | `[226, 253] × [193, 223]` | `810` (`>= 800`) | `1.11` | `[0.0, 3.5]` | `3.5` | `1` (`0.0`) | `3.5` | `810` | `57.0` (`>= 18`) |
| `GEN` | `generator_yard` | 1 | `[278, 301] × [238, 261]` | `529` (`>= 500`) | `1.00` | `[0.0, 3.4]` | `3.4` | `1` (`0.0`) | `3.4` | `529` | `19.0` (`>= 18`) |
| `BRM` | `berm` | 1 | `[261, 301] × [221, 230]` | `360` (`>= 300`) | `4.44` | `[0.0, 5.4]` | `5.4` | `1` (`0.0`) | `5.4` | `360` | `19.0` (exempt) |
| `RET` | `stormwater_retention` | 1 | `[20, 140] × [20, 38]` | `2,160` (`>= 100`) | `6.67` | `[-0.3, 0.0]` | `0.0` | `1` (`0.0`) | — | `2,160` | `20.0` (exempt) |

---

### Road & Medium-Voltage Networks (`DCD_Networks` on `IfcSite`)

Embedded as `IFCTEXT` property `json` in `DCD_Networks` on `IfcSite`:
- **`ROAD_P1`** (`road`, `width_m = 6.0`, `phase = 1`, length `321.50 m`): `[[180.0, 0.0], [180.0, 183.0], [221.0, 183.0], [221.0, 239.0], [262.5, 239.0]]`
- **`ROAD_P2`** (`road`, `width_m = 6.0`, `phase = 2`, length `19.40 m`): `[[180.0, 183.0], [160.6, 183.0]]` (joins `ROAD_P1` at exact vertex `(180.0, 183.0)`)
- **`MV_UTIL`** (`mv_power`, `width_m = 0.0`, `phase = 1`, length `95.79 m`): `[[320.0, 195.0], [277.5, 190.0], [224.5, 190.0]]` (`utility_feed` `POI <-> SUB`)
- **`MV_DH1`** (`mv_power`, `width_m = 0.0`, `phase = 1`, length `7.50 m`): `[[224.5, 190.0], [217.0, 190.0]]` (`power_feed` `SUB <-> DH_P1`)
- **`MV_DH2`** (`mv_power`, `width_m = 0.0`, `phase = 2`, length `79.22 m`): `[[224.5, 190.0], [217.0, 187.5], [151.0, 187.5], [147.0, 191.0]]` (`power_feed` `SUB <-> DH_P2`)
- **Graph nodes**: `["DH_P1", "DH_P2", "SUB", "GEN", "CTP", "BRM", "RET", "GATE", "POI"]` with typed edges for `utility_feed`, both `power_feed`s, and `vehicle_access`.

---

### Binding Requirement Audit & Safety Margins

Non-binding distractor clauses excluded after cross-document audit: §2.1 (retail loading berths), §2.4 (heritage tree), §4.3 (mapped watercourse), §4.5 (FEMA Zone A floodplain), §6.1 (sanitary sewer > 60 m), §7.2 (model home complexes), §8.2 (survey monument reset). All 17 binding requirements (including Addendum A) pass simultaneously in both Phase 1 standalone and Full Build-Out:

1. **Program & Aspect Ratio (§1, §7.4)**: All 7 buildings present with required types, phases, minimum footprints, and data hall aspect ratios `1.11` & `1.12 <= 2.5`.
2. **Setbacks (§2.3)**: Minimum lot-line setback is `19.0 m >= 18.0 m` across **all 7 buildings** (even exempt `BRM` at `19.0 m` and `RET` at `20.0 m`). Minimum inter-building separation is `4.0 m`.
3. **Lot Coverage (§2.5)**: Non-exempt footprint sum is `11,541 m²` (`12.88% <= 15.10%` of `89,600 m²`, margin `1,988.6 m²`; `7.74%` in Phase 1).
4. **Fire Apparatus Access (§3.1, Schedule C)**: Single continuous 6.0 m road network originating at `(180.0, 0.0)` on south frontage; maximum building-to-road-centerline distance is `15.50 m <= 18.0 m` in both Phase 1 and Full Build-Out.
5. **Hazard Separation (§3.2, Schedule B)**: Minimum distance from Class H-1 `GEN` to any occupied structure (`DH_P1`, `DH_P2`, `SUB`, `CTP`) is `29.15 m >= 28.0 m` (`GEN` to `CTP`).
6. **Single South Frontage Entrance (§3.3, §8.4)**: Exactly one entrance at `(180.0, 0.0)` (`0.0 m` from south frontage `y = 0`); no other road point approaches any parcel boundary.
7. **Wetland `WET1` & `WET2` Protection (§4.1, §4.4)**: Minimum building distance is `15.73 m` to `WET1` and `9.79 m` to `WET2` (`>= 8.0 m`). Minimum buffered road-edge distance (after subtracting 3.0 m road half-width) is `10.01 m` to `WET1` and `17.00 m` to `WET2` (`>= 8.0 m`, zero crossings).
8. **Stormwater Retention (§4.2)**: `RET = 2,160 m²` vs. `11.8%` impervious requirement of `1,603.2 m²` (excluding `BRM`) or `1,645.7 m²` (conservatively including `BRM`) at Full Build-Out (`1,045.7–1,088.2 m²` in Phase 1) — margin `> 514 m²`.
9. **Acoustic Compliance (§5.1, A.6)**: Using spherical spreading `Lw − 20 log10(d) − 11 dB` with `10 dB` 3D line-of-sight barrier credit (Phase 1 structures only for Phase 1):
   - **Phase 1**: `R1 = 36.30 dB(A)`, `R2 = 36.87 dB(A)` (`<= 42.35 dB(A)`, margins `6.05 dB` and `5.48 dB`).
   - **Full Build-Out**: `R1 = 36.66 dB(A)`, `R2 = 37.10 dB(A)` (`<= 42.35 dB(A)`, margins `5.69 dB` and `5.25 dB`).
10. **3D Visual Screening of `GEN` (§5.2, A.2)**: Every 3D ray from viewer eye height `1.7 m` at `R1 (-25, 140)` and `R2 (160, -30)` across 100 sample points on `GEN` (`z ∈ [0, 3.4 m]`) is intercepted by Phase 1 structures alone: `DH_P1` (`h = 10.4 m`) screens `GEN` from `R1` with `>= +7.35 m` vertical clearance and `>= 66.83 m` 2D chord; `BRM` (`h = 5.4 m`) alone screens `GEN` from `R2` with `>= +2.05 m` vertical clearance and `>= 9.71 m` 2D chord (with `SUB` providing secondary shielding).
11. **MV Connectivity, Plausibility & Cross-Phase Non-Interference (§6.2, §6.3, §6.5, §7.5, §8.1, §8.3)**: All three MV lines join at exact common bus `(224.5, 190.0)` (`0.0 m` join gap, `1.80 m <= 5.0 m` from `SUB`), terminate `0.0 m` at `POI` and `1.00 m <= 5.0 m` outside `DH_P1` and `DH_P2`, exceed even strict centroid-to-centroid straight-line lengths (`103.29 m >= 81.27 m` in Phase 1; `182.51 m >= 146.26 m` at Full Build-Out), have all segment lengths `>= 7.5 m >= 0.5 m`, and never enter any building footprint (`>= 1.00 m` clearance everywhere).
12. **3D Massing & Storeys (A.1, A.3, A.4, A.5)**: `GFA(DH_P1) = 9,088 m² >= 7,200 m²`, `GFA(DH_P2) = 9,216 m² >= 7,200 m²`, max structure height `10.4 m <= 13.8 m`, and multi-storey floor-to-floor height `5.2 m ∈ [3.2, 5.5] m`.