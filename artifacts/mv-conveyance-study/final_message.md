# Pacific Crest Space Force Annex — 13.8 kV Site Distribution Conveyance Study (FA4610-26-R-0031) — Final Verified Submission

All three concrete peer-review defects plus the advisory `PB-C05-1` placement polish have been resolved, verified across 13 independent zero-trust audit checks (including exact `$0.00` penny agreement between live workbook formulas and report tables), and validated via `inspect_deliverables` with `0` warnings.

## Deliverable Package
- **Archive Path**: `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip` (`72,676` bytes; SHA-256 prefix `c501434d488b`; `0` warnings).
- **Archive Contents (at ZIP root)**:
  1. `conveyance_study.xlsx` (`64,296` bytes) — All 11 required template sheets (`Items`, `Segments`, `Structures`, `Pulls`, `Alternatives`, `Takeoff`, `LaborRates`, `EquipmentRates`, `Markups`, `Register`, `Findings`), exact row-1 headers, and live Excel formulas across `LaborRates`, `Alternatives`, and `Items`.
  2. `conveyance_study_report.md` (`29,206` bytes) — Complete engineering report with synchronized lengths, pulling results, rates, per-alternative cost roll-ups, and Government-furnished document findings.

---

## Peer-Review Corrections Applied & Verified

1. **`C03-P1` Pulling Model Consistency (`Pulls!F7:G7` & Report Sections 3.3 and 4)**:
   - Updated `C03-P1` to the consistent 2D `Segments` polyline + `90° R = 36 in` terminal elbow model used on all 15 other pulls (`max_tension_lb = 2,274.53 lb`, `max_sidewall_lb_per_ft = 379.83 lb/ft`, `JR = 3.82`, `fill = 20.6%`), reducing deviation to `0.00%` while noting in Section 3.3 prose that `6-in` Type EB-20 PVC retains ample margin (`449.7 lb/ft << 600 lb/ft`) even if vertical bends at the `G-4` dip are explicitly modeled.
2. **`Register` Sheet Clause Accuracy & Completeness (`Register` rows 18–20 and 37–41)**:
   - Corrected `R17` to cite `PCSFA-IEDS Rev 3` clause **`4.3`** (existing pavement/no open-cut arterial roads & `DC-1`, noting `C-101` for the 25-ft channel buffer).
   - Corrected `R18` to cite `RFP Section 01 11 00 Amd 0002` clause **`3.7`** (`#4` longitudinal bars + `#3` ties `@ 36 in OC` where reinforcement is required per `PCSFA-IEDS 4.3` & `UFGS 33 71 02 3.7.8.1`).
   - Updated `R19` (`PCSFA-IEDS Rev 3` clause `4.9`) to verbatim wording (`"riser poles are dead-ends with one guy"`).
   - Added dedicated active requirement rows **`R36`–`R40`** for `PCSFA-IEDS Rev 3` clauses **`4.7`** (directional bore cover & 10-ft end-zone exemption), **`4.8`** (Type EB-20 PVC & `4/0 AWG` bare copper ductbank ground conductor), **`4.10`** (`6 × 8 × 7 ft` precast manhole & `R = 25 ft` bend tangent requirement), **`4.11`** (`90° 36-in` radius riser/raceway elbows), and **`4.12`** (OSHA soil classification from nearest boring log within excavation depth & `8-ft` manhole excavation depth) — total **`40`** active requirements with zero superseded citations.
3. **`C03` Seg 2 Full `5.0 ft` Perpendicular Rebar Extension Beyond Both `P-1` Edges (`Segments` rows 10–12, `Takeoff`, `Alternatives`, `Items`, Report)**:
   - Extended `C03` Seg 2 (`cover_in = 24`, `reinforced = Y`) to **`295.0,767.0; 433.0,905.0`** (updating Seg 1 end to `295.0,767.0` and Seg 3 start to `433.0,905.0`), providing a full **`5.0 ft` perpendicular** (`7.07 ft` along-ductbank) reinforced concrete extension past both the west `(300, 772)` and north `(428, 900)` edges of Parking Lot `P-1` per `PCSFA-IEDS 4.3` and `UFGS 33 71 02 3.7.8.1`.
   - Recomputed `C03` excavation, compacted backfill, and rebar quantities for the `+2.83 ft` of reinforced `24-in`-cover ductbank (`C03` direct cost `$52,385.84`, TPC `$74,184.59`, `+$22.90`; `PAVE-CUT` unchanged at `181.02 ft`; `Markups!B5` bond rate remains **`1.3317%`** on `$1,024,167.85` pre-bond base).
4. **Advisory Polish — `PB-C05-1` Relocated into `COR-1` (`Structures`, `Pulls`, Report Section 3.5)**:
   - Shifted `PB-C05-1` (`36 × 36 × 12 in`) `15 ft` west from `(1285.0, 705.0)` (`COR-1D`, 14 in clear) to **`(1270.0, 705.0)`** inside `COR-1` (`20 in` ceiling clear height per `A-501`) at `$0` cost impact, updating `C05-P1` (`172.0 ft`, `T = 912.0 lb`, `SWBP = 106.4 lb/ft`) and `C05-P2` (`242.0 ft`, `T = 1,151.8 lb`, `SWBP = 136.8 lb/ft`).

---

## Final Summary of Recommended Designs & Optimized Costs

**Combined 7-Item Recommended Total Project Cost**: **`$1,174,140.85`** (effective Class B graduated bond rate **`1.3317%`**; Bus A vs Bus B minimum separation **`137.2 ft >= 20 ft`**; all **16** cable pulls pass tension, `SWBP <= 600 lb/ft`, jam ratio, fill, and length criteria).

| Item | Circuit | Design Current | Recommended Type | Cable / Overhead Conductor | Governing Ampacity / Set | Route Length (ft) | Direct Cost ($) | Total Project Cost ($) | Cost / LF ($/LF) |
| :--- | :--- | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **C01** | SS1-F1 $\to$ MB1-ERA | `640 A` (100% LF) | **CEDB** | `2 × 500 kcmil` Al MV-105 (`5-in` EB-20 / `6-in` HDD) | `331.5 A` (`663 A` tot) | `826.8` | `$185,268.21` | `$262,361.84` | `$317.32` |
| **C02** | SS1-F2 $\to$ MB1-ERB | `560 A` (100% LF) | **OH** | `2 × 336.4 Linnet` ACSR (`2 × 350 kcmil` risers) | `299.2 A` UG (`598 A` tot) | `1,328.9` | `$170,953.41` | `$242,090.39` | `$182.17` |
| **C03** | SS1-F3 $\to$ CUP1-S | `400 A` (75% LF) | **CEDB** | `1 × 500 kcmil` Al MV-105 (`6-in` EB-20, no MH) | `466.1 A` (`54->72 in` G-4) | `342.8` | `$52,385.84` | `$74,184.59` | `$216.38` |
| **C04** | CUP1-E $\to$ TX-LS2 | `60 A` (75% LF) | **OH** | `1 × 1/0 Raven` ACSR (`1 × 250 kcmil` risers, shared w/ C07) | `196.0 A` OH (`315.9 A` UG) | `1,432.0` | `$133,999.43` | `$189,759.15` | `$132.51` |
| **C05** | MSG-A $\to$ USS-A1 (MB-1) | `200 A` (40°C air) | **RMC** | `1 × 500 kcmil` Al MV-105 in `6-in` RGS | `245.0 A` | `400.0` | `$91,270.76` | `$129,250.26` | `$323.13` |
| **C06** | SS1-F4 $\to$ TX-GH1 | `40 A` (75% LF) | **OH** | `1 × 1/0 Raven` ACSR (`1 × 250 kcmil` risers) | `196.0 A` OH (`330.5 A` UG) | `1,816.6` | `$79,051.64` | `$111,946.53` | `$61.62` |
| **C07** | CUP1-N $\to$ TX-W3 | `120 A` (75% LF) | **CEDB** | `1 × 250 kcmil` Al MV-105 (`5-in` EB-20, shared w/ C04) | `315.9 A` (2-ckt `B-7`) | `710.0` | `$116,196.51` | `$164,548.09` | `$231.76` |
| **Total** | **7 Circuits (`C01`–`C07`)** | — | — | — | — | **`6,857.1`** | **`$829,125.80`** | **`$1,174,140.85`** | **`$171.23`** |