### Final Deliverable Summary — Data Hall `ec_0205_d100` Electrical Device Takeoff & Priced BOM

#### 1. Packaged Deliverable & Validation
- **Path:** `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip` (`15,448` bytes; `inspect_deliverables` verified: `0` warnings, `5` files at zip root):
  1. `takeoff.csv` (`1,010` bytes) — 17 legend type marks (`R1`–`R8`, `J1`, `P1`, `F1`–`F6`, `D1`), total **242** scheduled devices.
  2. `locations.csv` (`3,523` bytes) — aggregated by `(sheet, type_mark, grid_bay, condition)`, summing to **242** devices across **32** active `(type_mark, condition)` pairs.
  3. `bom.csv` (`9,558` bytes) — Attribution rows per `(type_mark, condition)` pair plus `(PURCHASE)` / `(STOCK)` rows for all **17** catalogue items used.
  4. `register.csv` (`7,025` bytes) — all **23** criteria clauses (`E-01` through `E-22`, including `E-04b`) from `criteria/takeoff_criteria_manual.md`, citing only active governing documents.
  5. `basis.md` (`23,857` bytes) — complete Basis of Estimate documenting conventions `C1`–`C9`, sheet sources, governing Rev 2 + `ADD-02`, match-line exclusions, unresolved symbols, condition split, permitted assemblies, mounting heights, while-in-use hood omission, spare-stock/carton rounding, and basket total.

---

#### 2. Governing Issue, Keyed-Note Censuses & Cross-Document Findings
- **Governing Issue (`E-01`, `E-02`):** All drawings are Rev 2 (`2026-07-27`). Addendum `ADD-02` (`2026-08-07`) postdates Rev 2 and governs Bay `A1` on `E-201`: **−4 `R1`** along Grid 1/A (`DRY-MASONRY`) replaced by **+2 `R2`** at the 1st and 2nd southernmost deleted positions (`DRY-MASONRY`).
- **Match-Line Exclusion (`C1`, `E-05`):** **9** gray half-tone match-line reference symbols excluded to prevent double-counting (`E-201`: 3 `J1` + 4 `R1`; `E-202`: 2 `J1`).
- **Enlarged-Plan Cross-Reference (`C2`, `E-06`):** Callout zones `1/E-231` (Entry Vestibule), `2/E-232` (PDU 2/7), and `3/E-233` (PDU 6/7) are drawn empty on parent quadrants `E-201`/`E-202` and counted exclusively on `E-231`, `E-232`, and `E-233`.
- **Unresolved Symbols (`C3`, `E-04`, `E-04b`):** **2** diamond-in-square symbols not present in `E-001` are carried at quantity `0` and logged in `basis.md`:
  - `E-232` (Detail 2/E-232, PDU 2/7, Bay `A4`)
  - `E-233` (Detail 3/E-233, PDU 6/7, Bay `C4`)
- **Keyed-Note Censuses (`C4`, `E-07`):**
  - `E-201`–`E-204` Note 1 (`R5` GFCI at CRAH units): `26` perimeter/hall CRAH units (`A-601`/`M-101`) distributed by quadrant (`E-201`: 16, `E-202`: 6, `E-203`: 2, `E-204`: 2) + `6` drawn on plans (`E-201`: 4, `E-202`: 2) = **32 `R5`**.
  - `E-211` Note 1 (`D1` duct smoke detectors): `25` CRAH units with airflow `> 2,000 CFM` on `E-211` + `2` drawn on enlarged plans (`E-231`: 1, `E-232`: 1) = **27 `D1`**.
  - `E-211` Note 2 (`F5` underfloor photo smoke detectors): `25` underfloor bay/equipment locations on `E-211` + `5` drawn (`E-232`: 2, `E-233`: 3) = **30 `F5`**.
- **While-in-Use Hood Omission (`E-13`, `spec/26_20_00` §2.5):** `product_data/device_catalogue_2026.md` carries no weatherproof while-in-use cover. Required for the `8` `DAMP`-condition receptacles (`3 R1`, `1 R3`, `4 R5`), stated explicitly in `basis.md` with no invented BOM line.

---

#### 3. Exact Device Takeoff (`takeoff.csv`)

| Type Mark | Description | Qty | Type Mark | Description | Qty |
|---|---|---:|---|---|---:|
| `R1` | RECEPTACLE, DUPLEX, 20A 125V, NEMA 5-20R | **51** | `P1` | BOX, PULL, 300 X 300 X 150 MM, SURFACE | **7** |
| `R2` | RECEPTACLE, QUADRUPLEX, 20A 125V, NEMA 5-20R | **8** | `F1` | NOTIFICATION APPLIANCE, STROBE, WALL | **12** |
| `R3` | RECEPTACLE, SIMPLEX, 20A 125V, NEMA 5-20R | **8** | `F2` | NOTIFICATION APPLIANCE, HORN/STROBE, WALL | **4** |
| `R4` | RECEPTACLE, DUPLEX, ISOLATED GROUND, 20A 125V | **6** | `F3` | MANUAL FIRE ALARM PULL STATION | **3** |
| `R5` | RECEPTACLE, DUPLEX, GFCI, 20A 125V | **32** | `F4` | SMOKE DETECTOR, PHOTOELECTRIC, CEILING | **6** |
| `R6` | RECEPTACLE, DUPLEX, EMERGENCY, 20A 125V (RED) | **4** | `F5` | SMOKE DETECTOR, PHOTOELECTRIC, UNDERFLOOR | **30** |
| `R7` | RECEPTACLE, FLOOR BOX, DUPLEX, 20A 125V | **6** | `F6` | HEAT DETECTOR, FIXED TEMPERATURE, CEILING | **0** |
| `R8` | RECEPTACLE, TWIST-LOCK, 30A 250V, NEMA L6-30R | **0** | `D1` | DUCT SMOKE DETECTOR, PHOTOELECTRIC | **27** |
| `J1` | BOX, JUNCTION, 100 X 100 MM, BLANK COVER | **38** | **TOTAL** | **All 17 Scheduled Type Marks** | **242** |

---

#### 4. Condition Split (`locations.csv` & `basis.md`)
Determined strictly by `E-002` precedence (`EMERGENCY`, `IG`, `CEILING`, `ACCESS-FLOOR`) → `A-102` `DAMP` hatched zones (Entry Vestibule, `CRAH-01` east condensate apron, and `CRAH-02`–`CRAH-04` aprons) → nearest `A-102` wall centreline (`>= 0.161 m` clearance margin on every non-`DAMP` device, zero ties) / keyed-note wall rules:

| Condition | Devices | Type-Mark Breakdown |
|---|---:|---|
| `DRY-STUD` | **72** | `R1` (21), `R2` (5), `R3` (4), `R5` (27), `J1` (10), `P1` (3), `F2` (1), `F3` (1) |
| `DRY-MASONRY` | **48** | `R1` (19), `R2` (2), `J1` (18), `F1` (8), `F3` (1) |
| `ACCESS-FLOOR` | **36** | `R7` (6), `F5` (30) |
| `CEILING` | **33** | `F4` (6), `D1` (27) |
| `RATED-2HR` | **29** | `R1` (8), `R2` (1), `R3` (3), `R5` (1), `J1` (8), `P1` (1), `F1` (4), `F2` (2), `F3` (1) |
| `DAMP` | **14** | `R1` (3), `R3` (1), `R5` (4), `J1` (2), `P1` (3), `F2` (1) *(includes `E-201` `P1` on `CRAH-01` east `DAMP` apron)* |
| `IG` | **6** | `R4` (6) |
| `EMERGENCY` | **4** | `R6` (4) |
| **TOTAL** | **242** | **32 active `(type_mark, condition)` pairs** |

---

#### 5. Certified Minimum-Cost Priced BOM & Procurement Totals (`bom.csv`)
All 17 catalogue items select the minimum-cost specification-compliant assembly per condition (e.g., `BOX-4SQ-15` over `BOX-4SQ-21` where 21 cu in suffices; `BOX-MAS-4KO` with no ring on `DRY-MASONRY`; `ACC-FIRESTOP-PAD` on all `29` `RATED-2HR` boxes; `DEV-GFCI-20` on all `8` `DAMP` receptacles; `ACC-IG-CONDUCTOR` + `DEV-IG-20` on `6` `IG` receptacles). Every item's required quantity falls in **Band 2** of `price_list_2026Q2.md`, and purchase quantities enforce `ceil(ceil(1.05 * Q_req) / carton) * carton` (`OPR.md` 5% spare + full-carton packaging):

- **Certified Minimum Basket Total (Attribution — Work Required):** **`$17,986.78`**
- **Total Purchase Value (`(PURCHASE)` / `(STOCK)` rows incl. ≥5% spare & full cartons):** **`$21,166.05`**
- **All Constraints Verified:** 100% reconciliation across `takeoff.csv`, `locations.csv`, `bom.csv`, `register.csv`, and `basis.md`; zero `NaN`/formula/schema errors; all 23 criteria clauses satisfied.