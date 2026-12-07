# Frame Extension Over an Occupied Ground Floor — Method Package Summary

The complete, verified construction sequence and temporary-works method package has been generated, audited against every governing clause and tolerance, and packaged into the final submission archive.

## 1. Deliverables Produced

All six required files have been written to `/filesystem/field_eng__constructability_4d__blind/output/` and freshly archived into `/filesystem/field_eng__constructability_4d__blind/output/submission.zip` (17,325 bytes; 0 warnings from `inspect_deliverables`, 0 errors / 0 warnings from independent full-programme re-simulation):

| File | Path | Contents |
|---|---|---|
| `submission.zip` | `/filesystem/field_eng__constructability_4d__blind/output/submission.zip` | Complete submission archive containing the 6 deliverables below |
| `construction_sequence.csv` | `/filesystem/field_eng__constructability_4d__blind/output/construction_sequence.csv` | All 294 issued activities (42 zone-lifts × 7 activities), preserving all 308 issued precedences, exact durations, crane hours, crews, and `workspace_volume_cf` |
| `stability_check.csv` | `/filesystem/field_eng__constructability_4d__blind/output/stability_check.csv` | 42 zone-lift lateral stability checks (`34` `adjacent_diaphragm`, `8` `temporary_bracing` to `XB-1`; all `pass`) |
| `occupancy_report.csv` | `/filesystem/field_eng__constructability_4d__blind/output/occupancy_report.csv` | 42 zone-lift occupancy, shoring interval, crane-hour total, and laydown unit records matching `construction_sequence.csv` exactly |
| `temporary_works.json` | `/filesystem/field_eng__constructability_4d__blind/output/temporary_works.json` | Qualified designer, drawing reference, and full `shoring`, `reshore`, `scaffold`, `bracing`, and `crane` engineering design for all 42 zone-lifts |
| `constraint_register.csv` | `/filesystem/field_eng__constructability_4d__blind/output/constraint_register.csv` | 120 atomic, active-document rows covering all 31 parameters in `TWP-09_parameters.csv`, all TWP-09 Rev C rules, and all 5 adopted 29 CFR 1926 standards |
| `method_note.md` | `/filesystem/field_eng__constructability_4d__blind/output/method_note.md` | 1,422-word engineering method note covering governing documents, conflict resolution, striking/reshoring method, governing constraints per zone/level, applied margins, and LivingBIM CC BY 4.0 attribution |

---

## 2. Governing Documents & Corpus Discrepancies Resolved

- **Governing Set:** `TWP-09` Revision C (`rules/TWP-09_temporary_works_procedure.md`, `rules/TWP-09_parameters.csv`), `programme/activity_list.csv`, `programme/precedence_index.csv`, `programme/zone_work_schedule.csv`, `model/*`, `site/*`, `catalogue/*`, and the five adopted OSHA rules: `29 CFR 1926.451` (with `1926.450` definitions), `29 CFR 1926.703`, `29 CFR 1926.250`, `29 CFR 1926.34`, and `29 CFR 1926.1408`.
- **Excluded Superseded / Out-of-Scope Documents (Zero Citations in `constraint_register.csv`):**
  1. `rules/TWP-09_rev_B_SUPERSEDED.md` — superseded by Revision C (Rev B had wrong deadline 310 d vs 250 d, yard stock 4,500 sf / 160 ft vs 3,600 sf / 120 ft, 10 gangs vs 8, 12 crane h/day vs 10, 10 ft reshores vs 8 ft, 21-day full strength vs 28 days, and allowed early strike without reshoring).
  2. `programme/SUPERSEDED_baseline_programme_revA.csv` — superseded by `activity_list.csv` (Rev A overstated all 42 `SHOR` durations at 4 d instead of 2 d and omitted all 28 inter-level scaffold precedences `L2.SCST -> L3.SCAF`, `L3.SCST -> L4.SCAF`).
  3. `method_statements/MS-14_facade_replacement_OTHER_SCOPE.md` — separate east-elevation curtain-wall glazing order for the following season; excluded from scope and register.

---

## 3. Governing Temporary-Works Engineering & Margins

- **Shoring (`TWP-09 6.1`, `29 CFR 1926.703(a)(1)`):**
  - Required post extension: `14.576 - 0.75 = 13.826 ft` (L2, L4) and `14.586 - 0.75 = 13.836 ft` (L3) -> governs **`SP-16`** (`max_extension = 16.0 ft`, `2.16 ft` margin; `rated_capacity = 6,000 lb`).
  - Design loads & optimal grids (rectangular grid post counts `ceil(Lx/s) * ceil(Ly/s)` ensuring every post tributary area `<= s^2`):
    - **L2 Bands A–C (occupied ground floor, protective deck +15 psf):** `387.6 psf` -> **`3.5 ft`** grid (`4,748.1 lb/post <= 6,000 lb`, **20.9%** margin; 4.0 ft would overload at 6,201.6 lb).
    - **L2 Band D; L3–L4 Bands A–D (pump, unoccupied below):** `372.6 psf` -> **`4.0 ft`** grid (`5,961.6 lb/post <= 6,000 lb`, **0.64%** margin).
    - **L2–L4 Bands E–G (crane & bucket, +75 psf live load):** `397.6 psf` -> **`3.5 ft`** grid (`4,870.6 lb/post <= 6,000 lb`, **18.8%** margin).
- **Striking & Reshoring (`TWP-09 6.3–6.4, 8.3`, `29 CFR 1926.703(b)(10), (e)(1)(i), (e)(2)`):**
  - Full-strength 28-day retention without reshoring requires ~1,252,360 sf-days (~348 days minimum at 3,600 sf yard stock), mathematically infeasible for the 250-day deadline.
  - **Early striking with concurrent `RS-16` reshoring at `8.0 ft × 8.0 ft` centres** (`install_day = STRK.start_day`, `remove_day = POUR.finish_day + 28`) is applied uniformly across all 42 zone-lifts: **7-day** early strike for `M40-PUMP` (Bands A–D) and **4-day** early strike for `M50-HE` (Bands E–G).
- **Access Scaffolds (`TWP-09 4.1–5.4`, `29 CFR 1926.451`):**
  - **Light duty (`750 lb/bay`, L2 Band D & L3–L4 Bands A–D)** and **Medium duty (`1,000 lb/bay`, L2 Bands A–C):** **`SF-3`** (`3.0 ft` wide, `7.0 ft` bay, `6.5 ft` frame lift), `3 PL-95` planks/bay (`28.5 in` wide `>= 18 in`, remaining gap `7.5 in <= 9.5 in`, `4,500 lb` capacity `>= 4*MIL + self-weight`).
  - **Heavy duty (`1,750 lb/bay`, L2–L4 Bands E–G):** **`SF-5`** (`5.0 ft` wide, `7.0 ft` bay, `6.5 ft` frame lift), `6 PL-95` planks/bay (`57.0 in` wide, remaining gap `3.0 in <= 9.5 in`, `9,000 lb` capacity `>= 7,270 lb`).
  - **Rest platforms (`29 CFR 1926.451(e)(2)(iii)`):** `platform_levels = 1` on L2 (`18.75 ft <= 35 ft`) and `platform_levels = 2` on L3 (`35.42 ft > 35 ft`) and L4 (`52.08 ft > 35 ft`), accessed via `hook_on_ladder`.
  - **Fall protection & guardrails:** `guardrail` system (`42 in` toprail inside `[38, 45] in`) on all open sides and ends (`(bays + 2) * platform_levels`), with `front_edge_gap_in = 12 in <= 14 in` (`front_edge_guardrail = false`).
  - **Ties (`29 CFR 1926.451(c)(1)(ii)`):** `SF-3` tied at `[13.0]` (L2), `[13.0, 32.5]` (L3), `[13.0, 32.5, 52.0]` (L4); `SF-5` untied on L2 (`ratio 3.75 <= 4.0`) and tied at `[19.5]` (L3) and `[19.5, 45.5]` (L4); `tie_columns = 3` on Band B (`35.0 ft` run > 30 ft) and `2` on all other bands (`21–28 ft <= 30 ft`).
  - **Foundation bearing (`TWP-09 4.5`):** `mudsill = true` (`10 in × 18 in` = `1.25 sf` timber mudsill per leg), peak bearing pressure **`1,232.8 psf <= 2,000 psf`** (**38.4%** margin).
- **Lateral Stability (`TWP-09 6.2`):**
  - 2% notional vertical load (`5,792–9,512 lb`) governs over 12 psf wind (`845–1,450 lb`) on all 42 zone-lifts.
  - Sequencing enables cured **`adjacent_diaphragm`** (`braced_bays = 0`, cost `0`) on **34 of 42** zone-lifts, with `XB-1` `temporary_bracing` (`4,000 lb/bay`) on the **8** starter zone-lifts (`60` cost units total).
- **Tower Crane & 34.5 kV Overhead Power Line (`TWP-09 9.1–9.2`, `29 CFR 1926.1408`):**
  - Central standing position **`CP-C` (`98.0, 118.0`)** is the unique position serving all 14 zones within the `140 ft` max radius (max radius `105.12 ft` at `Z-A-N`, min capacity ratio `1.07×` at `L3-Z-A-N` `9,403 / 8,752 lb`; `13,674 lb` Band D columns lifted at `16,114 lb` / `38,000 lb`).
  - **Option (3)** (`encroachment_option = "option3"`) adopted for uninsulated `34.5 kV` line `OHL-1` (`155.0 ft` from `CP-C`): Table A `min_approach_ft = 10.0 ft`, site-wide `demarcated_radius_ft = 120.0 ft` (`>= 105.12 ft` needed, `<= 145.0 ft` Table A envelope, `25.0 ft` margin).

---

## 4. Optimized 4D Programme Performance & Resource Margins

Optimized via parallel multi-start simulated annealing + steepest-descent polishing with flexible `COL`/`SCAF` decoupling directly targeting zone-lift price ratios:

| Metric | Achieved Value | Governing Limit | Margin / Notes |
|---|---|---|---|
| Programme completion (`makespan`) | **Day 199** (start Day 0) | 250 days (`TWP-09 3.3`) | **51 days** ahead of contract deadline |
| Final reshore removal | **Day 218** | 250 days | **32 days** ahead of contract deadline |
| Mean zone-lift finish day | **93.57 days** (`sum = 3,930`) | LP relaxation LB `85.44` (`3,588.5`) | ~9.5% of fractional LP bound |
| Total Temporary-Works Cost | **25,424.0 units** (avg `605.3`) | Minimized (`bracing = 60`) | 34/42 free adjacent diaphragms |
| Total Programme Day Cost | **15,720.0 units** (avg `374.3`) | `4 units/day` (`TWP-09 10.2`) | Small/fast zones prioritized (Smith's rule) |
| **Grand Total 42-Zone-Lift Price** | **41,144.0 units** (avg `979.6`) | — | Optimized across all 42 zone-lifts |
| Peak daily shoring yard stock | **3,587.2 sf** (std) / **3,599.4 sf** (strict strike-day overlap) | `3,600.0 sf` (`TWP-09 8.3`) | Feasible under BOTH boundary conventions |
| Peak daily scaffold yard stock | **109.9 ft** face / **119.0 ft** run | `120.0 ft` (`TWP-09 8.3`) | Feasible under BOTH face and bay-run metrics |
| Peak daily crane demand | **9.53 h/day** | `10.00 h/day` (`TWP-09 8.1`) | 4.7% margin |
| Peak concurrent gangs | **7 gangs** | `8 gangs` (`TWP-09 8.2`) | 1 gang spare |
| Peak laydown occupancy | **16 units** | `16 units` (`TWP-09 8.4`) | 100% compliant |
| Peak stair-core zones shored | **1 zone** (`Z-A-N`, `Z-B-S`, `Z-E-S`) | `1 zone` (`TWP-09 7.3`, `1926.34`) | Two egress stairs open on every level daily |
| Concurrent zone-lifts per zone | **1** (`L(k).SCST.finish <= L(k+1).COL.start`) | `1` (`TWP-09 7.2`) | Strictly non-overlapping vertically |

## Attribution

Building geometry (storey elevations, column grid and sections, slab thickness, and stair cores) is derived from:
> LivingBIM Dataset: As-designed and As-built Dataset for an Academic Building including BIM 3d models, Point Clouds, and Panoramic Images. DOI 10.5281/zenodo.17934615. Licensed **CC BY 4.0**.