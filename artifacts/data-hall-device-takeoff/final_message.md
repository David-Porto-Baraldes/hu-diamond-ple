The electrical device takeoff and priced bill of materials for **Meridian Data Center — Phase 1, Data Hall 1 (`ec_0205_d100`)** is complete, verified against all drawings, addenda, specifications, catalogue data, and pricing rules, and written identically to both deliverable paths with **`0` validation warnings** from `inspect_deliverables`:

- **Primary Deliverable**: `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip` (`14,901` bytes, `sha256: 12b3b12d9481`, regular file, `0` warnings)
- **Root-Relative Mirror**: `/filesystem/output/submission.zip` (`14,901` bytes, `sha256: 12b3b12d9481`, regular file, `0` warnings)

Each archive contains all five required files:
1. `takeoff.csv` (`1,010` bytes) — 17 legend type marks (`242` total scheduled devices across `15` active marks; `R8 = 0`, `F6 = 0`; verbatim `E-002` descriptions)
2. `locations.csv` (`3,523` bytes) — 141 rows aggregated by `(sheet, type_mark, grid_bay, condition)` across `E-201`–`E-204`, `E-211`, and `E-231`–`E-233` (`sum = 242`)
3. `bom.csv` (`9,364` bytes) — 83 `ATTRIBUTION` rows across all 32 active `(type_mark, condition)` pairs + 17 `(PURCHASE)/(STOCK)` rows across 17 used catalogue items, with 100% verbatim descriptions from `product_data/device_catalogue_2026.md`
4. `register.csv` (`5,947` bytes) — exact 5-column schema (`family,document,clause,value,how_satisfied`) covering all 23 clauses (`E-01`–`E-22`, including `E-04b`) against active governing project documents only
5. `basis.md` (`26,098` bytes) — complete Basis of Estimate covering conventions `C1`–`C9`, governing issue (`ADD-02` dated `2026-08-07` over Rev 2 `2026-07-27`), both unresolved symbols, exact sheet count matrix reconciled with `locations.csv`, condition split, complete `E-002` mounting height schedule and measurement-to-centre rule (`UFGS 26 20 00` §3.1.10), assemblies and compliance notes (`300 mm (12 inch)` separation per `UFC 3-520-01` §3-6.1 / `07 84 00` §3.1 / `26 05 33` §2.4; absent catalogue while-in-use hood; Division 23 `D1` exclusion), spare-stock/carton method, and Basket Total

---

### Executive Summary of Verified Quantities & Pricing

| Metric | Verified Result |
|---|---:|
| Total Scheduled Devices (`15` active type marks) | **242** (`196` drawn post-`ADD-02` + `46` keyed-note) |
| Zero-Instance Legend Marks (`C4`, `E-03`) | `R8 = 0`, `F6 = 0` |
| Unresolved Unscheduled Symbols Excluded (`C3`, `E-04`, `E-04b`) | **2** (`E-232` Det 9 Bay `A4`; `E-233` Det 13 Bay `C4`) |
| Per-Sheet Totals (`E-201`–`E-204`, `E-211`, `E-231`–`E-233`) | `42, 39, 15, 15, 71, 22, 18, 20` (**`242`**) |
| Keyed-Note Censuses (`C5`, `E-06`) | `<1>`: `8 F1` (`DRY-MASONRY`); `<2>`: `28 R5` (`DRY-STUD`, 28 CRAHs); `<3>`: `6 R7` (`ACCESS-FLOOR`, 6 PDUs); `<4>`: `4 F1` (`2 RATED-2HR`, `2 DRY-STUD`, 4 egress doors) |
| Addendum No. 02 Net Change (`C6`, `E-07`) | Grid Bay `A1` on `E-201`: `-4 R1` (`-2 DRY-MASONRY`, `-2 RATED-2HR`), `+2 R2` (`+2 DRY-MASONRY`) |
| **Basket Total (`ATTRIBUTION` rows — Required Work)** | **`$17,933.05`** (all 17 items in Band 2; `$0.00` cent variance per `E-20`/`E-21`) |
| Purchase Order Value (`(PURCHASE)/(STOCK)` rows) | **`$21,116.30`** (`ceil(1.05 * Q_req)` rounded up to whole cartons of `1`, `10`, or `25` per `E-18`/`E-19`) |
| Deliverable Telemetry (`inspect_deliverables`) | **0 warnings** across both zip paths |