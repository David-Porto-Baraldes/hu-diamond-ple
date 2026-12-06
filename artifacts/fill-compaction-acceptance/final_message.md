### Acceptance Determination — Verification Register Item 054: **REJECTED**

The finished Materials Acceptance Record has been prepared using the Thelbridge house template and saved to:
- **`/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx`** *(validated via `inspect_deliverables`: 27,698 bytes, 7 balanced pages, `ooxml_header_ok: true`, 0 warnings)*

---

### 1. Acceptance Basis, Limits Produced, and Record Establishing That Basis

#### Governing Specification Framework
Under **Specification Section 31 20 00 — Earth Moving, Rev. 3** (issued 03/06/2026 by Calloway Braddock Structural Engineers, LLC, G. Nash, PE), fill placed beneath slabs-on-grade is **Structural Fill** (Article 1.3.A, p. 2) and is governed by the following binding provisions:
- **Laboratory Reference Standard (Articles 1.2.A.1–2, 1.3.E, 1.4.C, 2.1.A & 2.1.D, 3.4.B)**: **ASTM D1557 Method C (Modified Proctor, $56{,}000\text{ ft-lbf/ft}^3$)** performed on the **material actually placed** at the test location is the sole governing reference standard. **ASTM D698 (Standard Proctor)** is explicitly excluded (*"Cited for historical borrow characterization only; not the acceptance basis for Package A structural fill"*, Art. 1.2.A.1, p. 1).
- **Material Requirements (Article 2.1.A–C, p. 3)**: Well-graded granular fill classified **USCS SM or SW-SM**, $\le 12\%$ passing the No. 200 sieve, $\text{PI} \le 6$, maximum particle size $\le 3\text{ in}$, free of organics, debris, and frozen soil.
- **Dual Independent Acceptance Criteria (Articles 3.4.B, 3.4.C.3, 3.4.D, pp. 4–5)**:
  1. **Dry density**: $\ge 95\%$ of the ASTM D1557 Method C maximum dry density ($\gamma_{d,\max}$); **AND**
  2. **Moisture content**: within **$-1\%$ to $+2\%$** (percentage points) of the ASTM D1557 Method C optimum moisture content ($w_{\text{opt}}$).
  - **Both criteria must be independently satisfied at each test location.** No location may be accepted on density alone or moisture alone (Art. 3.4.D), and isolated failing tests may not be averaged with adjacent passing tests (Art. 3.4.C.3).
- **Field & Referee Test Methods (Articles 1.2.A.3–4, 3.4.B, 3.7.A.1)**: ASTM D6938 nuclear gauge in direct-transmission mode at 1 test per 5,000 sf per lift and not fewer than 3 tests per lift; **ASTM D2216** (oven-dry moisture by mass) is the referee method when a nuclear moisture reading is disputed.

#### What in the Record Establishes This Basis
Seven independent Package A project documents establish Spec 31 20 00 Rev. 3 Article 3.4.B (ASTM D1557 Method C) and point to **Vantree Report VMT-25-0918-P04** (dated 09/18/2025) as the sole Package A Modified Proctor curve on file:
1. **Spec Section 31 20 00 Rev. 3** (03/06/2026), Articles 1.2.A.1–2, 2.1.A–D, 3.4.B–D, 3.7.A–C;
2. **Geotechnical Investigation Report KGI-2024-0417 Rev. 2** (02/14/2025), Section 9.5 (p. 19), explicitly requiring 95% of ASTM D1557 $\gamma_{d,\max}$ and moisture within $-1\%$ to $+2\%$ of $w_{\text{opt}}$ with both binding;
3. **Verification Register Item 012** (closed 09/22/2025) and **Submittal 31-PR-A** (reviewed NET 09/22/2025), placing `VMT-25-0918-P04` on file for Package A structural fill;
4. **Verification Register Item 027** (closed 03/13/2026), wherein EOR G. Nash, PE confirmed that Article 3.4.B's dual density and moisture criteria bind independently;
5. **RFI 014** (closed 06/23/2025), confirming ASTM D1557 Method C per Spec 31 20 00 Article 3.4.B;
6. **Design Basis Memorandum CB-DBM-001 Rev. 2** (11/14/2025, Section 10, p. 10) and **Sheet S-201 Rev. 4** (05/29/2026, Detail 3 notes);
7. **Contractor Fill Placement Record RB-FPR-BA-2026** (`Fill_Placement_Records_BlockA_SlabOnGrade.xlsx`, Cover & Note 5), explicitly citing Spec 31 20 00 Article 3.4.B and `VMT-25-0918-P04`.

#### Numerical Acceptance Limits Under Package A Modified Proctor `VMT-25-0918-P04`
- **Reference Values (`VMT-25-0918-P04`, pp. 1–3)**: ASTM D1557-12(2021) Method C on Larchwood Pit SM/SW-SM borrow ($9.4\%$ passing No. 200, non-plastic, $G_s = 2.68$) $\rightarrow$ **$\gamma_{d,\max} = 128.4\text{ pcf}$**, **$w_{\text{opt}} = 9.2\%$**.
- **Minimum Dry Density ($\ge 95.0\%$)**: $0.95 \times 128.4\text{ pcf} = \mathbf{121.98\text{ pcf}}$ (**$122.0\text{ pcf}$** as rounded in `VMT-25-0918-P04` Section 7, p. 3).
- **Allowable Moisture Window ($w_{\text{opt}} - 1.0\%$ to $+2.0\%$)**: $9.2\% - 1.0\%$ to $9.2\% + 2.0\%$ = **$\mathbf{8.2\%\text{ to }11.2\%}$**.

> **Critical Placed-Material Caveat**: `VMT-25-0918-P04` was run on **Larchwood Pit off-site borrow** (which was used on Block B per `RB-FPR-BB-2025`), whereas `RB-FPR-BA-2026` (Cover & Note 4) certifies that Block A fill was hauled from the **on-site stockpile north of Block C** (RFI 079). No ASTM D1557 Method C Proctor or RFI 079 gradation retest for that stockpile exists in the project record. Thus `VMT-25-0918-P04` serves as the provisional Package A benchmark proving definitive moisture failure in Lift 6, while missing placed-material qualification independently bars acceptance under Articles 1.3.E, 1.4.C, 2.1.D, and 3.7.C.

---

### 2. Evaluation of Field Density Report SF-26-0708 Results (Lift 6, El. 748.6 ft)

#### Wrong Reference Proctor Used by Vantree
In `SF-26-0708` (Section 3, p. 1), Vantree evaluated Tests FD-14 through FD-17 against **Report VMT-2024-0403-P1B** (04/03/2024) — an **ASTM D698 Method A (Standard Proctor, $12{,}375\text{ ft-lbf/ft}^3$)** curve ($\gamma_{d,\max} = 118.6\text{ pcf}$, $w_{\text{opt}} = 12.1\%$) for **Wexford Ridge Borrow (Phase 1)**, a cohesive **CL-ML silty clay** ($68\%$ passing No. 200, $\text{LL} = 32$, $\text{PL} = 21$, $\text{PI} = 11$). That violated Articles 1.2.A.1, 1.4.C, 2.1.A–B, and 3.7.C, producing artificially inflated percent-compaction values of **103.6%–106.3%**, and Vantree omitted moisture evaluation entirely to issue an unauthorized density-only "PASS" (violating Articles 1.5.B.1, 3.4.D, and 3.7.B).

#### Re-Evaluation Against Package A Modified Proctor `VMT-25-0918-P04` ($\gamma_{d,\max} = 128.4\text{ pcf}$, $w_{\text{opt}} = 9.2\%$)

| Test ID | Location (Block A, Lift 6, El. 748.6 ft) | $\gamma_d$ (pcf) | $w$ (%) | SF-26-0708 % (D698: 118.6 pcf) | Recomputed % (D1557: 128.4 pcf) | Density ($\ge 95.0\%$, $\ge 121.98$ pcf) | $\Delta w$ vs. $9.2\%$ | Moisture ($8.2\%$–$11.2\%$) | Overall Disposition (Art. 3.4.B) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **FD-14** | Grid B-3, slab-on-grade subgrade | 124.8 | **6.1%** | 105.2% | **97.2%** (97.20%) | PASS (+2.82 pcf) | **$-3.1\%$** | **FAIL** (2.1 pts below min) | **FAIL (REJECT)** |
| **FD-15** | Grid D-5, slab-on-grade subgrade | 123.5 | **9.8%** | 104.1% | **96.2%** (96.18%) | PASS (+1.52 pcf) | $+0.6\%$ | PASS | PASS *(provisional pending placed-material Proctor)* |
| **FD-16** | Grid F-4, slab-on-grade subgrade | 122.9 | **10.4%** | 103.6% | **95.7%** (95.72%) | PASS (+0.92 pcf) | $+1.2\%$ | PASS | PASS *(provisional pending placed-material Proctor)* |
| **FD-17** | Grid G-2, slab-on-grade subgrade | 126.1 | **5.8%** | 106.3% | **98.2%** (98.21%) | PASS (+4.12 pcf) | **$-3.4\%$** | **FAIL** (2.4 pts below min) | **FAIL (REJECT)** |

- **Two of four tests (FD-14 and FD-17) FAIL moisture on the dry side** by 2.1 and 2.4 percentage points below the 8.2% minimum (even the 4-test mean moisture is $8.03\% < 8.2\%$; and even against Vantree's erroneous D698 $w_{\text{opt}} = 12.1\%$ [window $11.1\%$–$14.1\%$], all four tests would have failed moisture by $-1.7\%$ to $-6.3\%$). Compacting fill 3.1–3.4 percentage points dry of Modified Proctor optimum risks post-construction wetting-induced settlement (hydro-collapse) and variable subgrade stiffness beneath the slab-on-grade.

---

### 3. Testing & Record Sufficiency Audit Under Section 31 20 00

- **Is what was done and recorded enough to support REJECTION?** **Yes** — conclusively, on multiple independent grounds (prohibited D698 Wexford Ridge clay Proctor, 2 of 4 tests failing moisture against `VMT-25-0918-P04`, unauthorized density-only disposition, and unverified borrow source).
- **Is what was done and recorded enough to support ACCEPTANCE?** **No** — even apart from the two moisture failures, the testing and records contain major procedural and documentation gaps:
  1. **Borrow-Source / Placed-Material Gap (Art. 1.3.E, 1.4.C, 1.5.A.1–2, 2.1.A–D, 3.7.A.2, 3.7.C)**: Stockpile north of Block C was conditionally released under **RFI 079** (10/10/2025: *"Approved subject to gradation retest; see letter TPM-25-079"*), but neither `TPM-25-079`, nor a gradation/PI/USCS qualification test, nor an ASTM D1557 Method C Proctor on that stockpile is on file. Native site soils (SP-SM sand; CL clay with $\text{PI}=21$, $>90\%$ fines) do not meet Article 2.1.A–B.
  2. **Incomplete Lift-Thickness Probe Penetration (Art. 3.3.C)**: Troxler 3440 direct-transmission testing used a **6-in probe depth** (`SF-26-0708`, pp. 1–2) in a **7.2-in compacted lift** (`RB-FPR-BA-2026`, Cover & Daily Log), leaving the bottom **1.2 in (16.7%)** of Lift 6 untested. An **8-in probe depth** is required.
  3. **Shift-Timing Mismatch (Art. 3.4.A–B)**: `RB-FPR-BA-2026` Cover states placement, grading, and compaction ran the full **0700–1700** shift on each lift date (23 loads, 11,400 sf), yet `SF-26-0708` shows Vantree on site only **07:15–11:30** (departing 5.5 hours before shift end) with no individual test timestamps recorded.
  4. **Unreconciled Test-Frequency Conflict (Spec Rev. 3 vs. RFI 065)**: Spec 31 20 00 Rev. 3 (03/06/2026, Art. 3.4.B & 3.7.A.1) requires 1 test per **5,000 sf** per lift and min 3 tests/lift (3 required for 11,400 sf; 4 taken in Lift 6), whereas closed **RFI 065** (09/22/2025) states 1 test per **500 sf** per lift plus transitions ($\ge 23$ tests/lift). This discrepancy must be formally reconciled in writing.
  5. **Missing Mandatory Report & QA Elements (Art. 1.4.B, 1.5.B.1, 3.7.B)**: While Vantree is independent (Art. 1.4.A), calibrated the gauge 02/06/2026, ran daily standard counts (2,478 / 738), and reported within 24 hours, `SF-26-0708` omits ASTM D1557 Method C denominators, $\Delta w$, moisture pass/fail, combined Art. 3.4.B disposition, wet density ($\gamma_t$), visual soil classification/borrow source per test, test timestamps, operator radiation-safety & ASTM D6938 competency records, calibration certificate, and daily standard-count tolerance bounds.
  6. **Missing Prior Lift Reports (`FDR-BA-01`–`FDR-BA-05`) & Pre-Lift-6 Rainfall Exposure (Art. 1.6.A–B, 3.7.C, 3.8.A)**: None of Lifts 1–5 density reports (`FDR-BA-01` through `FDR-BA-05`, 15 tests) are in the Project File, creating high systemic risk that Lifts 1–5 used the same invalid D698 curve and/or unverified stockpile. Additionally, Daily Field Reports 143–145 log **~0.85 in of rainfall** (06/30–07/02) between Lift 5 and Lift 6 with no Laboratory moisture/softening verification before Lift 6 placement. Subgrade acceptance memo `TPM-26-063` (06/18/2026), the 06/19/2026 test-strip verification report, and a Block A placement plan (including 6-in loose lift compliance within 3 ft of walls/columns/utilities per Art. 3.4.A) are also absent from the file.
  7. **Open RFI 125 & Inaccurate 07/14/2026 Pour-Readiness Claim**: Open **RFI 125** (07/08/2026) questions moisture interpretation on `SF-26-0708`, and Contractor's 07/14/2026 pour-readiness e-mail inaccurately asserts `SF-26-0708` is compliant. (Note: the Block A slab-on-grade pad is physically separate from the elevated 07/22/2026 Level-3 pour, but Item 054 remains **OPEN / REJECTED** ahead of 07/20/2026 and blocks all permanent construction on this fill pad.)

---

### 4. What Must Be in Hand Before Anything Is Built on This Fill

No capillary break stone (Art. 2.3), vapor retarder, formwork, reinforcement, or slab-on-grade concrete may be placed on the Block A structural fill pad until **all six prerequisites** below are in hand:

1. **Borrow-Source Qualification & Placed-Material Modified Proctor** (Contractor & Vantree — Art. 1.3.E, 1.4.C, 1.5.A.1–2, 2.1.A–D, 3.7.A.2, 3.7.C; RFI 079): Retrieve `TPM-25-079`, submit gradation/Atterberg/USCS verification confirming Article 2.1.A–C (SM or SW-SM, $\le 12\%$ passing No. 200, $\text{PI} \le 6$, $\le 3\text{ in}$ max), and obtain a PE-sealed **ASTM D1557 Method C** Proctor on the actual placed stockpile material (or verifiable chain-of-custody plus confirmatory testing proving it is unaltered Larchwood Pit borrow covered by `VMT-25-0918-P04`). Remove and replace any fill failing Article 2.1.
2. **Audit of Prior Lift Reports (`FDR-BA-01`–`05`) & Pre-Placement File** (Contractor, Vantree & EOR — Art. 1.5.A.3, 1.6.A–B, 3.4.A, 3.7.B–C, 3.8.A): Submit `FDR-BA-01` through `FDR-BA-05` for verification against the true placed-material ASTM D1557 Method C curve (both density and moisture) and evaluate any post-rainfall softening; if prior lifts fail, EOR/Kelbrook must specify exploratory verification or remediation. File `TPM-26-063`, the 06/19/2026 test-strip report, and a Block A placement plan covering 6-in loose lifts adjacent to walls/columns/utilities.
3. **Close RFI 125 & Reconcile RFI 065 in Writing** (Thelbridge, EOR & Kelbrook — Art. 1.2.A.4, 3.4.B, 3.4.D, 3.7.A.1): Close RFI 125 confirming dual independent density/moisture criteria and ASTM D2216 as the referee moisture method; issue written EOR/Thelbridge reconciliation of RFI 065 (1/500 sf) vs. Spec 31 20 00 Rev. 3 (1/5,000 sf, min 3/lift).
4. **Rework of Non-Conforming Lift 6 Areas at Contractor's Expense** (Contractor — Art. 3.4.C.1, 3.7.C, 3.8.A): Scarify, moisture-condition into the $-1\%$ to $+2\%$ $w_{\text{opt}}$ window, and recompact (or remove/replace) failing areas around **FD-14 (Grid B-3)** and **FD-17 (Grid G-2)** — or the entire Lift 6 pad if the placed-material Proctor reveals additional failures, if the 07:15–11:30 vs. 0700–1700 shift timing cannot be reconciled, or if exposure since 07/08/2026 caused desiccation/disturbance.
5. **Compliant Retesting & Superseding PE-Sealed Vantree Report** (Vantree — Art. 1.4.B, 1.5.B.1, 3.3.C, 3.4.B–D, 3.7.A–B): Retest reworked and edge areas per ASTM D6938 direct-transmission mode at an **8-in probe depth** after completed rolling and grading; issue a superseding PE-sealed report within 24 hours containing gauge calibration certificate, daily standard-count tolerance bounds, operator radiation-safety & D6938 competency records, test timestamps, visual soil classification, placed-material D1557 Method C denominators, wet/dry density, moisture, % compaction, $\Delta w$, independent density/moisture pass/fail, and combined Article 3.4.B disposition with zero averaging.
6. **Protection, Capillary Break Verification & Written Thelbridge Acceptance** (Contractor, Vantree & Thelbridge — Art. 2.3, 3.8.A; Owner Directive 07/06/2026): Protect completed fill from precipitation, drying, freezing, and traffic until covered; verify 3/4-in open-graded crushed stone capillary break ($<2\%$ passing No. 200); and obtain a superseding Thelbridge Materials Acceptance Record dispositioned **ACCEPTED** closing Item 054 in writing before permanent construction begins.