All five peer-review findings have been resolved, cross-verified across every file with zero audit errors, and repackaged to:

- **`/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip`** (`30,564 bytes`, `sha256: 243a2da4ec83`, `7` files, `0` warnings via `inspect_deliverables`)

---

### 1. Summary of Peer-Review Fixes Implemented

1. **Rinse pH Acceptance Limits (`acceptance_matrix.csv`, `constraint_register.csv` `CR-049`, `MOP.md`):**
   - Updated `RINSE` gate `pH` limits across all 8 circuits (`C1`–`C8`) from `7.0–8.0` to **`>= 7.5`** and **`<= 7.9`** — the exact intersection of `SW-02` makeup tolerance (`7.6 ± 0.3 = 7.3–7.9`) and `UFC 3-230-13 5-7.3.2.2 e` (`7.5–8.5`), satisfying both permitted readings under `23 25 16 cl.3.6`.
   - Updated `CR-049` to remove `7.0-8.0` and state `pH 7.5-7.9 (intersection of 7.3-7.9 and 7.5-8.5)`.

2. **Clause & Table Citations (`chemistry_plan.csv`, `acceptance_matrix.csv`, `constraint_register.csv` `CR-069`):**
   - Updated `TA-90` / Tolyltriazole passivation citations (`C4, C5, C6, C7`) to **`UFC 3-230-13 Table 5-14`** in both `chemistry_plan.csv` and `acceptance_matrix.csv`, and updated `PASSIVATION` film-formation hold duration citations on non-copper circuits (`C1, C2, C3, C8`) to **`Table 5-15`** (`Table 5-14` on copper circuits `C4–C7`).
   - Updated `SW-03 Rev B` `500,000 gal` authorised cumulative sewer volume citations from `Section 1` / `Section 1-2` to **`Section 2`** in both `acceptance_matrix.csv` (`DISCHARGE` gate, `C1`–`C8`) and `constraint_register.csv` (`CR-069`).

3. **`FINAL_FILL` `TA-90` Dosing & Cost Reduction (`chemistry_plan.csv`, `resources.json`, `constraint_register.csv` `CR-032`, `MOP.md`):**
   - Under `RETAIN_AND_TOP_UP` (`23 25 16 cl.3.5 & 3.8`), `PASSIVATE` already doses `TA-90` at `15.0 ppm` on full **SYSTEM volume ($V_s$)** (`8,536.64 / 8,985.83 / 5,677.15 / 6,035.96 gal`), which satisfies `UFC 3-230-13 6-2.2.5 (3)` (`>= 10 ppm TTA`) across full $V_s$ with zero additional `TA-90` required.
   - Set `FINAL_FILL` `TA-90` rows (`C4–C7`) to `basis_volume_gal = V_s`, `target_ppm = 15.0`, `product_quantity = 0.0`, `packages = 0`, reducing `TA-90` orders from `8` to **`4` bottles** (`$736.00 -> $368.00`), cutting `chemicals_usd` from `$7,062.00` to **`$6,694.00`**, and reducing total programme cost by **`$368.00`** from `$44,062.30` to **`$43,694.30`**.

4. **`CHEM_CLEAN` pH Alignment with `VD-06 Note 3` and `VD-04` (`flush_plan.csv`, `chemistry_plan.csv`, `MOP.md`):**
   - Set `CHEM_CLEAN` `discharge_ph = 8.4` on all `CL-100` circuits (`C1–C5, C7`) and **`8.1`** on all `CL-210` circuits (`C6, C8`) in `flush_plan.csv`, matching `VD-06 Note 3`.
   - Set `CHEM_CLEAN` `ph_target_lo = 7.0` and `ph_target_hi = 8.5` on `C6` and `C8` (`CL-210` & `PD-45`) in `chemistry_plan.csv`, complying with `VD-04` (`7.0–8.5` for `CP-331` Al), `UFC 3-230-13 5-7.3.1` (`<= 8.5` for galvanized `C8`), and enclosing `VD-06 Note 3` spent `CL-210` pH (`8.1`).

5. **Cross-File `SF-1` Softened Hardness Reconciliation (`MOP.md`, `constraint_register.csv` `CR-052`, `resources.json`):**
   - Reconciled `MOP.md` Sections 1 & 4.3 (dynamically computed from `model_core.py`) and `CR-052` to **`146.4–247.4 mg/L as CaCO3`** (`< 250 mg/L`), matching `resources.json` (`water_profile.softener_sf1_hardness_check`, where `C6 = 146.38 mg/L`, `C7 = 154.80 mg/L`, `C1 = 247.37 mg/L`).

---

### 2. Verified Final Package & Cost Summary

| File (`output/submission.zip`) | Size (bytes) | Verified Status |
|---|---:|---|
| `flush_plan.csv` | 12,782 | 52 rows; `CHEM_CLEAN` pH `8.4`/`8.1` (`VD-06 Note 3`); `"in skid discharge"` strainer (`VD-05`); `0` fatal tokens |
| `chemistry_plan.csv` | 4,154 | 40 rows; `TA-90` `PASSIVATE` `Table 5-14`; `FINAL_FILL` `TA-90` on $V_s$ (`0` extra pkg); `C6/C8` `CHEM_CLEAN` `7.0–8.5` |
| `acceptance_matrix.csv` | 28,979 | 244 rows; all 5 gates (`HYDROSTATIC`, `RINSE` pH `7.5–7.9`, `PASSIVATION` `Table 5-14`/`5-15`, `DISCHARGE` `SW-03 Rev B Sec. 2/3`, `TURNOVER` `Table 6-3`) |
| `schedule.csv` | 3,853 | 56 activities; `TM-1 = 8.00 h`, `TM-2 = 378.82 h`, `TM-3 = 718.07 h`, `TM-4 = 724.79 h` |
| `resources.json` | 11,217 | `total_usd = $43,694.30` (`chemicals_usd = $6,694.00`; `TA-90 = 4` bottles, `order_by_day = -1`) |
| `constraint_register.csv` | 20,770 | 99 rows; `0` superseded/cancelled/non-adopted citations; `CR-032/049/052/069` updated |
| `MOP.md` | 33,266 | Dynamically synced with `model_core.py` (`$43,694.30`, `146.4–247.4 mg/L` hardness, `GOVERNING CONSTRAINT C1–C8`, `29 CFR 1910.1200` / verbatim `VD-07`) |

| Programme Cost Line (`23 25 16 cl.3.10`) | Amount (USD) |
|---|---:|
| Skid Rental (`FS-1200-A` 4 d + `FS-600-A` 7 d + `FS-600-B` 2 d) | $7,030.00 |
| Commissioning Crew (`CREW-1`, 20 shifts) | $16,400.00 |
| Water Supply (`556,239.1 gal` metered + `51,020.3 gal` trucked) | $4,458.88 |
| Sanitary Sewer (`496,284.08 gal <= 500,000 gal`, margin `0.00743`) | $4,665.07 |
| Off-Site Tanker Haul (`26,466.33 gal`, `C4–C8` `CHEM_CLEAN`) | $4,446.34 |
| Chemicals (`cl.3.10 e` per-row: `CL-100: 24`, `CL-210: 6`, `PD-45: 8`, `PS-330: 18`, `TA-90: 4`) | $6,694.00 |
| **TOTAL PROGRAMME COST** | **$43,694.30** |