The automated telemetry warning has been resolved: an identical, standalone (non-symlink) copy of the verified deliverable archive is now in place at both paths and validated with `inspect_deliverables` (`0` warnings):

- **`/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip`** (`42,842 bytes`, SHA-256 `a9da0daa488e0731436d0d9c04f0a2f64519a6c53dd88c8878fe2b1db18e3744`)
- **`/filesystem/output/submission.zip`** (`42,842 bytes`, SHA-256 `a9da0daa488e0731436d0d9c04f0a2f64519a6c53dd88c8878fe2b1db18e3744`)

---

### Package Contents (5 Top-Level Files, Zero Excel Formulas, Zero Warnings)

1. **`wire_schedule.csv`** (`10,376 bytes`) — All 32 circuits (`SE-1`, `F-01`–`F-10`, `B-01`–`B-21`) with all 27 required columns, exact 2023 NFPA 70 Table `250.122` copper EGCs, raceway sizes / duct IDs, Neher-McGrath / IEEE 835 corrected ampacities, and cumulative voltage drops.
2. **`E-621_wire_schedule.dxf`** (`33,298 bytes`) — Contract drawing sheet `E-621` with title block (`P-4210`), abbreviation legend, notes, and all 32 schedule rows rendered as `TEXT` entities matching `wire_schedule.csv`.
3. **`calc_book.xlsx`** (`9,177 bytes`) — Three sheets (`front_sheet`, `duct_assignment`, `cost_ledger`) containing stored numeric values only, verbatim clause references (`NSA-WR EDS-26 Rev 4 para 5.6`, `GEO-4210-T`, `M-501-C`, `UFC 3-501-01`, `UFC 3-520-01`, `Cascadia Wire Engineering Data 2026`), and full reconciliation to `$150,976.60`.
4. **`design_basis.md`** (`17,936 bytes`) — Opening structured `json` block plus complete engineering narrative covering codes of record (`2023 NFPA 70`, `2024 IBC`, adopted by `UFC 1-200-01`, most stringent governs per `G-001` `ORDER OF PRECEDENCE`), environmental parameters, voltage-drop allocation, service-entrance sizing (`2000 A` bus vs. `1600 A` main breaker), coupled Neher-McGrath duct-bank allocation (`DB-1` and `DB-2`), `1350-H19` aluminium / copper standardization, and cost ledger reconciliation.
5. **`constraint_register.xlsx`** (`15,414 bytes`) — 100 atomic, single-document, single-clause compliance rows covering all active governing requirement families with zero superseded documents cited as governing.

---

### Key Engineering & Cost Summary

| Metric | Value / Verification |
|---|---|
| **Codes of Record** | `2023 NFPA 70` & `2024 IBC`, adopted by `UFC 1-200-01` (Dec 2024); most stringent governs (`G-001` `ORDER OF PRECEDENCE`) |
| **Environmental Basis** | Outdoor dry-bulb `38 °C` (`NOAA USW00003145`), roof cable tray `41 °C` (`M-501-C` Note 2) + `1000 W/m²` solar, earth `20 °C`, soil `rho_e = 1.2 K·m/W` (`GEO-4210-T`, dry-out; `0.9 K·m/W` seasonal rejected), concrete `rho_c = 0.85 K·m/W`, `LF = 0.75` |
| **Duct-Bank Assignment** | `DB-1` (12 ducts, 3 reserved `D3, D7, D11` empty): `SE-1` = 6× `500 kcmil CU` (`4/0 CU` EGC) in `D1, D2, D5, D6, D9, D10` (`2088.7 A ≥ 2000 A`); `F-10` = 2× `500 kcmil AL` (`#1 CU` EGC) in `D4, D8` (`604.5 A ≥ 600 A`); max `dT_m = 31.09 K`. `DB-2`: `F-08` in `B1`, `F-09` in `B4`, max `dT_m = 1.54 K`. |
| **Roof Cable Tray (`CT-R1`)** | Single-layer sum OD = `12.206 in ≤ 16.20 in` (`90%` of `18 in`); `N = 18` CCCs (`k_t = 1.90`) |
| **Voltage Drop (from `TX-U1`, no LV XFMR reset)** | Feeder chains max `2.777%` (`SE-1 + F-10`) & `2.749%` (`SE-1 + F-02 + F-06 + F-07`), all `≤ 3.0%`; worst branch leg `2.347%` (`B-17`) `≤ 3.0%`; worst cumulative non-fire-pump load `4.928%` (`B-17`) `≤ 5.0%`; fire pump `F-03` = `2.713% ≤ 15.0%` (LRA) and `1.339% ≤ 5.0%` (FLA) |
| **Standardization & Raceway** | `4` distinct large trade sizes (`4/0, 300, 500, 600 kcmil`), `5` large `(size, material)` SKUs `≤ 5`; interior conduit & duct fill `≤ 14.54% ≪ 40%`; jam ratio `≥ 4.25` (outside `[2.8, 3.2]`) |
| **Installed Package Cost** | **`$150,976.60`** (`$97,196.12` material + `$53,780.48` labor; includes `-6%` campus quantity break of `-$5,973.78` on `40,888 ft ≥ 38,000 ft` gross conductors + `$9,671.70` terminations + `$47,715.60` interior RSC) |