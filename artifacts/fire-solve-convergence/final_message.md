The signed engineering disposition and technical note for the Ocotillo desert-fire case (**CFDME-2025-041**) has been prepared on The CFD ME letterhead, dated **10/10/2025**, verified against all governing firm standards, visually inspected across all 8 rendered pages, and saved to:

- **`/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`** (`63,229 bytes`, OOXML validated with `0` warnings)

---

### Executive Disposition Summary

- **Disposition:** **REJECTED — DO NOT START A FOURTH STEADY-SOLVE ATTEMPT.** All three Mulshi recommendations in `log.solve_20251009_attempt3.txt` are rejected. Transition to **native transient LES (`fireFoam`, OpenFOAM v2312)** on the existing `11,214,862`-cell production multi-region CHT mesh (`OAS-WUI-01_revC`) per Section 3 of the technical note.
- **Sign-Off & Stamp Block:** Signed and sealed by **Gordon Selby, PE** (`AZ PE #48213`, dated **10/10/2025**), with Reviewing Engineer block for **Marguerite Falk, PE** (`AZ PE #42798`) and verbatim stamp boundary language:
  > *"CFD thermal analysis only. Fire-resistance rating certified separately by others."*

---

### 1. Residual Plateau, Plume Frequency/Period & Non-Existence of a Steady Solution

- **What the plateau is:** Not convergence stalling, numerical noise, or an under-relaxation artifact. The periodic oscillation across outer iterations `400` to `800` (`Ux` initial residual `3.24 × 10⁻⁴` to `7.83 × 10⁻⁴` dimensionless; `p` initial residual `2.02 × 10⁻⁵` to `2.86 × 10⁻⁵` dimensionless) accompanied by coherent `T` and `Uz` oscillations at `probe 0` `(1.5 m, 0.0 m, 8.0 m)` is the **physical buoyant plume puffing instability** (periodic necking, toroidal vortex shedding, and re-forming) expressing itself inside a pseudo-steady SIMPLE loop.
- **Expected vs. observed frequency & period (`D = 3.0 m`):**
  - **Normative Cetegen–Ahmed theory (`CFDME_Modeling_Standards_Fire_rev4.pdf` §4):** $f = 1.5 \cdot (3.0\text{ m})^{-1/2} = \mathbf{0.87\text{ Hz}}$ (unrounded intermediate `0.8660 Hz`), period $T = \mathbf{1.15\text{ s}}$ (unrounded intermediate `1.1547 s`).
  - **Attempt 3 observed (Job `41304` autocorrelation & `probe 0`):** period $T = \mathbf{1.15\text{ s}}$, frequency $f = \mathbf{0.87\text{ Hz}}$ (unrounded intermediate `0.8696 Hz`).
  - **Percentage closeness:** Within **`0.41%`** of exact unrounded theory (`−0.41%` on period, `+0.41%` on frequency; **`99.59%` agreement**), and **`0.00%`** difference when compared to two decimal places (`0.87 Hz` vs. `0.87 Hz`, `1.15 s` vs. `1.15 s`). Also independently confirmed by the transient three-grid study (`1.15 s` on medium and fine grids; `1.14 s` on coarse).
- **Existence of a steady solution:** **No steady-state (time-invariant) solution exists** for this problem (`Modeling Standard rev 4 §4`). No residual-tolerance schedule, heavier under-relaxation, or tighter GAMG pressure tolerance can converge a deterministic physical oscillation to a steady fixed point.

---

### 2. Compliance Audit of Delivered Setup vs. Firm Standards

- **Non-conforming items & required corrections (`CFDME_Modeling_Standards_Fire_rev4.pdf`):**
  1. **Execution mode (§§3.1, 3.6, 4):** Pseudo-steady SIMPLE override (`nOuterCorrectors 1`, steady `residualControl`, steady under-relaxation) → **Required:** native transient PIMPLE LES mode in `fireFoam`.
  2. **Time-control block (`system/controlDict`, §4):** Fixed `deltaT`, `adjustTimeStep no`, `writeControl timeStep`, `endTime 2000` (`800` iterations executed), missing `maxCo`/`maxDeltaT` → **Required:** authorized transient `controlDict` below.
  3. **Turbulence closure (§5):** `RAS / kEpsilon` (explicitly prohibited) → **Required:** `simulationType LES` with **WALE** (preferred because the double-wythe concrete wall and metallic ties carry a major fraction of the thermal load) or **Dynamic Smagorinsky** (test-filter width $2\Delta$), OpenFOAM high-Reynolds LES wall functions, and post-transient first-cell $y^+$ check.
  4. **Combustion execution (§3.3):** `EDC` (`v2005`, finite-rate `C7H16`/`O2`/`N2`/`CO2`/`H2O`) model conforms, but sub-cycling chemistry every `5` outer iterations does not → **Required:** retain `EDC` and couple chemistry natively every transient LES step.
  5. **Radiation spectral banding (§3.4 & Appendix A):** `fvDOM` family conforms, but single-band `greyMeanCombustion` does not → **Required:** upgrade to **2 wavelength bands split at `2.5 µm`** (`1200–1700 K` flame range) with combustion-product absorption/emission coefficients; reconcile `32` rays against Appendix A `4`-direction S4 quadrature and confirm soot treatment.
  6. **Multi-region CHT & solid properties (§§3.5, 6 & Appendix A):** Attempt 3 ran single-region fluid-only despite 5 `cellZones` existing in the mesh → **Required:** full 5-region `chtMultiRegion*` coupling (`atmosphere`, `outerLeaf`, `cavity` [with `fvDOM`, emissivities `0.90` concrete / `0.25` galvanized steel ties], `innerLeaf`, discrete `ties`) with temperature-dependent solid $k(T), \rho(T), c_p(T)$.
  7. **Quarantined archive (`system_archive/OAS_case_setup_from_DWA.txt`, §7):** Unlawful cross-regime copy of high-altitude compressible `rhoSimpleFoam` / `kOmegaSST` from Dry Wash Aerospace (`CFDME-2024-018`) → formally quarantined; zero physics carry-over permitted.
  8. **Open QA documentation (§2):** Record mixed-convection Froude classification (`Fr = 0.92, 1.48, 2.21` dimensionless at `5.0, 8.0, 12.0 m/s`) in the LES case-setup memo to close Peer-Review Item 2.
- **Conforming items:** `fireFoam v2312` binary, JANAF/Sutherland fluid thermophysical library (`hePsiThermo`, `reactingMixture`, `perfectGas`, `sensibleEnthalpy`), ambient temperature `308.15 K` (`35.00 °C`), and `atmBoundaryLayerInletVelocity` profile (updating companion turbulence inlet fields from RAS `k, epsilon` to LES SGS compatibility).

---

### 3. Authorized `system/controlDict`, Diff vs. Delivered, Mesh Verification & Carried-Forward Elements

- **Authorized time-control values** (governed by `Modeling Standard rev 4 §4` + firm reference dictionary `fireFoam_transient_controlDict.txt`):
  - `maxDeltaT = 0.01 s` (case-specific ceiling governed by `fireFoam_transient_controlDict.txt`)
  - `maxCo = 0.9` (dimensionless), `adjustTimeStep = yes`, `deltaT = 0.001 s` (initial adaptive step)
  - `writeControl = adjustableRunTime`, **`writeInterval = 0.0461 s`** (largest 4-decimal interval strictly satisfying $\ge 25$ samples per exact Cetegen–Ahmed period: $1.1547\text{ s}/25 = 0.046188\text{ s}$; rounding up to `0.0462 s` gives `24.99` samples/period, whereas `0.0461 s` gives `25.05` samples/period; `0.0460 s` on rounded `1.15 s`; supersedes reference dictionary's `0.1000 s`)
  - **`endTime = 31.10 s`** (exact minimum **`31.09 s`** = `8.00 s` startup clearance per `three_grid_study_outputs.txt` & Phase 1 rev B §5.3 + `23.09 s` [`23.094 s`] for 20 puffing periods; rounded up to `31.10 s` to strictly exceed `20.00` complete cycles; `31.00 s` on rounded `1.15 s`)
  - `startFrom = latestTime` (fresh launch at `0.00 s` with zero prior time directories — never restart from Attempt 3), `writePrecision = 8`
- **Every entry differing from Mulshi's `Case/system/controlDict` (9 differing entries; 8 identical):**
  1. `startFrom`: `startTime` → `latestTime`
  2. `endTime`: `2000` iterations (`800` run in log) → `31.10 s` (exact min `31.09 s`)
  3. `deltaT`: `0.01` (fixed) → `0.001 s` (initial adaptive)
  4. `adjustTimeStep`: `no` → `yes`
  5. `maxCo`: *(omitted)* → `0.9` (dimensionless)
  6. `maxDeltaT`: *(omitted)* → `0.01 s`
  7. `writeControl`: `timeStep` → `adjustableRunTime`
  8. `writeInterval`: `100` iterations → `0.0461 s`
  9. `writePrecision`: `6` → `8`
- **Mesh used by Attempt 3 & verification scope:**
  - Attempt 3 ran on the **`11,214,862`-cell production multi-region CHT mesh** built on **`OAS-WUI-01_revC`** (`log.snappyHexMesh_20251009.txt`, `borrego/41287`, 5 `cellZones`: `atmosphere` `9,872,108`, `outerLeaf` `582,214`, `cavity` `212,486`, `innerLeaf` `460,872`, `ties` `87,182`; domain top `40.0 m`; $V_{\min} = 3.02 \times 10^{-6}\text{ m}^3$, eq. edge `14.5 mm`) — **not** the fluid-only study fine mesh `case_fine` (`11,196,000` cells, 1 `cellZone`, domain top `60.0 m`, $V_{\min} = 1.936 \times 10^{-3}\text{ m}^3$, eq. edge `124.6 mm`).
  - **Verification covers:** `checkMesh` topology/quality on the production mesh (`Mesh OK.`, max non-orthogonality `58.34° < 65°`, max skewness `2.14 < 4`); fluid-only $D^*/\Delta x = 7.52$ (`[5, 10]` band); fluid-only Pope resolved-TKE `84%` ($\ge 80\%$) on `case_fine`; proper exclusion of Roache/Richardson GCI for LES.
  - **Verification does NOT cover:** Pope resolved-TKE on the actual `11,214,862`-cell production mesh; solid-region, cavity, exposed-face thermal boundary layer, and metallic-tie embedment mesh adequacy (`outerLeaf`, `cavity`, `innerLeaf`, `ties` and audit of the $\ge 4\times$ tie-refinement rule); post-transient wall first-cell $y^+$; `40.0 m` vs. `60.0 m` top-boundary truncation sensitivity; temporal sensitivity and full 6-case operating envelope (`12.0 m/s`, `240°`/`270°` patch mapping); or `OAS-WUI-01_revD` (out of scope absent signed change order).
- **Carried-forward elements & inlet defining settings:** `OAS-WUI-01_revC`, `11,214,862`-cell production mesh, `fireFoam v2312`, JANAF/Sutherland fluid thermo, `EDC` combustion (without 5-iteration sub-cycling), `fvDOM` (upgraded to 2-band `2.5 µm`), 5 monitor probes (augmented with `z = 2.82 m` Pope-TKE and solid-wall probes), `scotch` decomposition, and **`atmBoundaryLayerInletVelocity`** with **`Uref = 8.0 m/s`** (Case 3.1-B; matrix `5.0, 8.0, 12.0 m/s`), **`Zref = 6.1 m`**, **`z0 = 0.03 m`**, **`d = 0.0 m`**, **`flowDir = (cos 240°, sin 240°, 0)`** (`270°` for Cases 3.1-D–F; verify OpenFOAM flow-TO vector sign convention), and **`T_amb = 308.15 K` (`35.00 °C`)**, updating companion turbulence inlet fields from RAS `k, epsilon` to LES SGS closure.

---

### 4. Compute Cost, Projection Basis Audit, Courant Implications & Attempt 3 Accounting

- **Solver wall clock on the firm's projection basis (`case_fine`: `40.00 s` in `5 h 45 min` = `8.625 min/s`):**
  - **One authorized case (`31.10 s`; exact min `31.09 s`):** **`4 h 28 min`** (`1 h 09 min` startup + `3 h 19 min` 20-cycle window) — solver wall clock only.
  - **Full SOW §3.1 matrix (`6` cases, no restart discount):** **`26 h 49 min`** (`26 h 48 min` summing six rounded `4 h 28 min` runs) — solver wall clock only (excludes queue wait, `3 h 12 min` meshing/decomposition, staging, post-processing, and burst provisioning latency).
- **Can the firm's projection basis be met? NO.**
  - **Condition 1 (Fixed mesh, solver stack, core count):** **NOT MET** (different mesh, single-region fluid vs. 5-region CHT + 2-band `fvDOM`, and unrecorded `case_fine` burst core count vs. Attempt 3's `64` internal cores).
  - **Condition 2 (Rate from actual production grid):** **NOT MET** (`V_min` drops `641×`, equivalent minimum cell edge shrinks **`8.62×`** from `124.6 mm` to `14.5 mm`).
  - **Condition 3 (Same mesh/duration across 6 procured cases, no restart discount, inlet doesn't move cost):** **PARTIAL / STRAINED** (`6`-case count and no-discount rule met, but raising wind speed `1.50×` from `8.0 m/s` to `12.0 m/s` at a pinned Courant ceiling shrinks $\Delta t$ and increases cost).
  - **Conditions 4 & 5 (Solver-only labeling & explicit linear-scaling projection assumption):** **MET** in reporting.
- **Time step & Courant margin implications — and what the figure is worth:**
  - `case_fine` ran at $\overline{\Delta t} = 0.0022\text{ s}$ (`4.55×` below `maxDeltaT = 0.01 s`), mean $Co = 0.47$, and **$Co_{\max} = 0.90$ against limit `0.90` (`0.00` Courant headroom)**. Thus `maxDeltaT` is non-binding and the run is **100% Courant-controlled**.
  - Because every un-met condition pushes wall clock strictly upward, **`4 h 28 min` / `26 h 49 min` is NOT a valid point estimate or schedule/budget commitment — it is strictly an optimistic lower bound (floor)** at matched high burst core count. A **`2.00 s` to `5.00 s` (or `8.00 s` startup) timing benchmark** on the actual production mesh, full LES+CHT stack, and a fixed, recorded core count is required before locking matrix burst spend.
- **Attempt 3 consumption, comparison & downstream usability:**
  - **Consumed (`SLURM Job 41304`):** **`6 h 41 min`** wall clock (`24,060 s`), `64` cores (`4` nodes), `424.3 CPU-h` (`427.7 core-h`), `3.37 GB/rank` peak RSS (`215.8 GB` aggregate), `800` outer iterations.
  - **Comparison vs. one authorized case (`4 h 28 min`):** Attempt 3 consumed **`2 h 13 min` more wall clock — `1.50×` (`149.5%`)** of one projected authorized case (noting `64` internal cores vs. `case_fine`'s unrecorded burst core count).
  - **Downstream usability:** **Zero (`0%`) of Attempt 3's numerical solution fields** are usable as Phase 1 results or as an LES initial condition / `mapFields` restart (wrong steady RANS `kEpsilon` physics, zero resolved fluctuations, missing CHT solid/cavity regions, unconverged residuals). Its sole downstream value is non-field: diagnostic proof of the `1.15 s` (`0.87 Hz`) physical puffing mode and an infrastructure smoke-test confirming mesh loading, `scotch` decomposition (`3.2%` imbalance), memory footprint (`~216 GB`), and clean `fireFoam v2312` execution.