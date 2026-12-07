The automated telemetry warning has been resolved: the identical, fully verified archive is now stored as a regular file at both deliverable paths and verified via `inspect_deliverables` with **0 warnings**.

---

### 1. Verified Deliverable Paths & Integrity

- **Primary task path:** `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip` (`29,314 bytes`, SHA-256 prefix `b0136c5eb29e`, `0` warnings)
- **Workspace root path:** `/filesystem/output/submission.zip` (`29,314 bytes`, SHA-256 prefix `b0136c5eb29e`, `0` warnings)
- **Archive contents (7 files):**
  1. `flush_plan.csv` (`52` rows — 8 circuits $\times$ 6 active stages + 4 required `HYDRO` rows for `C3, C5, C6, C7`)
  2. `chemistry_plan.csv` (`40` rows — `CL-100`, `CL-210`, `PD-45`, `PS-330`, `TA-90` dosed on $V_s$)
  3. `acceptance_matrix.csv` (`245` rows — mandatory `23 25 16 cl. 1.5` gates `RINSE`, `PASSIVATION`, `DISCHARGE` at `MH-14`, and `TURNOVER` for all 8 circuits, plus `HYDRO` and `INITIAL_FLUSH`)
  4. `schedule.csv` (`63` rows — exact duration and water reconciliation with `flush_plan.csv`, zero skid/crew/power/water overlaps)
  5. `resources.json` (`skid_assignment`, `water_profile`, `discharge_profile`, `power_check`, `chemical_orders`, `cost.total_usd = 44218.90`)
  6. `constraint_register.csv` (`142` atomic rows citing strictly active/adopted documents only; zero superseded/cancelled/non-adopted citations; $\le 6$ numbers per row)
  7. `MOP.md` (`31,281 bytes` — execution narrative, verbatim `GOVERNING CONSTRAINT C1`–`C8` declarations per `23 25 16 cl. 1.6`, `FINAL_FILL` unbypassed equipment $\Delta P$ verification, conflict/defect register, excluded-document log, and `29 CFR 1910.1200` / `VD-07` safety plan)

---

### 2. Final Programme Engineering & Cost Summary

- **Hydraulics & Protection:** Flushing flows satisfy `23 25 16 cl. 3.2–3.4` (`v >= 4.0 ft/s` on `C2`–`C6`, `v >= 3.28 ft/s` on `C1, C7, C8`, `h_req <= h_avail`, `ST-601 dP = 10.01 <= 25 ft` on `C8`). `FINAL_FILL` runs on `FS-600-A` (30 kW) with all bypasses removed at verified reduced flows (`C1`–`C3: 400 gpm`, `C4`–`C6: 250 gpm`, `C7: 200 gpm`, `C8: 155 gpm`), keeping every in-service component strictly within `M-602 Note 2` Max Allowable Pressure Drops (`h_req <= h_avail`, head margins `0.313`–`0.604`). All skids use `VD-05`'s **40-mesh (380-micron)** temporary basket strainer (removed at `TM-4`), supplemented on `C4`–`C6` by contractor-furnished **50-micron** fine polishing filtration (`23 25 16 cl. 3.10 f`).
- **Chemistry, Softener `SF-1` & Turnover:** **Polysilicate-Azole** (`PS-330` `40.5 -> 80.5 ppm SiO2`, `TA-90` `10.0 -> 11.0 ppm TTA` on copper-bearing `C4`–`C7`, `CL-100` on `C1`–`C5, C7`, neutral `CL-210` on `C6, C8`, `PD-45` `4.5 ppm` active polymer, 14-day hold, **`RETAIN_AND_TOP_UP`**). Rinse-day `SV-2` softening (Days 8–12, peak `5,200 <= 5,225 gal/day`) achieves standing closed-loop hardness `231.4–245.8 mg/L < 250 mg/L` across all 8 circuits.
- **Water, Effluent & Governing Constraint:** 7-link cascade `C1 -> C5 -> C3 -> C4 -> C8 -> C2 -> C6 -> C7` saves `38,265.60 gal`. Total water draw = `607,259.38 gal` (`544,724.21` metered + `62,535.20` trucked; `SI-04` outage Days 2, 3, and 6 completely idle; daily water margin $\ge 0.0100$ on every active day). Sanitary sewer discharge at `MH-14` = **`496,284.08 gal`** vs. `500,000 gal` `SW-03 Rev B` cap (**governing constraint on all 8 circuits, margin `0.0074`**); copper/zinc-bearing `CHEM_CLEAN` batches (`C4`–`C8`, `26,466.33 gal`) routed to off-site tanker `HAUL`.
- **Schedule & Optimized Total Cost:** `TM-1 = 100.00 h` (`Day 4 <= 144 h`), `TM-2 = 306.90 h` (`Day 12 <= 528 h`), `TM-3 = 647.68 h` (`Day 26 <= 1,056 h`), `TM-4 = 652.80 h` (`Day 27 <= 1,128 h`). Fleet hire (`FS-1200-A` 4d, `FS-600-A` 7d, `FS-600-B` 2d = `$7,030.00`), commissioning crew (`20` shifts = `$16,400.00`), water (`$4,615.49`), sewer + haul (`$9,111.41`), and chemicals (`$7,062.00`) total **`$44,218.90`**.