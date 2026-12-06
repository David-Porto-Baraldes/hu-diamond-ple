All five peer-review corrections have been applied to both `/filesystem/Halbray_Backfeed_Reply.docx` and OpenProject **Work Package #47**, and both deliverables have been re-verified.

---

### Deliverables & Verification Status

1. **Formal Reply Letter (Word):** `/filesystem/Halbray_Backfeed_Reply.docx`
   - **Verified:** `48,570 bytes`, valid OOXML header (`ooxml_header_ok: true`, `warning_count: 0` via `inspect_deliverables`), formatted across **5 evenly balanced pages** with zero orphan headings or spillover pages.
2. **OpenProject Work Package:** **Work Package #47** in **DER Program Backlog Review** (`project_id: 3`) — updated in place to match the revised letter 100%.
   - **Subject:** *Clear pre-PTO backfeed prerequisites for Halbray Field Solar Site 3 (PXA-2024-0002)*
   - **Type:** `Task` | **Priority:** `High` | **Status:** `New` | **Assignee:** `S. Rennick` (`user_id: 31`) | **Dates:** `2025-07-14` to `2025-07-29`

---

### Peer-Review Corrections Applied

1. **Corrected `NEC 2023 §336.10(9)` description (`Halbray_Backfeed_Reply.docx` §2.4; WP #47 Item 5):**
   - Clarified that `§336.12(2)` prohibits installing `Type TC` outside a raceway or cable tray except under `§336.10(7)` (`Type TC-ER` in qualifying industrial establishments transitioning from a cable tray) or `§336.10(9)` (one- and two-family dwelling units, `Type TC-ER-JP`) — neither of which applies here.
   - Separately noted that Article 725 Class 2 wiring methods cannot be used because each `48 V dc, 0.25 kW` (`250 W`, `5.21 A`) slew drive exceeds the **100 VA** Class 2 limit for `30–60 V dc` in `NEC Chapter 9, Table 11(B)` (requiring Chapter 3 / Class 1 wiring methods per `§724.46`).
2. **Corrected combiner panel label clause to `NEC 2023 §705.12(B)(3)(6)` (`Halbray_Backfeed_Reply.docx` §2.6 & Action Matrix Row 7; WP #47 Item 7):**
   - Replaced `§705.12(B)(3)(4)` with **`§705.12(B)(3)(6)`** for dedicated power-source-only combiner panels (`ACP-1`–`ACP-4`) requiring `"DO NOT ADD LOADS"` marking.
3. **Added `NEC 2023 §110.16(B)` arc-flash label verification on `CSB-1` (`Halbray_Backfeed_Reply.docx` §3.1, Action Matrix Row 8, §6; WP #47 Item 8):**
   - Flagged that `E-201 Rev B` (`Labels`) cites the superseded NEC 2020 four-field format (`nominal voltage, available fault current, clearing time, calculation date`), whereas **NEC 2023 `§110.16(B)`** (adopted by Township Ordinance 2024-03) requires service and feeder-supplied equipment rated $\ge 1,000\text{ A}$ to carry a permanent arc-flash label per applicable industry practice (`NFPA 70E 130.5(H)`: nominal voltage, arc-flash boundary, available incident energy and working distance or PPE category, and date applied), recalculated if `CSB-1`'s main breaker changes to `2,500 A`.
4. **Refined `NEC Table 450.3(A)` secondary OCPD basis (`Halbray_Backfeed_Reply.docx` §2.1; WP #47 Item 2):**
   - Clarified that a `2,500 A` secondary main breaker complies with `Table 450.3(A)` (transformers $>1,000\text{ V}$, $Z \le 6\%$, primary `150E` fuse at $137\% \le 300\%$) under either *Any Location* ($125\% \times 1,804\text{ A} = 2,255\text{ A} \rightarrow$ next higher standard rating `2,500 A` per Note 1) or *Supervised Locations Only* ($2,500\text{ A} / 1,804\text{ A} = 138.6\% \le 250\%$).
5. **Added `Informative Annex B Table B.2(7)` alongside `Table B.2(6)` (`Halbray_Backfeed_Reply.docx` §3.2 & Action Matrix Row 8; WP #47 Item 9):**
   - Cited both **`Table B.2(6)`** (6-duct banks) and **`Table B.2(7)`** (9-duct underground banks, Detail 4) alongside `§310.14(B)` Neher-McGrath engineering supervision for the 8-to-9-duct shared collection trench.

---

### Complete Summary of Determination & Prerequisites Before Backfeed (As of 07/14/2025)

**Determination:** Alleniom Utilities **cannot confirm July 29, 2025** for pre-PTO backfeed energization of Halbray Field Solar Site 3 (`PXA-2024-0002`, 2.3 MW ac, feeder `ALN-159`) on the current record.

| # | Issue / Record Source | Governing Basis | Required Action Before Energization | Responsible Party |
|---|---|---|---|---|
| **1** | No AHJ final approval on file (inspection booked `07/24/2025`) [`Permit EP-25-0418`; `CX-HB-03`] | Permit `EP-25-0418` (*"No permitted work shall be energized before final approval"*); Twp. Ord. 2024-03 (NEC 2023) | Remediate NEC items below, pass final inspection, and deliver written Final Approval to Alleniom Commissioning. | Tamsworth Electrical Constructors; Halbray; Kelloway Twp. Bldg. Dept. (G. Telford) |
| **2** | `CSB-1` `2,000 A` main breaker $< 2,075\text{ A}$ ($1.25 \times 1,660\text{ A}$); no 100%-rated assembly listing [`E-201`, `E-301 Rev B`] | NEC 2023 `§§690.8(B)(1), 690.9(B), 705.28(A), 705.30(B), 215.3, 240.6(A)`, `Table 450.3(A)`; `DPS-07 §§4.3, 5.2` | Replace with `2,500 A`, `800 V`, `65 kA` breaker + DPE coordination approval — **OR** submit UL 100%-rated assembly/breaker docs + revised `E-201`. | Tamsworth (R. Vance) & Halbray; Alleniom DPE (N. Achterberg, P.E.) if changed |
| **3** | `2 kV Type USE-2` used aboveground in RMC for 12 inverter AC circuits on `SK-1`–`SK-4` [`E-301 Rev B`] | NEC 2023 `§338.12(B)(2)`, `Table 310.4(A)`, `§690.31(C)(1)` | Replace with aboveground-listed `2 kV` conductors (`RHW-2` / `XHHW-2`) — **OR** verify dual-listed `RHW-2/USE-2` jacket markings + revised `E-301`. | Tamsworth Electrical Constructors |
| **4** | `AUX-1` & `TC-1`–`TC-8` mounted outdoors on green-enamel steel strut [`E-202 Rev B`] | NEC 2023 `§300.6(A)(1)` | Replace strut & hardware with hot-dip galvanized, stainless, or aluminum outdoor supports + revised `E-202`. | Tamsworth Electrical Constructors |
| **5** | 96 tracker drives (`48 V dc, 0.25 kW = 250 W > 100 VA`) wired in exposed plain `Type TC` along piles [`E-203 Rev B`] | NEC 2023 `§§336.10(4)/(7)/(9), 336.12(1)–(2), 310.10(D), 724.46`; `Ch. 9 Table 11(B)` | Enclose `Type TC` in approved outdoor raceway/tray — **OR** replace with outdoor sunlight-resistant Chapter 3 method (`TC-ER` per `§336.10(7)`, jacketed `MC`, or conduit) + revised `E-203`. | Tamsworth Electrical Constructors |
| **6** | `AUX-1` `100 A` MLO panelboard with 8 branch breakers (`> 6` max) at remote rack; missing rack bond, branch schedule & `800 V` docs [`E-201`, `E-202 Rev B`] | NEC 2023 `§§225.31–225.33(A), 250.32(A), 210.6(E), 110.3(B)` | Install single `800 V` main disconnect ($\ge 65\text{ kA}$ SCCR) at/ahead of `AUX-1`; confirm `§250.32(A)` grounding bond; schedule branch conductors on `E-202`; submit `800 V` UL listings & qualified-person maintenance confirmation. | Tamsworth & Halbray Community Solar |
| **7** | Missing `CSB-1` multi-source label & site directory plaques; `AD-1`–`AD-4` mislabeled as PV system disconnect [`E-201`, `E-301 Rev B`] | NEC 2023 `§§705.12(B)(3)(3), 705.12(B)(3)(6), 705.10, 690.13(B)/(D), 690.15` | Apply `§705.12(B)(3)(3)` label on `CSB-1` (verify `§705.12(B)(3)(6)` `"DO NOT ADD LOADS"` labels on `ACP-1`–`4`); add `§705.10` plaques at `CSB-1` & `PSW-1`; mark grouped `CSB-1` disconnect as PV system disconnect & `AD-1`–`4` as skid AC disconnects. | Tamsworth Electrical Constructors |
| **8** | Missing `CSB-1` GFPE & `§240.87` field test records; NEC 2023 `§110.16(B)` arc-flash label check; 8-duct trench ampacity / EGC calc; HDPE sweep check [`E-201`, `E-301 Rev B`] | NEC 2023 `§§215.10, 230.95(C), 240.13, 240.87(A)–(C), 110.16(B)`, `§310.14(B)` / `Annex B Tables B.2(6)–(7)`, `§250.122(B)`, `§353.12(1)` | Submit signed `CSB-1` GFPE & `§240.87` primary-injection test records; confirm/update `CSB-1` arc-flash label per `§110.16(B)` (`NFPA 70E`); submit stamped 8-duct ampacity & `§250.122(B)` EGC calc; confirm zero exposed aboveground HDPE at skid pads. | Tamsworth Electrical Constructors (R. Vance) |

- **Items Complete / Under Separate Review / Deferred to PTO:** `ISA-Halbray-Field-Site-3` (11/18/2024) and revenue meter `RM-0002` (07/08/2025) are complete. The utility RTU (accepted 07/02/2025), POI recloser acceptance (07/07/2025), POI recloser settings & protection coordination study (06/16/2025 — subject only to DPE confirmation if `CSB-1`'s main breaker changes), backfeed switching order, queue position, and SIS conditions remain under separate review. Witness-test determination (`ENG-PRC-014 §4.1–§4.3`) and SOC live-telemetry confirmation (`TCS-02 §5`) apply at the subsequent PTO request, and all twelve inverters must remain disabled throughout any pre-PTO backfeed.