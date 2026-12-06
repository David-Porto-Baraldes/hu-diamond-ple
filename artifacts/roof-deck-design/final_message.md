All eight peer-review findings in `constraint_register.xlsx` and `design_basis.md` have been corrected verbatim against the primary project documents, re-verified end-to-end, and repackaged into:

* **`/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip`** (`39,300 bytes`, SHA-256 prefix `7477aeae1da2`, CRC-verified, **0 warnings** via `inspect_deliverables`):
  1. `deck_design.xlsx` (`9,826 bytes`) — 6 sheets (`Zones`, `DesignBasis`, `Drifts`, `CalcSummary`, `Diaphragm`, `BOM`), unchanged verified optimal design (`$217,576.36`)
  2. `roof_deck_plan.dxf` (`58,039 bytes`) — 14 closed `LWPOLYLINE` zone rectangles on `S-DECK-ZONE`, 3 centered `TEXT` labels (`Z1`–`Z3`) on `S-DECK-TEXT`, framing on `S-FRAMING`, 3 openings on `S-OPENING`, plus grids, IFC obstructions, and legend
  3. `constraint_register.xlsx` (`12,589 bytes`) — Sheet `Register` expanded and audited to **122 governing rows** ($\le 150$ limit, $\le 8$ numbers per row across `clause + value + applies_to`, $\le 3$ clauses and 1 active document per row, 0 superseded references)
  4. `design_basis.md` (`22,115 bytes`) — Fully corrected engineering narrative aligned verbatim with all active project documents and calculations

---

### Summary of Peer-Review Corrections Applied

1. **`constraint_register.xlsx` — `OBD-DC2-A Rev A` Geometry Clause**: Corrected building dimensions (`240 ft by 180 ft plan, 32 ft roof height, 3 ft-6 in parapet`) from `Section 1` to **`Section 3`** (and `Section 3.4` for joist/deck framing).
2. **`constraint_register.xlsx` — `OBD-DC2-A Rev A` Section 9 Thermal Exclusion**: Replaced misattributed `Ct = 1.0` with verbatim AHJ exclusion (`Thermal effects excluded; self-straining thermal forces not combined with gravity, snow, wind, or seismic`), and added **`EOR-DC-RD-01 Rev 2`, `Clause 1.5`** registering the same exclusion.
3. **`constraint_register.xlsx` — `EOR-DC-RD-01 Rev 2` Dead Loads**: Corrected `4.5 psf` and `6.0 psf` citations from `Clause 3.1` to **`Section 3`**, added `Section 3` (`10.5 psf total collateral dead load excluding deck self weight`), and added **`Clause 3.1`** (exclusion of curb-mounted rooftop equipment weight from uniform deck dead load).
4. **`constraint_register.xlsx` — `EOR-DC-RD-01 Rev 2` Clause 7.1**: Replaced unstated `Cd = 3.25` with verbatim **`R = 3.25, Omega_0 = 2.0, rho = 1.0`**.
5. **`constraint_register.xlsx` — `LAT-2026-003 Rev 1` Section 5 & Clause 5.1**: Changed `Table 5-1` to **`Section 5`** with verbatim `Cs = 0.1692` (removing unprinted derived bounds `0.110`/`0.220`), and added **`Clause 5.1`** with verbatim `Fpx = Cs wpx bounded by 0.2 SDS Ie wpx and 0.4 SDS Ie wpx`.
6. **`constraint_register.xlsx` — `UFC 3-301-01` & Minor Verbatim Cleanups**:
   * Updated `Para 2-4.2 (1604.3.1)` to `Most restrictive of IBC Table 1604.3 or UFC Table 2-1` (removed misattributed `L/240`).
   * Updated `Para 2-4.5 (1608.2.3)` to `Ground snow load case study on Risk Category II basis` (removed `50-year MRI`).
   * Corrected `EOR-DC-RD-01 Rev 2 Clause 6.1` from `Kh = 1.04` to **`Kz = 1.04`**, `Clause 9.1` to verbatim **`span / 240; bare deck <= 0.75 in`** (removing derived `0.30 in`), and `NORDECK B-36` BP prohibition to **`Clause 5.8, Clause 6.4, Table 6-2`**.
7. **`constraint_register.xlsx` — Complete Coverage of Governing Documents & Clauses**: Added missing governing rows for:
   * **`T-118 Document Transmittal`**: Clauses `1`, `3.1`, `3.2`, `3.3` (current revision precedence, `DC2-A-STR Rev C` geometry of record, `A-201 Rev C` relocated `SCR-N`, criteria withdrawal).
   * **`EOR-DC-RD-01 Rev 2`**: `Clause 1.5`, `Clause 2.2`, `Clause 8.1` (`LRFD: 1.0E (rho = 1.0) and 1.0W (in plane)`), `Clause 10.1` (`Omega_b = 1.67`), `Clause 10.2` (`6 ft` module), `Clause 10.6` (`>= 3 spans`).
   * **`LAT-2026-003 Rev 1`**: `Clause 4.2` (50%/50% windward/leeward wind entry), `Clause 5.3` (uniform seismic tributary area distribution), `Clause 7.2` (openings modelled as holes in shear field).
   * **`NORDECK B-36 (2026 Edition)`**: `Clause 3.1` (`M = w L^2 / 10; Fb = 40 / 1.67 = 23.95 ksi`), `Clause 6.1, Clause 6.2` (`HX-12 d_head = 0.216 in; Pnov = 0.85 d_head t Fu`), `Clause 6.4, Table 6-2` (`SCREW-10 Qs = 310 lb; BP Qs = 95 lb`).
   * **Governing Drawings & Schedules**: `S-101 Rev 3` (26K9 joists, 3-span Type B deck, `L5x3-1/2x5/16` edge angle, `RO-1`/`RO-2`/`RO-3`), `S-501 Rev 2` (`1-1/2 in` min bearing, `L4x4x3/8` opening header angles, no deck within opening), `A-201 Rev C` (`3'-6"` parapet, `MEP-PH-1` `12'-0"` open-top with continuous deck beneath, relocated `SCR-N` `6'-0"` & `SCR-E` `7'-0"`), and `Joist_and_Joist_Girder_Schedule.xlsx` Sheet `JoistGirders` (`36G 5N 15.0K`).
8. **`design_basis.md` — Factual & Numerical Fixes**:
   * **Section 1**: Corrected joist girder designation from `36G5N12K` to **`36G 5N 15.0K`**.
   * **Section 2**: Corrected drawing governance table to accurately identify **`S-101 Rev 3`, `S-501 Rev 2`, `A-201 Rev C`, `M-401 Rev C`, and `DC2-A-STR Rev C`** as the coordinated current revisions superseding archived **`A-201 Rev B`** (old `SCR-N`/`SCR-E` locations); corrected `OBD-DC2-A` Risk Category III citation to **`Sec. 1 Table 1 & Sec. 3`**; corrected excluded `DC-1 Building B` tags to **`DC1-RTU-11`** and **`DC1-EF-3`**.
   * **Section 3.1**: Corrected three-span continuous snow deflections (`NORDECK Cl. 3.3`, $\Delta = 0.0069\, w L^4 / (E I_x)$) to **`0.272 in`** (18 ga at $w_s = 147.94\text{ psf}$, $I_x = 0.285\text{ in}^4/\text{ft}$) and **`0.283 in`** (22 ga at $w_s = 91.41\text{ psf}$, $I_x = 0.169\text{ in}^4/\text{ft}$), both compliant with $\le L/240 = 0.30\text{ in}$.
   * **Section 3.2**: Corrected $C_e = 0.90$ description to **`Terrain Category C, partially exposed roof`** per `EOR-DC-RD-01 Rev 2 Clause 5.1`.

---

### Final Design & Cost Summary (100% Hard-Constraint Compliant, All 10 Scenarios `S01`–`S10`)

* **Design Basis**: $p_g = 63\text{ psf}$, $p_f = 43.66\text{ psf}$, $\gamma = 22.19\text{ pcf}$, $L_r = 20\text{ psf}$, $q_h = 29.93\text{ psf}$, $a = 12.8\text{ ft}$, $S_{DS} = 0.44$, $I_e = 1.25$, $R = 3.25$, $W_{\text{seismic}} = 26.73\text{ psf}$, $F_{px} = 195.43\text{ kip}$, `WIND_X = 118.0 kip`, `WIND_Y = 152.0 kip`, diaphragm classification = **`semi-rigid`**.
* **Zones (3 zones, 14 rectangles, 2 gages `{18, 22}`, 3 patterns, 42,192 sf net decked area)**:
  * **`Z1`** (`18 ga, 36/9 HX-12, SCREW-10, ns=4`, 2 rects, `8,640 sf`): gov. `S08` (`977.2 / 1,039.5 plf`, DCR `0.940`); Zone 3 uplift `101.20 / 125.96 psf`.
  * **`Z2`** (`22 ga, 36/9 HX-12, BP, ns=4`, 4 rects, `15,768 sf`): gov. `S04` (`103.51 / 106.00 psf`, DCR `0.976`); shear `500.3 / 521.5 plf`; Zone 2 uplift `74.22 / 79.96 psf`.
  * **`Z3`** (`18 ga, 36/7 HX-12, SCREW-10, ns=3`, 8 rects, `17,784 sf`): gov. `S02` (`160.94 / 176.87 psf`, DCR `0.910`); shear `646.8 / 742.7 plf`; uplift `74.22 / 99.37 psf`.
* **Lateral FEA Peak Demands**: `S08` max deflection `1.417 in <= 1.60 in`; `S08` chord force `30.78 kip <= 38.0 kip`; `S10` ($\Omega_0 = 2.0$) amplified collector `56.98 kip <= 58.0 kip`; regularization $< 0.04\% \ll 2\%$.
* **Total Installed Cost**: **`$217,576.36`** (`$197,436.36` direct [`26,424 sf` 18 ga, `15,768 sf` 22 ga, `19,120` HX-12, `4,884` SCREW-10, `3,504` BP] + `$20,140.00` indirect).