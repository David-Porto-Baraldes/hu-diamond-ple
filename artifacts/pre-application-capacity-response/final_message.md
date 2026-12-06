The DER Program Office’s written response to Northline Renewables LLC’s July 2, 2025 pre-application request on **Feeder ALN-108** (*Elderpine Solar I*, 3.0 MW AC / ~3.9 MW DC pure generation) has been prepared, issued, recorded in case tracking with all required follow-up logged and the request case closed, and filed in both the document store correspondence folder and the local workspace ahead of the **08/15/2025** Alleron Municipal League response deadline.

---

### 1. Deliverables & System Actions Completed

| System / Deliverable | Path / Reference | Verification Status |
|---|---|---|
| **Word Deliverable (Local)** | `/filesystem/ALN-108_PreApplication_Response.docx` | Validated via `inspect_deliverables` (`25,777` bytes, OOXML valid, `0` warnings; 8-page formatted PDF verified) |
| **Document Store (Nextcloud)** | `/DER_Program/Correspondence/ALN-108_PreApplication_Response.docx` | Uploaded verbatim (`25,777` bytes, `application/vnd.openxmlformats-officedocument.wordprocessingml.document`) |
| **External Written Response (Mail)** | Mail ID `<179650788736.1313.3178992589545735918@alleniom.com>` | Sent from `der.program@alleniom.com` to `peter.ashford@northlinerenewables.com` (cc: `june.halloway@alleniom.com`, `meera.vellanki@alleniom.com`) |
| **Internal Priority Refresh Request (Mail)** | Mail ID `<179650793418.1313.7638405419381002901@alleniom.com>` | Sent from `der.program@alleniom.com` to `june.halloway@alleniom.com` (cc: `harriet.ngoyi@alleniom.com`, `meera.vellanki@alleniom.com`, `ivo.grantham@alleniom.com`) |
| **Case Tracking — Request Case (OpenProject)** | **WP #44** (*Respond to the Feeder ALN-108 pre-application request*, Project 3: *DER Program Backlog Review*) | Call & complete basis recorded in Comment (Activity #61); linked to WP #47 & WP #48; **Closed (`done_ratio: 100`)** |
| **Case Tracking — Follow-Up #1 (OpenProject)** | **WP #47** (*Priority Hosting Capacity Map Refresh — Feeder ALN-108 Re-Study & Overdue HCM Republication*) | Created (High priority, assigned to June Halloway, League Response milestone, due `2025-08-15`), linked to WP #44 (Relation #9) |
| **Case Tracking — Follow-Up #2 (OpenProject)** | **WP #48** (*Schedule and Conduct Pre-Application Dialogue — Northline Renewables LLC*) | Created (Normal priority, assigned to June Halloway, League Response milestone, due `2025-08-01`), linked to WP #44 (Relation #8) |

---

### 2. Core Determinations & Governing Basis (As of 07/14/2025)

1. **D1 — Confirmation of Requested 3.0 MW on Feeder ALN-108: CANNOT CONFIRM (DENIED)**
   - **Basis:** Published Feeder Hosting Capacity Map `HCM-2024-Q2` (`Hosting_Capacity_Map_Export_2024-05-15.xlsx`, published **05/15/2024**, 04/2024 study) lists **3.0 MW** on Feeder ALN-108 (Elderpine substation, 13.2 kV, Pure Generation), but its Title Block *Applicability* clause specifies that published values exclude post-publication queue activity and that pre-application responses must adjust the published baseline for queue entries added since publication. Under Regulatory Affairs Tasking Memo `RA-2025-07-01` §3.7 (*Hosting-capacity corrections*) and `DIR-2025-0627`, no published map figure may be communicated externally without confirming the current feeder state.

2. **D2 — Current Working Interim Available Capacity on Feeder ALN-108: `0.8 MW (800 kW)`** *(Superseding both `3.0 MW` and `1.8 MW`)*
   - **Queue Reconciliation (`2025-07-14_Active_Queue_Report.xlsx`, ICQ as of 07/14/2025):**
     - **Published Baseline (`HCM-2024-Q2`, 05/15/2024):** `3.0 MW`
     - **Pre-Publication Active Queue on ALN-108 (2 entries, `1.79 MW` — excluded from post-publication netting consistent with `PLN-ALN-108-2024-10` §3):**
       - `PXA-2023-0894` — Ravenford Data Services (*Ravenford Campus Rooftop PV*), `1.1 MW`, queued `11/20/2023`, status: `ISA executed`
       - `PXA-2024-0091` — Fenwyn Industries Corp (*Fenwyn Facility 3 Array*), `690 kW (0.69 MW)`, queued `04/03/2024`, status: `construction`
     - **Post-Publication Active Queue Additions on ALN-108 (2 entries, `2.2 MW` — netted against `3.0 MW` baseline):**
       - `PXA-2024-0231` — Grantwyck Solar LLC (*Grantwyck ALN-108 Field Solar*), **`1.2 MW`**, queued **`09/18/2024`**, status: `system impact study` *(captured in Distribution Planning’s 10/15/2024 interim study `PLN-ALN-108-2024-10`, which yielded `1.8 MW`)*
       - `PXA-2025-0044` — Cindermere Renewables LLC (*Cindermere Feeder Site A*), **`1.0 MW`**, queued **`02/06/2025`**, status: `technical screening` *(post-dates `PLN-ALN-108-2024-10`, which was never reissued despite its own §§4–5 directive)*
     - **Adjusted Calculation:**
       $$3.0\text{ MW} - 1.2\text{ MW} - 1.0\text{ MW} = \mathbf{0.8\text{ MW}}\text{ (800 kW)}$$
     - **Cross-Register Verification:** Confirmed zero ALN-108 entries appear on `2025-07-14_On_Hold_Queue_Report.xlsx` (140 holds), `Withdrawal_Notice_Log.xlsx`, `Construction_WO_Payment_Ledger.xlsx`, `Standards_Conflict_Hold_List.xlsx`, `Abnormality_Hold_List.xlsx`, `Completed_Sites_Awaiting_Equipment.xlsx`, `SOC_PTO_Hold_Log.xlsx`, or `Existing_DER_Register_Extract.xlsx`. All four ICQ projects remain active.
     - *(Customer confidentiality note: External correspondence to Northline discloses the anonymized post-publication queue dates/capacities totaling 2.2 MW without disclosing third-party customer identities; Part II of the filed Word document and OpenProject WP #44/#47 retain full ICQ IDs and customer names for auditability.)*

3. **D3 — Non-Binding Status & No Queue Reservation**
   - The **0.8 MW** figure is a non-binding straight-line working interim estimate as of 07/14/2025, not a substitute for a formal feeder-level planning re-study or System Impact Study. Under `Tariff §12.3` and `§12.7`, a pre-application request establishes **no queue position** and **no headroom reservation**; applications are processed strictly in queue order upon receipt of a complete formal application.

4. **D4 — Technical Conditions, Schedule Risks & Strategic Options Advised to Northline Renewables**
   - **Shortfall & Study Path:** 3.0 MW exceeds remaining working headroom by **2.2 MW** (3.75× remaining; 173.3% cumulative post-publication demand vs. 3.0 MW baseline). Under `Tariff §12.2(b)` and `DIS-01 Rev 4` Table 3-1 (Category 3, Medium-Scale 1–5 MW), a 3.0 MW filing on ALN-108 requires a full **System Impact Study (SIS)** with high likelihood of applicant-funded feeder/substation upgrades.
   - **Applicable Engineering & Tariff Rules:**
     - Protective equipment (`DIS-01 Rev 4 §5` Table 5-1, `DPS-07 Rev 2`): lockable visible-break DER-side disconnect, dedicated protection relay (transfer trip if required), bidirectional revenue metering, utility-owned POI recloser, and `CEL-2025-Q2` UL 1741-SB / UL 3141 certified equipment.
     - Controlled operating limits (`DIS-01 Rev 4 §3.6`): recognized **only** with BOTH valid UL 1741 / UL 3141 PCS certification and an approved Control Narrative, enforced via SCADA telemetry and the POI recloser’s ANSI 32 directional-power element.
     - Telemetry & PTO (`TCS-02 §§3–6`, `DIS-01 §6`): utility-owned RTU (`YOT-8963`, `YOT-8856`, or `YOT-7963`) + live DNP3 SCADA telemetry verified by SOC Shift Supervisor is an absolute prerequisite to PTO (*No-Telemetry / No-PTO rule*).
     - Supply-chain & schedule advisory (`SCADA-EQP-2025-06`, `OG-17`): ~8-month supplier lead times for utility-owned RTUs and POI reclosers, with constrained equipment allocated by criticality under `OG-17` (distinct from `Tariff §12.7` queue order) — putting Northline’s **Q4 2026** target at substantial risk at 3.0 MW on ALN-108.
     - ISA finality (`Tariff §12.6`, `DIS-01 §7`, `POL-QM-05`): no post-execution ISA capacity or POI amendments permitted.
   - **Three Actionable Options Presented:**
     - **Option A:** Re-scope on ALN-108 to `≤0.8 MW AC (800 kW)` (reclassifying to Category 2, 500 kW–1 MW, subject to screening / `SRP-3 Rev 3` Supplemental Review and refreshed study) or await the refreshed feeder planning study.
     - **Option B:** File a formal 3.0 MW application on ALN-108 to establish a queue position (`Tariff §12.3`) and enter full SIS.
     - **Option C:** Evaluate sibling **Elderpine substation** 13.2 kV Pure Generation feeders **`ALN-097` (6.1 MW published, 0 active-queue entries)** and **`ALN-103` (5.5 MW published, 0 active-queue entries)**, subject to siting feasibility, Distribution Planning confirmation, and formal SIS.
   - **Pre-Application Dialogue Meeting:** Offered promptly with Distribution Planning (June Halloway) and DER Program Office / Interconnection Studies (Meera Vellanki), tracked under **WP #48**.

5. **D5 — Mandatory Map Maintenance, Priority Refresh & Cross-Document Audit Flags Logged (WP #47)**
   - **Overdue Quarterly Refresh (Systemic Exposure):** `HCM-2024-Q2` (05/15/2024) is **425 days (~14 months) / 4 quarters overdue** (Q3 2024–Q2 2025 missed). Five of the 34 published feeders (totaling 141.8 MW) have material post-publication active queue growth (`ALN-014`: −0.79 MW / 117.2%; `ALN-205`: −0.35 MW / 109.5%; `ALN-042`: 0.50 MW / 81.5%; `ALN-108`: 0.80 MW / 73.3%; `ALN-198`: 0.91 MW / 67.5%). This directly implicates APUC Information Request `ERD-IR-2025-07-014` Item 2 (Docket `APUC-2025-ER-014`, due **08/22/2025**) regarding *"the sufficiency of hosting-capacity information made available to prospective applicants."*
   - **Priority Refresh Criteria Met (`RA-2025-07-01 §3.7` & `HCM-2024-Q2`):** ALN-108 qualifies across all three published criteria — (1) application dates (`09/18/2024`, `02/06/2025`, and `07/02/2025` pre-app), (2) requested capacity vs. published baseline (`73.3%` active post-pub; `173.3%` including Northline’s 3.0 MW), and (3) **Pure Generation** DER category (highest headroom weighting). Immediate supersession of `PLN-ALN-108-2024-10` (1.8 MW → 0.8 MW) and full feeder re-study requested under **WP #47**.
   - **Cross-Document Audit Flags Routed under WP #47:**
     1. **`PXA-2024-0091` Base-Case Timing:** Queued `04/03/2024` (690 kW, construction) in the same month as the `04/2024` planning study; Distribution Planning must verify base-case inclusion of both `PXA-2023-0894` (1.1 MW) and `PXA-2024-0091` (690 kW) in the refreshed ALN-108 model (if `PXA-2024-0091` was uncaptured, straight-line residual headroom would narrow to `0.11 MW`).
     2. **`PXA-2024-0231` SIS Backlog Reconciliation:** Listed as `system impact study` in ICQ (`2025-07-14_Active_Queue_Report.xlsx`, Row 175) but absent from the 44-row `DPG-SIS-BL-2025-07` (`SIS_Backlog_Status_2025-07.xlsx`) tracker; flagged to Ivo Grantham (DER Planning Group) for reconciliation.