The signed technical disposition for Attempt 3 of the Ocotillo desert-fire case (**CFDME-2025-041**) has been prepared on **The CFD ME** letterhead, dated **10/10/2025**, and saved to:

- **Deliverable:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx` (8 pages, OOXML validated with 0 warnings, `451,189` bytes; includes Reviewer Sign-Off by **Marguerite Falk, PE**, AZ PE `#42798`, Principal Engineer Authorization & PE Seal by **Gordon Selby, PE**, AZ PE `#48213`, and verbatim firm stamp boundary language: *"CFD thermal analysis only. Fire-resistance rating certified separately by others."*)

---

### Executive Disposition Summary

**DISPOSITION: REJECTED — HALT FOURTH STEADY ATTEMPT IMMEDIATELY; CONVERT TO TRANSIENT LES `fireFoam`.**  
All three of Mulshi Simulation Labs' operator recommendations (reducing $U$ under-relaxation from `0.3` to `0.2` [dimensionless], tightening GAMG pressure tolerance to `1.00 × 10⁻⁸` [dimensionless], or loosening outer residual tolerances to `Ux = 1.00 × 10⁻³` and `p = 1.00 × 10⁻⁴` [dimensionless]) are disapproved.

---

### 1. Attempt 3 Residual Plateau, Plume Puffing Match & Steady-State Existence

- **What the residual plateau is:** From outer iteration `400` to `800` (`log.solve_20251009_attempt3.txt`, SLURM Job `41304`), `Ux` initial residuals oscillated persistently in `3.24 × 10⁻⁴` to `7.83 × 10⁻⁴` (dimensionless; reported `3 × 10⁻⁴` to `8 × 10⁻⁴`) and `p` initial residuals oscillated in `2.02 × 10⁻⁵` to `2.86 × 10⁻⁵` (dimensionless; reported `2 × 10⁻⁵` to `3 × 10⁻⁵`), failing to clear even after loosening tolerances twice (`Ux`: `1.00 × 10⁻⁵ → 1.00 × 10⁻⁴` at iteration `500`; `p`: `1.00 × 10⁻⁶ → 1.00 × 10⁻⁵` at iteration `700`). Plume-centreline Probe 0 `(1.5 m, 0.0 m, 8.0 m AGL)` oscillated coherently in `T` (`~40 K` peak-to-peak, `1157.4 K` to `1259.1 K`) and `Uz` (`~2.4 m/s` peak-to-peak, `4.49 m/s` to `6.24 m/s`). This is **not** numerical convergence stalling or solver noise—it is the **physical buoyant-plume puffing instability** breaking through the forced steady outer SIMPLE loop (`CFDME_Modeling_Standards_Fire_rev4.pdf §4`).
- **Expected vs. observed puffing frequency & period ($D = 3.0\text{ m}$):**
  - **Normative Cetegen–Ahmed correlation ($f = 1.5 \cdot D^{-1/2}\text{ Hz}$):** $f = \mathbf{0.87\text{ Hz}}$ (unrounded `0.8660 Hz`), $T = \mathbf{1.15\text{ s}}$ (unrounded `1.1547 s`).
  - **Attempt 3 observed (residual autocorrelation & Probe 0):** $T = \mathbf{1.15\text{ s}}$, $f = \mathbf{0.87\text{ Hz}}$ (unrounded `1 / 1.15 s = 0.8696 Hz`).
  - **Closeness (%):** Within **`0.41%`** of exact unrounded Cetegen–Ahmed (`−0.41%` on period, `+0.41%` on frequency; `99.59%` / `100.41%` agreement), and **`0.00%`** difference at two-decimal precision (`0.87 Hz` vs. `0.87 Hz`; `1.15 s` vs. `1.15 s`).
- **Does a steady solution exist?** **No.** Across the SOW §3.1 design wind envelope (`5.0 m/s` to `12.0 m/s` over $D = 3.0\text{ m}$), the Froude number is $Fr = 0.92\text{ to }2.21$ (dimensionless; mixed convection, Modeling Standard rev 4 §2). Per §4 (*"No time-invariant resolution"*), no time-invariant flow field exists that any residual schedule or under-relaxation tuning can converge to.

---

### 2. Compliance Audit of Delivered Setup & Required Corrections

| Subsystem | Attempt 3 / Archive Status | Required Conforming Specification |
|---|---|---|
| **Solver Mode** | **Non-conforming** (forced steady SIMPLE outer loop `nOuterCorrectors = 1`, steady `ddtSchemes`, chemistry every 5 outer iterations) | Native transient PIMPLE/LES `fireFoam` with transient `ddtSchemes` and chemistry coupled at every time step (`§§3.1, 3.6, 4`). |
| **`controlDict`** | **Non-conforming** (`adjustTimeStep no`, `endTime 2000` [stopped at `800`], `writeControl timeStep`, `maxCo`/`maxDeltaT` omitted) | Replace with authorized transient block (Section 3 below). |
| **Turbulence** | **Non-conforming** (`RAS kEpsilon` used as steady "bring-up") | **LES** with **WALE** (preferred here due to significant solid-boundary thermal load without van Driest damping) or **Dynamic Smagorinsky** (`2Δ` test filter), documented in setup memo, with post-transient wall $y^+$ check (`§5`). |
| **Radiation (`fvDOM`)** | **Partially conforming** (32 rays / 16 up + 16 down ok, but `greyMeanCombustion` is single-band grey) | Retain 32-ray `fvDOM` (S4-equivalent 4 directions/octant), upgrade to **2 wavelength bands split at `2.5 μm`** for `1200 K–1700 K` (`§3.4` & Appendix A), and enable cavity participating radiation (concrete $\varepsilon = 0.90$, steel ties $\varepsilon = 0.25$, dimensionless). |
| **Multi-Region CHT & Solid Props** | **Non-conforming** (single-region fluid-only solve; no solid or cavity thermal coupling) | Enable 5-region `chtMultiRegion*` (`atmosphere`, `outerLeaf` solid, `cavity` fluid w/ `fvDOM`, `innerLeaf` solid, discrete `ties` solid) with matched $T$/flux (perfect contact default at tie embedments) and temperature-dependent solid $k, \rho, c_p$ (Appendix A baselines: concrete `1.4 W/(m·K)`, `2200 kg/m³`, `900 J/(kg·K)`; galvanized steel ties `45 W/(m·K)`, `7850 kg/m³`, `490 J/(kg·K)`). Audit `§6` 4× tie–concrete refinement (`L7 = 31.25 mm` vs. `L6 = 62.5 mm` is only `2×`). |
| **Combustion** | **Conforming model** (`EDC`, `v2005`, 5-species `C7H16` surrogate) | Remove 5-iteration chemistry sub-cycling (`§3.3`). |
| **Fluid Thermo** | **Conforming** (`hePsiThermo`, `janaf`, `sutherland`, `perfectGas`) | Retain (`§3.5`). |
| **ABL Wind Inlet** | **Partially conforming** (velocity profile conforms; companion turbulence is RANS `k, ε`) | Retain `atmBoundaryLayerInletVelocity`; reconfigure companion turbulence to LES SGS-consistent `atmBoundaryLayer*`; verify compass-to-Cartesian `flowDir` orientation against mesh patches (`§3.2`, Units SOP `§2`). |
| **Archived `OAS_case_setup_from_DWA.txt`** | **Non-conforming** (`§7` cross-regime copy from Dry Wash Aerospace `rhoSimpleFoam`, `kOmegaSST`, `26,500 Pa`, `223 K`, `0.4 kg/m³`) | Quarantine completely; verify zero inherited dictionaries (`§7`). |

---

### 3. Authorized Time-Control Block & Differential Against Mulshi's `controlDict`

- **Governing bounds:**
  - **Largest permissible `writeInterval`:** $\ge 25$ samples per puffing period (`Modeling Standard rev 4 §4`) $\Rightarrow 1.1547\text{ s} / 25 = 0.046188\text{ s}$ $\Rightarrow$ **`0.0461 s`** (strict 4-decimal floor giving `25.05` samples/exact cycle; `0.0462 s` falls short at `24.99` samples/cycle; `0.0460 s` is exact against rounded `1.15 s`; tightens the reference dictionary's `0.1000 s`).
  - **Shortest permissible `endTime`:** `8.00 s` initial transient clearing (`three_grid_study_outputs.txt`) + `20` exact puffing cycles (`23.09 s`; unrounded `23.0940 s`) = `31.0940 s` $\Rightarrow$ **`31.10 s`** (strict 2-decimal ceiling guaranteeing `20.01` post-transient cycles; `31.09 s` rounded exact; `31.00 s` using rounded `1.15 s`). Stopping at `23.09 s` / `23.00 s` excludes startup and violates §4.
  - **Reference-governed parameters (`Firm/Standards/Reference_Cases/fireFoam_transient_controlDict.txt`):** `maxDeltaT = 0.01 s`, initial `deltaT = 1.00 ms` (`0.001 s`), `startFrom = latestTime`, and `writePrecision = 8` significant digits.
- **All 9 entries differing between Mulshi's `Case/system/controlDict` and the Authorized `controlDict`:**
  1. `startFrom`: `startTime` → **`latestTime`**
  2. `endTime`: `2000` iterations (Attempt 3 log stopped at `800` iterations) → **`31.10 s`**
  3. `deltaT`: `0.01 s` (fixed) → **`1.00 ms` (`0.001 s` initial step)**
  4. `adjustTimeStep`: `no` → **`yes`**
  5. `maxCo`: *(omitted)* → **`0.9` (dimensionless)**
  6. `maxDeltaT`: *(omitted)* → **`0.01 s`**
  7. `writeControl`: `timeStep` → **`adjustableRunTime`**
  8. `writeInterval`: `100` iterations → **`0.0461 s`**
  9. `writePrecision`: `6` digits → **`8` digits**

---

### 4. Mesh Identity, Verification Coverage & Carry-Forward Settings

- **Mesh executed in Attempt 3:** Production 5-region `snappyHexMesh` mesh (`borrego/41287`, `3h 12m`, 10/09/2025) from SOW geometry of record **`OAS-WUI-01_revC.FCStd`** (NOT `revD`, which added a `610 mm` parapet out of scope): **`11,214,862` cells**, `5` cellZones (`atmosphere` `9,872,108`, `outerLeaf` `582,214`, `cavity` `212,486`, `innerLeaf` `460,872`, `ties` `87,182`), `6` coupled faceZones, domain height `z = 40.0 m`, `L3 = 0.5 m` plume core down to `L6 = 62.5 mm`, `L7 = 31.25 mm`, and extruded prism layers (`Min vol = 3.02 × 10⁻⁶ m³`, `14.45 mm` equivalent edge; `checkMesh` PASS).
- **Verification coverage (`three_grid_study_outputs.txt` — separate fluid-only `11,196,000`-cell mesh, `z = 60.0 m`, `dx_min = 125.0 mm`, `Min vol = 1.936 × 10⁻³ m³`):**
  - *Covers:* Plume-core $D^*/dx = 3.76\text{ m} / 0.5\text{ m} = 7.52$ (dimensionless; inside `5–10` band per QA Verification Std rev 3 §5.1), fluid-only Pope resolved-TKE `84% >= 80%` (§5.2), and `checkMesh` geometric quality on the production mesh.
  - *Does NOT cover:* Pope resolved-TKE on the actual `11,214,862`-cell production mesh; any of the 4 conjugate wall/cavity/tie regions; §6 4× tie–concrete interface refinement (`L7 = 31.25 mm` vs. `L6 = 62.5 mm` is `2×`); `z = 40.0 m` vs. `60.0 m` top-boundary truncation; post-transient wall $y^+$; matrix speed/direction extremes (`5.0` and `12.0 m/s`, `270°`); or production runtime/Courant scaling.
- **Carry-forward inventory & defining inlet settings:** Production `OAS-WUI-01_revC` mesh, `fireFoam` v2312, JANAF/Sutherland thermo, 5-species `C7H16` EDC chemistry (without sub-cycling), 32-ray `fvDOM` (upgraded to 2 bands at `2.5 μm`), 5 probe coordinates (+ `0.75 D* = 2.82 m` and through-wall/tie probes), and **`atmBoundaryLayerInletVelocity`** with **`Uref = 8.0 m/s`** (matrix: `5.0, 8.0, 12.0 m/s`), **`Zref = 6.1 m`** (`20 ft`), **`z0 = 0.03 m`** (buffelgrass), **`d = 0.0 m`**, and **`flowDir = (cos(240°) sin(240°) 0)`** (matrix: `240°` and `270°`, verifying compass-to-Cartesian orientation; companion turbulence reconfigured to LES SGS).

---

### 5. Solver Wall-Clock Cost, Falk Basis Audit & Attempt 3 Consumption

- **Falk-basis solver wall clock (`40.00 s` in `5h 45m` = `8.625 wall-min/sim-s` = `6.96 sim-s/wall-h`, solver wall clock only):**
  - **One authorized case (`31.10 s`; same to the minute at `31.09 s`):** **`4h 28m`** (`268.2 min`; `4h 27m` at `31.00 s`).
  - **Full SOW §3.1 matrix (`6` cases, `186.60 s`, no restart discount; `270°` is already in SOW §3.1):** **`26h 49m`** (`1,609.4 min`; `26h 48m` summing rounded `6 × 4h 28m`; `26h 44m` at `31.00 s`).
- **Can the Falk basis be met?** **No.** Fails **Condition 1** (different mesh, different solver stack—5-region CHT + 2-band `fvDOM` + `0.0461 s` writes—and unrecorded/unfixed burst core count), **Condition 2** (not the production grid despite similar cell counts), and **Condition 3's inlet-invariance premise** (`5.0 m/s` to `12.0 m/s` changes Courant-limited $\Delta t$). Conditions 4 and 5 are satisfied procedurally.
- **Time-step & Courant-margin implications and value of the figure:** The fine study ran at $\Delta t_{\text{avg}} = 2.20\text{ ms}$ (`0.0022 s`, `4.55×` below `maxDeltaT = 0.01 s`) and **`Max Co = 0.90` against limit `0.90` (`0.00` margin—100% Courant-limited with zero headroom)**. Moving to the production mesh (`14.45 mm` minimum equivalent cell edge—`8.62×` finer than the `124.6 mm` study minimum) plus 5-region CHT, 2-band `fvDOM`, and `0.0461 s` writes will cut $\Delta t$ sharply and drive runtime multiples higher. Therefore, `4h 28m` / `26h 49m` is **worth only as a strict, optimistic LOWER BOUND (floor)**—not a budget or Sprint 2 schedule commitment; execute a `5.00 s–10.00 s` pilot timing run on the exact production mesh, stack, and core count first.
- **Attempt 3 consumption & downstream usability:** Job `41304` consumed **`6h 41m`** wall clock (`401 min`), `64` cores (`4` internal `borrego` nodes, `26.73` node-hours), **`424.3` user CPU-hours**, and `3.14 GiB/rank` peak RSS—**`2h 13m` more (`1.50×` / `149.5%`)** than one authorized case's `4h 28m` Falk floor. **Zero bytes of Attempt 3's solution fields (`Time = 100..800`) are usable downstream** (discard completely; only diagnostic puffing proof, Scotch `3.2%` decomposition / `3.14 GiB/rank` memory sizing, and conforming setup blocks have residual utility).