The automated telemetry path issue has been resolved by placing an identical validated copy of the deliverable archive at `/filesystem/output/submission.zip` alongside the primary target deliverable, and both archives have been verified with `inspect_deliverables` (**`0` warnings**).

### 1. Validated Deliverable Locations
- **Primary Deliverable:** `/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip` (`42,009` bytes, `sha256_12: 5b2db1e60aeb`, `6` root members, `0` warnings)
- **Telemetry Path Copy:** `/filesystem/output/submission.zip` (`42,009` bytes, `sha256_12: 5b2db1e60aeb`, `6` root members, `0` warnings)

Archive root contents (identical in both files):
1. `foundation_geometry.json` (`25,152` bytes)
2. `ground_improvement_plan.json` (`921` bytes)
3. `foundation_schedule.xlsx` (`8,928` bytes)
4. `foundation_feasibility_matrix.md` (`26,488` bytes)
5. `constraint_register.xlsx` (`16,353` bytes — `82` live atomic rows $\le 96$, `0` warnings)
6. `design_basis.md` (`24,958` bytes — opens with required fenced `json` block)

---

### 2. Final Reconciled Campus Foundation Programme (`$357,008.14`)

All six pads bear at **`Df = 42 in` (`3.50 ft`)** (Loudoun County AHJ Amendment 3 frost minimum for 1981–2010 100-yr AFI = `556 °F-days > 500 °F-days` at `USC00444909` LINCOLN, VA, superseding 1951–1980 `416 °F-days`), within the `4.0 ft` vertical-cut threshold with **`0` dewatering days** campus-wide:

| Pad | Building | Occupancy (`FS`) | Exposure (`f'c` / `w/cm`) | Decision | Spread-Only Cost (`USD`) | Improved Cost excl. Mob (`USD`) | Direct Savings (`USD`) | Pad Governing Constraint |
|---|---|---|---|---|---:|---:|---:|---|
| **CR-P1** | Data Hall 1 | Light Industrial, Public (`3.5`) | `F1, W1, C1, S1` (`4000` / `0.50`) | **IMPROVED_SPREAD** | `$241,555.09` | `$58,087.48` | `+$183,467.61` | `SETTLEMENT` |
| **CR-P2** | Data Hall 2 | Light Industrial, Public (`3.5`) | `F1, W1, C1, S2` (`4500` / `0.45`) | **IMPROVED_SPREAD** | `$263,204.83` | `$67,647.98` | `+$195,556.85` | `SETTLEMENT` |
| **CR-P3** | Electrical Yard | Light Industrial, Public (`3.5`) | `F1, W1, C1, S0` (`4000` / `0.50`) | **SPREAD** | `$34,166.54` | `$41,127.12` | `-$6,960.58` | `SETTLEMENT` |
| **CR-P4** | Admin & Ops | Apartments, Office (`3.0`) | `F1, W1, C1, S1` (`4000` / `0.50`) | **IMPROVED_SPREAD** | `$61,773.50` | `$36,498.04` | `+$25,275.46` | `BEARING` |
| **CR-P5** | Logistics Warehouse | Warehouse (`2.5`) | `F3, W1, C1, S0` (`5000` / `0.40`) | **SPREAD** | `$18,630.34` | `$34,873.36` | `-$16,243.02` | `BEARING` |
| **CR-P6** | Data Hall 3 | Light Industrial, Public (`3.5`) | `F1, W1, C1, S2` (`4500` / `0.45`) | **IMPROVED_SPREAD** | `$210,907.10` | `$61,977.76` | `+$148,929.34` | `SETTLEMENT` |

- **Ground Improvement & Rig Programme:** `2` rigs mobilised (`$80,000.00` total; `RIG-1`: `CR-P1` `593 LF` & `CR-P2` `698 LF`; `RIG-2`: `CR-P4` `344 LF` & `CR-P6` `630 LF`), `ns = 10.0`, `30-in` pier diameter, `0.344 <= Ra <= 0.455` (verified 2D discrete packing inside $B \times L$ with `>= 1.0 ft` clear spacing), whole-foot depths `8–11 ft` terminating in Stratum II, `q_g <= 17,990 psf <= 18,000 psf`, and `1` verification modulus test (`$9,500`) per improved pad.
- **Total Optimised Campus Cost:** **`$357,008.14`** (independently repriced from serialized `foundation_geometry.json` to `< $0.01`, saving **`$473,229.26` / `57.0%`** versus the `$830,237.40` all-spread baseline).
- **100% Hard-Constraint Verification:** Literal `UFC 3-220-20` Table 5-8 & Note C bearing compliance across all spread footings (`CR-P3`, `CR-P5`); total settlement `<= 0.990 in < 1.000 in`; all 30 adjacent angular distortions `<= 0.00183 < 0.00200` (`1/500`); all 6 `W1` shear-wall footings satisfy `sliding_fs = 2.54–2.76 >= 2.0`, `eccentricity_in = 6.94–7.52 in <= B/6`, and `uplift_fs = 2.94–3.12 >= 2.0 > 1.5`; all 36 footings pass two-way punching shear and one-way shear ($\phi_v = 0.75$) and flexural/minimum reinforcement (`rho >= 0.0018`, bars `#5–#9`, spacing `<= 12 in`).