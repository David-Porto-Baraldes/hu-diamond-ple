All three peer-review items have been resolved, synchronized across all deliverables, repackaged, and verified with `inspect_deliverables` (`0` warnings):

- **Deliverable archive:** `/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip` (`102,045 bytes`, `sha256_12: eb750ed813af`, CRC-verified, `8` root-level members, `0` warnings)
  1. `CT_SCHEDULE_CUP.dxf`, `CT_SCHEDULE_ANNEX.dxf`, `CT_SCHEDULE_LAB.dxf` — CAD cooling tower schedules and roof layouts in `M-401 Revision C` plan coordinates (`ft`) on layers `M-CTWR-SCHD`, `M-CTWR-PLAN`, and `G-TBLK` (Revision C).
  2. `CT_CALC_CUP.xlsx`, `CT_CALC_ANNEX.xlsx`, `CT_CALC_LAB.xlsx` — Five-sheet calculation workbooks (`DesignPoint`, `OffDesign` with `180` bins summing to `8,760.0 hr`, `WaterBalance`, `Energy`, `LifeCycleCost`).
  3. `constraint_register.csv` — `134` atomic rows citing active governing project documents exclusively (`0` superseded/cancelled/waived/out-of-scope authority citations) with exact submittal and workbook values.
  4. `design_basis.md` — Complete design basis memorandum with updated CUP `roof area` margin (`0.2924`), exact `GOVERNING CONSTRAINT` lines, and exact `CONFLICT 1/2/3` lines.

---

### 1. Peer-Review Fixes Applied & Verified

1. **Corrected `VD-01 Section 2` cell dimensions and operating weights in `constraint_register.csv`:**
   - `CR-044A` (`CTX-0600-S`): updated to `"10x20 ft; 23,400 lb; 94 dBA"` (matching `VD-01 Section 2` and `CT_SCHEDULE_CUP.dxf` / `CT_SCHEDULE_ANNEX.dxf`).
   - `CR-044B` (`CTX-0900-H`): updated to `"12x32 ft; 47,600 lb; 93 dBA"` (matching `VD-01 Section 2` and `CT_SCHEDULE_LAB.dxf`).

2. **Synchronized `constraint_register.csv` values with `CT_CALC_*.xlsx` workbooks:**
   - `CR-032` (`DC-02, Paragraph 6.3`): updated to `"CUP 909.6; ANNEX 940.4; LAB 1,205.1 tons"` (matching `CT_CALC_LAB.xlsx` `DesignPoint!B13 = 1,205.11` tons).
   - `CR-081` (`PW-LTR-014, Paragraph 2`): updated to `"CUP 49,072<=58k; ANNEX 52,844<=62k; LAB 73,683<=80k gal"` (matching `CT_CALC_LAB.xlsx` `WaterBalance!B7 = 73,682.9` gal).
   - `CR-083` (`PW-LTR-014, Paragraph 3`): updated to `"CUP 11,853<=14.5k; ANNEX 13,181<=15.8k; LAB 18,996<=20.8k gal"` (matching `CT_CALC_CUP.xlsx` `WaterBalance!B11 = 11,853.3` gal and `CT_CALC_LAB.xlsx` `WaterBalance!B11 = 18,995.5` gal).

3. **Hardened `CT_SCHEDULE_CUP.dxf` (`M-CTWR-PLAN`) cell placement off the `S-401` framing seam:**
   - Shifted `CUP` `CT-3` to `X ∈ [48.0, 58.0], Y ∈ [20.0, 40.0]` (`2.0 ft` strictly clear east of the `X = 46.0` `CUP-S1`/`CUP-S2` seam) and `CT-4` to `X ∈ [64.0, 74.0], Y ∈ [20.0, 40.0]` (`8.0 ft >= 6.0 ft` east clearance to `X = 82.0`, `35.44 ft >= 25.0 ft` OAI separation).
   - Verified every installed cell across all three plants (`CUP`, `ANNEX`, `LAB`) now lies strictly interior (`>= 2.0 ft` clear of every `S-401 Revision C` framing zone seam, `>= 6.0 ft` air-inlet clearances on every face, and `>= 35.44 ft` from every `M-401 Revision C` outdoor air intake).
   - Synchronized `CR-060` (`CUP 35.4; ANNEX 37.4; LAB 46.3 ft`) and `design_basis.md` (CUP non-governing `roof area` relative margin updated to `0.2924`).

---

### 2. Governing Constraints, Conflicts & Final Plant Summary (`SATURATED-EXIT`)

```text
GOVERNING CONSTRAINT CUP: electrical capacity (relative margin 0.0245)
GOVERNING CONSTRAINT ANNEX: water allocation (relative margin 0.0017)
GOVERNING CONSTRAINT LAB: electrical capacity (relative margin 0.0114)

CONFLICT 1: ADOPTED UFC 3-410-01 Section 2-4.2.4 | SET ASIDE GSA PBS-P100 Section 5.3.1
CONFLICT 2: ADOPTED UFM 3-230-13 5 February 2026 | SET ASIDE UFC 3-230-13 1 March 2023
CONFLICT 3: ADOPTED M-401 Revision C | SET ASIDE M-401 Revision B
```

| Plant | Selection | Design Flow (gpm) | Achieved / Sched Design CWS (°F) | Reset `CWSMIN` / `CWSOFFSET` (°F) | `COC` (Max) | Redundancy Cap / Req (tons @ 81 °F) | Peak kW / MCC Spare (kW) | Annual MU / Alloc (kgal/yr) | Peak-Day MU / BD (gal) | Basic LCC ($) | Proposed LCC ($) | **Net Savings ($)** |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **CUP** | `4 × CTX-0600-S` (`SS-304`, `DE-2`) | 1,800 | 85.36 / 86.0 | 65.5 / 11.5 | 4.13 (4.142) | 909.6 / 820 | 515.07 / 528.00 | 9,571.8 / 10,300 | 49,072 / 11,853 | 5,891,317 | 5,646,413 | **$244,904** |
| **ANNEX** | `4 × CTX-0600-S` (`SS-304`, `DE-2`) | 1,800 | 85.69 / 86.5 | 79.4 / 11.6 | 4.00 (4.001) | 940.4 / 880 | 571.10 / 590.00 | 12,579.0 / 12,600 | 52,844 / 13,181 | 7,900,808 | 7,639,571 | **$261,237** |
| **LAB** | `3 × CTX-0900-H` (`SS-304`, `DE-2`) | 2,025 | 85.99 / 87.0 | 57.5 / 8.7 | 3.87 (3.879) | 1,205.1 / 1,070 | 633.86 / 641.14 | 16,944.0 / 17,400 | 73,683 / 18,996 | 8,064,176 | 7,774,829 | **$289,346** |