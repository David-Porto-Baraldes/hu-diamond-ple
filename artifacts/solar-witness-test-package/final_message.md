The municipal commissioning witness-test scope and scheduling package and the System Operations Center (SOC) Permission-to-Operate (PTO) release assessment as of **07/14/2025** have been completed, reconciled across all commissioning checklists, OpenProject case tracking, the DER Program commissioning wiki, and governing standards, and filed to the Program Office's municipal commissioning folder in the document store.

---

### 1. Deliverable & Case-Tracking Actions Completed

- **Word Document Filed in Document Store (Nextcloud):**
  - `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` (`64,634` bytes, valid OOXML, SHA-256 `21beee56f5e9…`, 0 validation warnings; identical copy also saved at `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`)
- **OpenProject Case Tracking (`Project 3 — DER Program Backlog Review`):**
  - **Witness-Test Scheduling Items Logged (3 tasks, High priority, assigned to Evan Solberg, Milestone `League Response` due `2025-08-15`, linked to WP #45):**
    1. **WP #47** (Relation #10 → WP #45): *Schedule on-site witness test — Holcott Public Library Array (510 kW, Selvix SV-720)*
    2. **WP #48** (Relation #8 → WP #45): *Schedule on-site witness test — Lockmere Middle School Array (720 kW, PXA-2024-0793, Selvix SV-720)*
    3. **WP #49** (Relation #9 → WP #45): *Schedule on-site witness test — Darnwick Elementary School Array (640 kW, Arvexa PV-750)*
  - **Batch Determination Recorded on Case:** Full batch determination (scope, CEL-2025-Q2 carriage calls, waiver authority reservation, SOC release determination, cross-referenced scheduling WP IDs, and package path) logged as Activity #62 on **WP #45**.
  - **Case Closed:** After verifying 1-to-1 agreement between the three non-carried arrays named in `Municipal_Witness_Test_Package.docx` and the three linked scheduling items (**WP #47, WP #48, WP #49**), **WP #45** (*Process the municipal witness-test waiver batch*) was closed (`status: Closed`, `done_ratio: 100%`).

---

### 2. Batch Scope & CEL-2025-Q2 Carriage Determinations (As of 07/14/2025)

Governing references: **ENG-PRC-014 Rev 3** (effective `04/30/2025`), **CEL-2025-Q2** (published `04/30/2025`, superseding **CEL-2024-Q4** published `10/31/2024`), **DIS-01 Rev 4** (`03/01/2024`), **TCS-02 Rev 1** (`06/01/2021`), **DPS-07 Rev 2** (`09/15/2023`), APUC Tariff Vol. III **§12**, and **IEEE 1547-2018 / IEEE 1547.1**.

| Municipal Array (Host · Capacity · App ID) | Scope on 07/14/2025 | Actually Installed Inverter (vs. Checklist) | CEL-2025-Q2 Carriage Call & Basis | Waiver / Witness-Test Determination | Live Telemetry (`TCS-02 §5`) | SOC Release on 07/14/2025 |
|---|---|---|---|---|---|---|
| **Cravenwood High School** (Cravenwood CSD · 860 kW · `PXA-2024-0779` · `COMM-CK-CRV-HS-01`) | **IN SCOPE** | **Solmery Power SM-215K-3P** (4 × 215 kW; matches checklist) | **CARRIED** — `CEL-2025-Q2`, `Inverters` tab, **Row 6** (215 kW, UL 1741-SB, eff. `11/18/2024`) | **Waiver-eligible** (`ENG-PRC-014 §3, §4.1`). Written waiver disposition stays with Standards Engineering. | **PENDING** — RTU/SCADA not installed (`§5.1–5.4`) | **NO** — Blocked by `TCS-02 §5` (no RTU/telemetry) & pending SE waiver (`§4.3`) |
| **Marden Falls WRF** (City of Marden Falls · 980 kW · `DER-CX-2025-0624-MFWRF`) | **IN SCOPE** | **Solmery Power SM-245K-3P** (4 × 245 kW; matches checklist) | **CARRIED** — `CEL-2025-Q2`, `Inverters` tab, **Row 7** (245 kW, UL 1741-SB, eff. `01/27/2025`) | **Waiver-eligible** (`ENG-PRC-014 §3, §4.1`). Written waiver disposition stays with Standards Engineering. | **PASS** — Utility RTU installed & SOC verified end-to-end (`06/24/2025`) | **NO (on 07/14/2025)** — Pending SE written waiver (`§4.3`) & CoC check. **Sole array ready for immediate SOC release upon SE signature.** |
| **Darnwick Elementary** (Darnwick CSD · 640 kW · `COMM-CHK-DARN-ELEM`) | **IN SCOPE** | **Arvexa PV-750** (matches checklist) | **NOT CARRIED** — Absent from both `CEL-2025-Q2` and superseded `CEL-2024-Q4` | **WITNESS TEST REQUIRED** prior to PTO (`ENG-PRC-014 §3, §4.1–§4.2`). **WP #49** | **PENDING** — RTU not allocated (`§5.1–5.4`) | **NO** — Blocked by mandatory witness test (`§4.2–§4.3`) & `TCS-02 §5` |
| **Holcott Public Library** (Town of Holcott · 510 kW · `CX-HOL-LIB-01`) | **IN SCOPE** | **Selvix SV-720** (checklist footnote cites superseded `CEL-2024-Q4`) | **NOT CARRIED** — Delisted after `CEL-2024-Q4` Row 29 (`10/31/2024`); not on `CEL-2025-Q2` | **WITNESS TEST REQUIRED** prior to PTO (`ENG-PRC-014 §3` Cor. 1, 3, 4, 5; `§4.1–§4.2`). **WP #47** | **PENDING** — RTU & backhaul not installed (`§E-1, E-2, E-4`) | **NO** — Blocked by mandatory witness test (`§4.2–§4.3`) & `TCS-02 §5` |
| **Lockmere Middle School** (Lockmere CSD · 720 kW · `PXA-2024-0793` · `COMM-LKM-MS-2025-06` stale) | **IN SCOPE** | **Selvix SV-720** *(substituted on site after checklist per Wiki Comment #15; stale checklist lists 4 × Torvane TE-180K)* | **NOT CARRIED** — Installed `Selvix SV-720` was delisted after `CEL-2024-Q4` Row 29 and is not on `CEL-2025-Q2` | **WITNESS TEST REQUIRED** prior to PTO (re-commissioning per `ENG-PRC-014 §2, §3, §4.1–§4.2`). **WP #48** | **RE-VERIFY** — `RTU-LKM-171-04` verified `06/17/2025` for 4×TE-180K; must re-verify for `SV-720` | **NO** — Blocked by mandatory witness test (`§4.2–§4.3`), stale checklist & SCADA re-check |
| **Tresbay Community Center** (Town of Tresbay · 560 kW · `PXA-2025-0061` · `COMM-2025-TRB-01`) | **OUT OF SCOPE** *(withdrew `07/09/2025` per WP #45)* | Vexlar Energy VX-140C *(per `06/18/2025` checklist; withdrawn)* | **N/A — OUT OF SCOPE** *(note: `VX-140C` is on `CEL-2025-Q2` Row 18, but request withdrawn)* | **Out of Scope — Withdrawn** (no waiver disposition or scheduling item) | Pending (withdrawn) | **NO** — Excluded (withdrawn `07/09/2025`) |

---

### 3. Witness-Test Scope & Scheduling Package Summary (Darnwick, Holcott, Lockmere)

- **Required Tests & Governing Basis (`ENG-PRC-014 Rev 3 §4.2`; `IEEE 1547.1`; `DIS-01 Rev 4 §5 Table 5-1 & §6`; `DPS-07 Rev 2 §6.2`):**
  1. **Equipment Identity, Nameplate & Firmware Verification** (including reconciling Darnwick's `640 kW` vs. `Arvexa PV-750` and Holcott's `510 kW` vs. `Selvix SV-720` ratings per `DIS-01 Rev 4 §3.1/§3.6`, and confirming Lockmere's substituted `Selvix SV-720`).
  2. **Protective-Function Trip Tests** — ANSI `27/59` under/overvoltage, `81U/81O` under/overfrequency, reconnect timing/window, and dedicated relay / DER breaker / POI recloser interlock checks (specifically Lockmere's `27/59`, `81U/81O`, `25`, `32`, DER breaker trip from inverter aux relay, and POI recloser reclose-block interlock per `DPS-07 §6.2`; Holcott's relay/overcurrent coordination; Darnwick's inverter internal protection).
  3. **Anti-Islanding Function Test** (`IEEE 1547.1` open-utility cease-to-energize `≤ 2.0 s`).
  4. **Voltage & Frequency Ride-Through Verifications** (`IEEE 1547-2018` Category II / approved site settings profile).
  5. **Post-Substitution RTU/SCADA Verification (Lockmere — `TCS-02 §3.6, §5, §6.1`):** Re-verify live SCADA mapping on `RTU-LKM-171-04` for the single substituted `Selvix SV-720` (replacing prior 4-block `TE-180K` mapping).
- **Performer & Witness (`ENG-PRC-014 Rev 3 §4.2–§4.3`):**
  - **Performs:** Customer / host municipality or school district and its EPC / qualified commissioning agent (supplies written test plan, calibrated test instrumentation, and qualified personnel to operate the equipment).
  - **Witnesses & Dispositions:** Alleniom Utilities witness engineer (Standards Engineering / DER Field Engineering) observes, records instrument IDs/measured values/pass-fail dispositions per test point, and signs/dates the witness test record. Commissioning Coordinator schedules earliest mutually available date. **No post-PTO deferral or conditional PTO is permitted (`§4.2`).**
- **Required on File First (Pre-Test Prerequisites):**
  - Accepted customer/commissioning-agent written `IEEE 1547.1` test plan, instrument calibration certificates, and qualified-operator credentials (`ENG-PRC-014 §4.2`).
  - Corrected commissioning checklists re-marked **"Witness test required"** citing `CEL-2025-Q2` (`§4.1, §4.3`), plus closure of pending Field Services Supervisor sign-off at Holcott.
  - Approved protection settings sheets & coordination studies; manufacturer documentation / factory test reports (`§4.3`); and `DIS-01 §3.6` UL 1741/UL 3141 PCS certification + Control Narrative if a controlled operating limit below inverter rating is relied upon at Darnwick or Holcott.
  - **Lockmere-specific pre-test record requirements:** Revised commissioning checklist replacing stale `COMM-LKM-MS-2025-06`, updated as-built single-line diagram, revised approved settings sheet, ISA equipment-substitution change-order documentation (`DIS-01 Rev 4 §7`, same `720 kW` nameplate), and updated SCADA point map for `RTU-LKM-171-04`.
- **Scheduling Prioritization Ahead of 08/15/2025:** Schedule **Lockmere Middle School (WP #48)** as Priority 1 because its utility-owned RTU is already installed (providing a direct path to PTO prior to `08/15/2025` once witness testing passes and SCADA is re-verified), followed by **Darnwick Elementary (WP #49)** and **Holcott Public Library (WP #47)** to close their witness-test gates ahead of RTU delivery.

---

### 4. SOC PTO Release List (As of 07/14/2025) & Key Cross-Document Audit Findings

- **Arrays SOC Can Be Asked to Release as the Record Stands on 07/14/2025: NONE (`0` arrays).**
  - **Marden Falls WRF (`980 kW`)** is the **sole array** whose field commissioning and live utility RTU/SCADA telemetry (`TCS-02 §5`) are already complete; it is held on `07/14/2025` solely because Standards Engineering's written waiver disposition is still pending (`ENG-PRC-014 Rev 3 §4.1 & §4.3` — waiver authority remains strictly with Standards Engineering). Immediately upon Standards Engineering signing and filing the written waiver disposition (recommended prior to `07/31/2025` before `CEL-2025-Q3` publication) and confirming the manufacturer certificate of conformance / factory test report on file (`§4.3`), Marden Falls WRF can be immediately submitted to SOC (Lena Kovalchuk) for real-time SCADA check (`TCS-02 §5`) and PTO release before the `08/15/2025` League response.
- **Cross-Document Discrepancies & Governance Watch Items Flagged in the Package:**
  1. **Lockmere Post-Checklist Substitution:** Wiki Comment #15 (`Selvix SV-720` installed) contradicts the stale `06/18/2025` PDF checklist (`4 × Torvane TE-180K`).
  2. **Internal Citation Drift (`ENG-PRC-014 Rev 3 §4.2`):** Cites `DIS-01 Rev 4 §6` ("Monitoring and Control") for protective-function trip, anti-islanding, and ride-through tests, whereas those protective requirements reside in `DIS-01 Rev 4 §5 Table 5-1` (`IEEE 1547-2018` cl. 4) and `DPS-07 Rev 2 §6.2`; flagged for Standards Engineering editorial cleanup.
  3. **RTU Pipeline Omission (`DER-EQP-COMPL` / `OG-17`):** Cravenwood High (`860 kW`), Darnwick Elementary (`640 kW`), and Holcott Public Library (`510 kW`) are construction-complete `≥500 kW` sites with pending RTUs, yet none of the three appears on `Completed_Sites_Awaiting_Equipment.xlsx` (`DER-EQP-COMPL Rev 3`, `07/14/2025`) or `SOC_PTO_Hold_Log.xlsx`; flagged for an immediate `OG-17 §3` addendum with the DER Program Office and SCADA/EMS Engineering (Marcus Deele).
  4. **Nameplate / Metadata Items:** Cravenwood wiki summary lists `850 kW` vs. signed checklist `860 kW` (`4 × 215 kW`); Cravenwood District representative signature in Section 8 is blank; `CEL-2025-Q3` is scheduled `07/31/2025` (requiring re-verification if waivers are signed on/after that date per `ENG-PRC-014 §3` Corollary 1).