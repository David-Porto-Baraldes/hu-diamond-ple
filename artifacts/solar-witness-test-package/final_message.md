The peer-review finding has been resolved across all deliverables and case-tracking records, and every deliverable has been re-verified.

---

### Peer-Review Fix Applied & Verified
- **Issue Resolved:** Replaced `p.ashworth@lockmerecsd.org` with `lockmerecsd.org` (matching `Checklist_Lockmere_Middle.pdf` verbatim: `P. Ashworth, Facilities Director — (612) 555-0708 · lockmerecsd.org`) in:
  1. `Municipal_Witness_Test_Package.docx`, Section 5.2.3 (`Lockmere Middle School Array — Witness-Test Scope & Scheduling Sheet`, row `Customer / Site Address`), rebuilt and re-uploaded to Nextcloud `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` and synchronized with `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`.
  2. OpenProject Project 3 (`DER Program Backlog Review`), **WP #47** description (`Customer / Host` line updated to `(Contact: P. Ashworth, Facilities Director, (612) 555-0708 · lockmerecsd.org)`).
- **Verification:**
  - Confirmed zero occurrences of `p.ashworth@lockmerecsd.org` remain in either `Municipal_Witness_Test_Package.docx` or WP #47.
  - Confirmed byte-for-byte SHA-256 parity (`120509b54c86f982b139ac1de8386a866f1191b262f7303ebcc9858496012eaa`, 62,772 bytes) across the local mirror and Nextcloud round-trip download.
  - Confirmed `inspect_deliverables` passed (`ooxml_header_ok: true`, `warning_count: 0`, 15 rendered PDF pages with 0 margin/layout warnings).
  - Confirmed all other scope determinations, `CEL-2025-Q2` carriage calls, witness-test requirements, SOC release determinations, and OpenProject WP #45/#47/#48/#49 records remain intact and reconciled.

---

### 1. Deliverables Filed & Verified
- **Document Store (Nextcloud):** `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` (62,772 bytes; SHA-256 `120509b54c86...`; MIME `application/vnd.openxmlformats-officedocument.wordprocessingml.document`).
- **Local Mirror:** `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` (`inspect_deliverables`: `ooxml_header_ok: true`, `warning_count: 0`).

---

### 2. Batch Scope as of 07/14/2025
Auditing all six submitted municipal commissioning checklists (`Checklist_Cravenwood_High.pdf` through `Checklist_Tresbay_Community_Center.pdf`), OpenProject Project 3 (**WP #45**), and the DER Program Commissioning Wiki (Pages 9–14 and Comments #12, #13, and #15) establishes:
- **IN SCOPE (5 arrays):**
  1. **Cravenwood High School Array** (860 kW AC, `PXA-2024-0779`, `COMM-CK-CRV-HS-01`)
  2. **Darnwick Elementary School Array** (640 kW AC, `COMM-CHK-DARN-ELEM`)
  3. **Holcott Public Library Array** (510 kW AC, `CX-HOL-LIB-01`)
  4. **Lockmere Middle School Array** (720 kW AC, `PXA-2024-0793`, `COMM-LKM-MS-2025-06`)
  5. **Marden Falls Water Reclamation Facility Array** (980 kW AC, `DER-CX-2025-0624-MFWRF`)
- **OUT OF SCOPE (1 array):**
  - **Tresbay Community Center Array** (560 kW AC, `PXA-2025-0061`, `COMM-2025-TRB-01`) — **Withdrew its request on 07/09/2025** per OpenProject WP #45, prior to the 07/14/2025 record cutoff.

---

### 3. CEL-2025-Q2 Carriage & Eligibility Determinations (`CEL-2025-Q2`, Published 04/30/2025)
Per **`ENG-PRC-014 Rev 3`** (*DER Witness Test & Waiver Procedure*, eff. 04/30/2025, §2, §3 Corollaries 1–5, and §4.1), waiver eligibility requires every inverter/PCS **actually installed at the facility** to appear in the body of the **current** CEL edition (`CEL-2025-Q2`, superseding `CEL-2024-Q4`). **The waiver disposition itself stays exclusively with Standards Engineering (`ENG-PRC-014 §4.1`) and is not made in this package.**

| Facility (App ID / Checklist) | AC Rating | Actually Installed Inverter | `CEL-2025-Q2` Carriage Call & Reference | Eligibility Call (`ENG-PRC-014 Rev 3`) | OpenProject Item |
|---|---:|---|---|---|---|
| **Cravenwood High School** (`PXA-2024-0779`, `COMM-CK-CRV-HS-01`) | 860 kW | Solmery Power `SM-215K-3P` (4 × 215 kW) | **CARRIED** — `Inverters` Row 6 (`UL 1741-SB`, eff. 11/18/2024) | **Waiver Eligible** — referred to Standards Engineering for written disposition | None (WP #45 record) |
| **Marden Falls WRF** (`DER-CX-2025-0624-MFWRF`) | 980 kW | Solmery Power `SM-245K-3P` (4 × 245 kW) | **CARRIED** — `Inverters` Row 7 (`UL 1741-SB`, eff. 01/27/2025) | **Waiver Eligible** — referred to Standards Engineering for written disposition | None (WP #45 record) |
| **Darnwick Elementary School** (`COMM-CHK-DARN-ELEM`) | 640 kW | Arvexa `PV-750` | **NOT CARRIED** — unlisted on `CEL-2025-Q2` and `CEL-2024-Q4` | **Ineligible — On-Site Witness Test Required** (batch copy-forward pre-mark overturned per §3 & §4.1) | **WP #49** (linked to #45) |
| **Holcott Public Library** (`CX-HOL-LIB-01`) | 510 kW | Selvix `SV-720` | **NOT CARRIED** — superseded `CEL-2024-Q4` Row 29 only; **delisted 04/30/2025** | **Ineligible — On-Site Witness Test Required** (prior-edition listing & footnote confer zero eligibility per §3 Cor. 1, 3, 4, 5) | **WP #48** (linked to #45) |
| **Lockmere Middle School** (`PXA-2024-0793`, `COMM-LKM-MS-2025-06`) | 720 kW | **Selvix `SV-720`** *(substituted on site post-checklist per Wiki Comment #15; stale checklist shows 4 × Torvane `TE-180K`)* | **NOT CARRIED** — `Selvix SV-720` delisted 04/30/2025 (`CEL-2024-Q4` Row 29 only); actual installed unit governs (§3 Cor. 2) | **Ineligible — On-Site Witness Test & Re-Commissioning Required** (§2, §3 Cor. 1–5, §4.1–§4.2) | **WP #47** (linked to #45) |

---

### 4. Witness-Test Scope & Scheduling Summary (WP #47, #48, #49)
- **Required Tests & Basis (`ENG-PRC-014 Rev 3 §4.2`, `IEEE 1547.1`, `DIS-01 Rev 4 §5 Table 5-1 & §6`, `DPS-07 Rev 2 §6.2`, `TCS-02 §3.6 & §6.1`):** Protective-function trip tests (ANSI 27/59, 81U/81O, reconnect timing, relay/DER breaker trip — plus 25/32 and POI recloser reclose-block interface per `DPS-07 §6.2` at Lockmere), IEEE 1547.1 anti-islanding test (`≤ 2.0 s`), IEEE 1547-2018 Category II voltage/frequency ride-through verifications, and post-substitution SCADA/RTU telemetry point re-verification on `RTU-LKM-171-04` at Lockmere (`TCS-02 §3.6 & §6.1`).
- **Who Performs, Schedules & Witnesses (`ENG-PRC-014 Rev 3 §4.2–§4.3`):** Performed by the customer or customer's commissioning agent (supplies written test plan, calibrated instrumentation, qualified operating personnel); scheduled by the DER Program Commissioning Coordinator (Lockmere prioritized first because its RTU is already installed); witnessed, recorded, and dispositioned by an Alleniom Utilities Witness Engineer (with Distribution Protection Engineering / Field Services witnessing `DPS-07 §6.2` interfaces where applicable).
- **What Must Be on File First:** Accepted written witness test plan, calibrated instrumentation certificates/IDs, qualified operator confirmation, updated commissioning checklists citing `CEL-2025-Q2` and marked `"witness test required"`, approved written protection settings & single-line diagram, manufacturer conformance/factory test evidence, scheduling correspondence, plus site-specific prerequisites (**Lockmere:** revised checklist Rev 1, `DIS-01 §7` ISA change order, written Distribution Protection re-approval under `DPS-07 §5.5`; **Darnwick:** Application ID, EPC of record, Arvexa `PV-750` UL 1741/IEEE 1547 conformance package; **Holcott:** Field Services Supervisor sign-off, App ID, `DIS-01 §3.1/§3.6` clarification of 510 kW nameplate vs. 720 kW inverter rating). Prior to PTO, signed §4.3 witness-test Pass record and SOC Shift Supervisor live RTU/SCADA confirmation (`TCS-02 §5`) are mandatory; no post-PTO deferral or conditional PTO is permitted.

---

### 5. SOC Release List as the Record Stands at 07/14/2025 (Before 08/15/2025 League Response)
- **Arrays SOC Can Be Asked to Release Today (07/14/2025 on Existing File): NONE (0 of 5 in-scope arrays)** — `ENG-PRC-014 Rev 3 §4.3` prohibits SOC from issuing PTO without either a signed Standards Engineering written waiver disposition or a signed witness-test disposition, and no waiver disposition has yet been signed.
- **Sole Immediate Release Candidate Upon Standards Engineering Waiver Sign-Off (Prior to 08/15/2025): Marden Falls Water Reclamation Facility (980 kW)** — the only array with live `TCS-02 §5` utility RTU/SCADA telemetry and all field items marked Pass (`DER-CX-2025-0624-MFWRF`) alongside `CEL-2025-Q2` carriage (Row 7).
- **Remaining 4 In-Scope Arrays Held:** Cravenwood High School (blocked by `TCS-02 §5` pending RTU + unsigned SE waiver), Lockmere Middle School (blocked by mandatory witness test **WP #47** + post-swap SCADA re-check — highest-priority witness-test target because RTU is installed), Darnwick Elementary (**WP #49** + unallocated RTU), and Holcott Public Library (**WP #48** + unallocated RTU).

---

### 6. OpenProject Case Tracking Verification
- **Project 3 (`DER Program Backlog Review`, Version: `League Response`, Due `2025-08-15`, Assignee: Evan Solberg):**
  - **WP #47** (Lockmere Middle School — contact updated to `(612) 555-0708 · lockmerecsd.org`), linked to WP #45 (`Relation ID 9`).
  - **WP #48** (Holcott Public Library), linked to WP #45 (`Relation ID 8`).
  - **WP #49** (Darnwick Elementary School), linked to WP #45 (`Relation ID 10`).
  - **WP #45** — Full batch determination recorded (`activity_id: 62`), 1-for-1 agreement with `Municipal_Witness_Test_Package.docx` verified, status **`Closed`** (`done_ratio: 100%`).