The delegated seismic lateral load path design, analysis, calculations, constraint register, and CAD drawings for **Building B** at the Continental Divide Data Center have been completed and packaged (with no enclosing folder) to:

- **`/filesystem/final_batch4__structural_task6_seismic_diaphragm_shear__blind/output/submission.zip`** (`59,227 bytes`, validated with `0` warnings)
  - `design_record.json` — machine-readable design specification, resolved conflicts, as-built wall piers/spandrels, and reported analysis quantities
  - `diaphragm_plan.dxf` — E-W and N-S roof diaphragm & shear wall plan views in feet across all 7 required layers (`DIAPHRAGM_SHEAR`, `WALL_FORCE`, `CHORD`, `COLLECTOR`, `DECK_ZONE`, `GRID`, `TITLE`), with revision block and LRFD statement
  - `seismic_calculations.xlsx` — complete calculation package across all 6 sheets (`WEIGHTS`, `BASE_SHEAR`, `DIAPHRAGM_FORCES`, `WALL_FORCES`, `PARAPET_ANCHORAGE`, `CHORD_FORCES`, 332 live Excel formulas, 0 errors)
  - `constraint_register.xlsx` — 121 atomic requirements citing active/governing project and published code sources only (0 superseded/other-building/other-load-case rows)
  - `design_basis.md` — full engineering design basis narrative

---

### 1. Governing Seismic Basis & Selected System (LRFD)

- **Governing Codes**: 2024 IBC, **ASCE/SEI 7-22**, ACI 318-19, AISC 360-22, AISI S310-20, UFC 3-301-01 (2023 Change 6), 29 CFR 1926.704.
- **Design Format**: **LRFD (Strength Design)** consistently applied across all components (`BDS-2026-DT Rev 6` seismic $\phi = 0.60$, `RPC-CAT-2026 Rev 3` seismic $\phi = 0.75$, `AISC 360-22` $\phi = 0.90$, `ACI 318-19` $\phi = 0.60$). LRFD provides 5%–7% higher usable strength than ASD relative to $0.7E$, directly lowering installed scope cost.
- **Seismic Parameters**: Risk Category **III** ($I_e = 1.25$, 911 emergency communications tenant per `OBD-CDDC-B` Sec 1.4 / `SDC-02` Sec 2); **Site Class D** ($V_{s,100} = 905\text{ ft/s}$ per `GEO-2026-071` Sec 4); $S_{DS} = 0.44$, $S_{D1} = 0.24$, $T_L = 6.0\text{ s}$, **SDC D** (governed by $S_{D1} = 0.24 \ge 0.20$ per ASCE 7-22 Table 11.6-2).
- **Selected SFRS**: **Intermediate Precast Shear Walls (`intermediate_precast`)** — ASCE/SEI 7-22 Table 12.2-1 Row A.6 / UFC 3-301-01 Table 3-1 Row A.6:
  - $R = 4.0$, $C_d = 4.0$, tabulated $\Omega_0 = 2.5$ reduced by $0.5$ to **$\Omega_{0,\text{collector}} = 2.0$** per Table 12.2-1 Footnote b and `SDC-02` Sec 4.
  - Permitted in SDC D up to $h_n = 40\text{ ft}$ (Building B structural height $h_n = 28.0\text{ ft} \le 40\text{ ft}$).
  - Approximate period $T_a = 0.020 \times 28.0^{0.75} = 0.2435\text{ s}$; $C_s = 0.44 / (4.0 / 1.25) = \mathbf{0.1375}$.
  - Effective seismic weight: $W_{\text{base}} = \mathbf{2,270.50\text{ kips}}$ ($V_{\text{base}} = \mathbf{312.19\text{ kips}}$); $W_{\text{future}} = 2,286.50\text{ kips}$ ($V_{\text{future}} = 314.39\text{ kips}$).
  - **Rejected alternatives**: `ordinary_precast` ($R=3$) is **Not Permitted (`NP`)** in SDC D; `special_precast` ($R=5$, $\$4,120/\text{panel}$) pushes total installed cost to $\$480,212$, violating the $\$395,000$ capital cap by $\$85,212$.

---

### 2. Inter-Document Conflicts Resolved & As-Built Geometry Verification

The terrestrial laser scan `ScanB_2026-08-07_interior.ply` was registered to `CP_control_points.csv` (4 control spheres, intensity $> 240$) with a maximum registration residual of **$0.0044\text{ ft}$**, independently confirming all three erected panel discrepancies from `RFI-041`, `ERL-2026-08`, and `PCS-014`:

1. **Risk Category & $I_e$**: Resolved to **Risk Category III ($I_e = 1.25$)** per `OBD-CDDC-B` Sec 1.4 & `SDC-02` Sec 2 (superseding architectural cover sheet code block and Building A `SM-2019-04`).
2. **Site Class & Seismic Parameters**: Resolved to **Site Class D, ASCE/SEI 7-22, $S_{DS}=0.44$, $S_{D1}=0.24$, SDC D** per `GEO-2026-071` and `USGS_ASCE7-22_RiskCatIII_SiteClassD_46.6832_-111.9756.json` (superseding `GEO-2019-118` and 2019 ASCE 7-16 Site Class C).
3. **Roof Plan & RTUs**: Resolved to **`A-101 Rev 3`** and **`M-601 Rev 3`** — 6 Phase-1 RTUs (`45.0 kips`) + 2 Phase-2 reserved RTUs (`16.0 kips`, total `61.0 kips`), superseding archived `A-101 Rev 1`.
4. **South Wall (`D-3`, `D-4`)**: `D-3` widened to **15.5 ft** (`[78.0, 93.5]`); `D-4` shifted east to `[109.5, 123.5]`; pier `S-P5` narrowed to **14.5 ft** (`[123.5, 138.0]`).
5. **North Wall (`L-2`)**: Recast Panel N-12 Rev B widened `L-2` to **16.0 ft** at `[154.0, 170.0]` (`10 ft` high spandrel, El. `+14` to `+24 ft`), reducing `N-P3` to `82.0 ft` and `N-P4` to `70.0 ft`.
6. **West Wall (`EY-1`)**: Field change FC-018 widened `EY-1` to **44.0 ft** (`[66.0, 110.0]`), reducing north pier `W-P3` to **70.0 ft** (`[110.0, 180.0]`).
7. **Diaphragm Idealization**: **Envelope** of flexible, rigid, and semi-rigid models for forces, semi-rigid for deflections/drift, and rigid for $A_x$ per `PR-07`, `SDC-02` Sec 10, and `DAP-2 Rev 1` Sec 6.2–6.3.
8. **Seismic vs. Wind**: Seismic base shear (`312.19–314.39 kips`) governs over archived wind memo `WM-2026-09` (`184 kips` N-S / `138 kips` E-W).

---

### 3. Analysis Verification, Forces, Anchorage & Margins

- **DAP-2 Stage A Verification (`VP-1`)**: Reproduced all 6 Appendix A benchmark outputs (`k_seg = 1279.40 kip/in`, `j1 = 0.2630`, `j2 = 0.2527`, `M_base,1 = 88.91 kip-in/kip`, `N_1 = 0.2630`, `k_iso = 769.20 kip/in`).
- **Diaphragm Forces (ASCE/SEI 7-22 Sec 12.10.1 & 12.10.2)**: $F_{px}/w_{px} = C_s = 0.1375$ (between $0.2 S_{DS} I_e = 0.1100$ and $0.4 S_{DS} I_e = 0.2200$).
  - **E-W (`X`)**: $w_{px,X} = 1,446.79\text{ kips}$, $F_{px,X} = 198.93\text{ kips}$, distributed $w_{px} = \mathbf{1,105.19\text{ plf}}$ along the $180\text{ ft}$ span.
  - **N-S (`Y`)**: $w_{px,Y} = 1,652.71\text{ kips}$, $F_{px,Y} = 227.25\text{ kips}$, distributed $w_{px} = \mathbf{946.87\text{ plf}}$ along the $240\text{ ft}$ span.
- **Optimized Deck Attachment Zones (`BDS-2026-DT Rev 6`, LRFD $\phi = 0.60$)**:
  - `Z1: P5` ($\phi S_n = 1,101\text{ plf}$, max $1,011.5\text{ plf}$, D/C $= 0.919$)
  - `Z4, Z5, Z6, Z8, Z9, Z10, Z12: P4` ($\phi S_n = 852\text{ plf}$, max $818.5\text{ plf}$ in `Z4`, D/C $= 0.961$)
  - `Z2, Z3, Z11: P3` ($\phi S_n = 663\text{ plf}$, max $613.9\text{ plf}$ in `Z11`, D/C $= 0.926$)
  - `Z7: P2` ($\phi S_n = 474\text{ plf}$, max $349.7\text{ plf}$, D/C $= 0.738$)
- **Deflection & Story Drift (`SDC-02` Sec 7; ASCE 7-22 Table 12.12-1)**:
  - Max wall story drift $= 0.255\text{ in} \ll 5.04\text{ in}$ ($0.015 h_{sx}$).
  - Max amplified top-of-panel deflection $C_d \delta / I_e$: **$3.117\text{ in}$** (pure final cases), **$3.624\text{ in}$** (scalar 100/30), **$3.480\text{ in}$** (`S12` erection), and **$3.865\text{ in}$** (held-out `S12+`) — strictly $\le 4.0\text{ in}$ across all cases.
- **Chords, Collectors & Opening Framing**: Continuous **`C1` (`L4x4x3/8`, $\phi P_n = 92.66\text{ kips}$)** on all 20 candidate lines (`CH-*`, `DR-*`, `OP-1*`, `OP-2*`); max perimeter chord force $= 56.5\text{ kips}$ (D/C $= 0.610$), max collector force amplified by $\Omega_0 = 2.0$ $= 40.3\text{ kips}$ (`DR-S2`, D/C $= 0.435$).
- **Wall Lines, Parapet Cantilever & Anchorage**:
  - Parapet cantilever transfer (`FEMA P-2192-V1` Sec 7.6.1 Step 1): $w_{\text{para}} = 100 \times 3 \times (29.5 / 28.0) = \mathbf{316.07\text{ plf}}$; total $W_p = \mathbf{1,716.07\text{ plf}}$ ($h_{\text{trib}} = 17.1607\text{ ft}$).
  - Out-of-plane wall anchorage (`ASCE 7-22` Sec 12.11.2.1 & `UFC 3-301-01` Fig 3-1): $k_a = 2.0$ in both directions ($L_f = 240\text{ ft}$ N/S, $180\text{ ft}$ W/E); minimum $0.2 k_a I_e W_p = \mathbf{858.04\text{ plf}}$ governs over $0.4 S_{DS} k_a I_e W_p = 755.07\text{ plf}$; steel elements amplified by $1.4\times$ (Sec 12.11.2.2.2) $= 1,201.25\text{ plf}$.
  - Selected **`WA2` @ `10 ft o.c.`** ($\phi T_n = 13.95\text{ kips}$, demand $= 12.01\text{ kips}$ with $1.4\times$, D/C $= 0.861$); subdiaphragms `30 ft x 30 ft` ($L/d = 1.00 \le 2.50$, $v_{\text{sub}} = 429.0\text{ plf}$).
  - Isolated panel piers (**`JC0`**, `0` joint connectors) + **`BA2`** base tie-downs ($\phi T_n = 66.0\text{ kips}$; max demands S: $54.32\text{ k}$, N: $32.99\text{ k}$, W: $50.64\text{ k}$, E: $40.84\text{ k}$).
  - Erection bracing (`ERC-07` Sec 2; `29 CFR 1926.704`): `12.0 kip` minimum capacity at `20.0 ft` maximum spacing.

---

### 4. Optimized Installed Scope Cost (`PROC-114 Rev 2`)

| Scope Item | Specification | Installed Cost (USD) |
|---|---|---:|
| Roof deck attachment (`39,200 sf` net) | `Z1:P5`; `Z4,Z5,Z6,Z8,Z9,Z10,Z12:P4`; `Z2,Z3,Z11:P3`; `Z7:P2` | `$71,412.00` |
| Chords, collectors & opening framing (`2,080 lf`) | `C1` (`L4x4x3/8`) on all 20 lines | `$23,712.00` |
| Panel-to-panel joint connectors | `JC0` (isolated panel piers) | `$0.00` |
| Panel base tie-downs (`79` as-built panels) | `BA2` (RPC-88B) on all 4 wall lines | `$71,890.00` |
| Wall-to-diaphragm anchors (`84` anchors) | `WA2` @ `10 ft o.c.` on all 4 wall lines | `$14,448.00` |
| SFRS detailing premium (`79` as-built panels) | `intermediate_precast` @ `$1,850/panel` | `$146,150.00` |
| **TOTAL INSTALLED COST** | **Under `$395,000` capital cap by `$67,388` (81 PCS-014 panels: `$333,132`)** | **`$327,612.00`** |