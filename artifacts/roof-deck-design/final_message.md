The peer-review telemetry issue has been resolved: the identical, verified `submission.zip` (`36,496 bytes`, SHA-256 `b57617668001...`) is now present as a real file at **both** deliverable paths, and `inspect_deliverables` confirmed **`warning_count: 0`** across both locations:

- `/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip` (`exists: true`, `warnings: []`)
- `/filesystem/output/submission.zip` (`exists: true`, `warnings: []`)

Each archive contains at its root:
1. `deck_design.xlsx` (`Zones`, `DesignBasis`, `Drifts`, `CalcSummary`, `Diaphragm`, `BOM`)
2. `roof_deck_plan.dxf` (`S-DECK-ZONE`, `S-DECK-TEXT`, `S-FRAMING`, `S-OPENING`, `S-BRACED-FRAME`, `S-GRID`, in feet in project grid coordinates)
3. `constraint_register.xlsx` (`Register` sheet — 119 atomic, verbatim rows citing only active governing documents)
4. `design_basis.md` (complete engineering design basis narrative)

---

### Executive Engineering Summary (DC-2 Helena Data Centre — Building A)

- **Governing Document Control & Discrepancies Resolved:**
  - `EOR-DC-RD-01 Rev 2` (31 July 2026) governs over withdrawn `Rev 1` (`T-118`): unreduced `Lr = 20 psf` (`UFC 3-301-01` Table E-1 Item 51, `At = 18 sq ft <= 200 sq ft`), `20%` flat-roof snow in `w_seismic` (`pf = 43.66 psf > 30 psf`), 4-direction windward/leeward snow drifts, computed diaphragm classification (`Clause 9.3`), boundary/opening minimums `>= 36/7` and `>= 3` sidelaps/span (`Clause 10.4`), and AHJ thermal exclusion (`OBD-DC2-A` Sec 9).
  - `DC2-A-STR_Roof_Structure_Model_RevC.ifc` governs geometry over DXF/schedule discrepancies (`T-118` Note 3.1, `A-201` Note 5): `SCR-E` 8 in wall at `x = [215.667, 216.333] ft`, `y = [24.00, 144.00] ft`, `h = 7.0 ft`; `SCR-N` at `x = [18.00, 222.00] ft`, `y = [163.667, 164.333] ft`, `h = 6.0 ft`; 8 in thick `3 ft-6 in` parapet; `DC1-RTU-11` / `DC1-EF-3` excluded (adjacent Building B); framed openings `RO-1`, `RO-2`, `RO-3` remove `28` `6 ft x 6 ft` cells (leaving `1,172` decked cells = `42,192 sq ft`); continuous deck beneath open-top `MEP-PH-1`.
  - `SNOW-2026-014 Rev 0` (`pg = 63 psf` RC II basis at `4,880 ft`) and `USGS_ASCE7-22_RC-III_SiteClass-D` (`SDS = 0.44`, `SD1 = 0.24`, SDC D) govern over Canyon Ferry Dam CSV, Butte 2019 archive, and preliminary 2019 ASCE 7-16 map.
  - `OBD-DC2-A` Sec 5 (9-week lead-time cap) + `Deck_Stock_Availability_2026-07.xlsx` exclude `16 ga` (14-week mill order), retaining ex-stock `18 ga` (4 wk) and `22 ga` (2 wk).

- **Design Basis & Drifts:**
  - `PG_PSF = 63.0`, `CE = 0.90`, `CT = 1.0`, `IS = 1.10`, `PF_PSF = 43.66`, `GAMMA_PCF = 22.19`, `LR_PSF = 20.0`, `QH_PSF = 29.93`, `A_ZONE_FT = 12.8`, `SDS = 0.44`, `IE = 1.25`, `R = 3.25`, `W_SEISMIC_PSF = 26.73`, `FPX_KIP = 195.43`, `WIND_X_KIP = 118.0`, `WIND_Y_KIP = 152.0`, `DIAPHRAGM_CLASS = semi-rigid`.
  - Benchmark drifts: `MEP-PH-1 W` (`104.28 psf`, `60.00 -> 41.20 ft`), `SCR-N S` (`89.46 psf`, `163.67 -> 147.54 ft`), `PARAPET N` (`34.01 psf`, `179.33 -> 167.07 ft`), `RTU-1 E` (`98.17 psf`, `36.00 -> 53.70 ft`).

- **Optimized 3-Zone, 14-Rectangle Design (`$218,627.12` Installed Cost):**
  - **`Z1`** (`18 ga`, `36/9`, `SCREW-10`, `ns=4`, `7,344 sf`, 3 rects): governed by `S08` (shear `955.7 / 1039.5 plf`, `0.919`; gravity `160.94 / 177.0 psf`, `0.909`; uplift `101.2 / 125.96 psf`, `0.803`).
  - **`Z2`** (`18 ga`, `36/7`, `SCREW-10`, `ns=3`, `19,872 sf`, 7 rects): governed by `S02` (gravity `160.94 / 177.0 psf`, `0.909`; shear `616.6 / 742.7 plf`, `0.830`; uplift `74.2 / 99.37 psf`, `0.747`).
  - **`Z3`** (`22 ga`, `36/9`, `BP`, `ns=5`, `14,976 sf`, 4 rects): governed by `S04` (gravity `103.51 / 106.0 psf`, `0.976`; deflection `0.944`; shear `536.6 / 560.0 plf`, `0.958`; uplift `74.2 / 79.96 psf`, `0.928`).
  - **Diaphragm FE (`41 x 7` pure-shear panel model, strips in series, regularization share `<= 0.036% < 2%`):** max deflection `1.530 in <= 1.60 in` (`S08`, `semi-rigid`, ratio `1.052 <= 2.0`), max chord `31.66 kip <= 38.0 kip` (`S08`), max amplified collector `56.72 kip <= 58.0 kip` (`S10`).
  - **Installed Cost (`CP-RD-2026`):** `$165,971.52` deck (`27,216 sf` 18 ga + `14,976 sf` 22 ga) + `$32,515.60` fasteners/sidelaps (`18,888` HX-12 + `4,944` SCREW-10 + `4,160` BP) + `$20,140.00` indirects (`3` zones, `14` rects, `2` gages, `3` patterns) = **`$218,627.12`**.