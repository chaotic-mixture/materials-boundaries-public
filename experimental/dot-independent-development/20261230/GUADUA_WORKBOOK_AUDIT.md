# Guadua workbook audit: 37 compression specimens and ID conflicts

Status: candidate evidence only; no formal catalog admission or independent scientific review. Follow-up to [GUADUA_COMPRESSION_CANDIDATE.md](GUADUA_COMPRESSION_CANDIDATE.md). Audited 2026-12-30 on parent `30e5823b324b411c791d238878f98e8e74434db4`, main `488d67ce5d8b19f1458206a6f990017e6632a1dc`.

## Source receipt

Padilla et al., Mendeley Data [v1, DOI 10.17632/dzccmchrtt.1](https://data.mendeley.com/datasets/dzccmchrtt/1), CC BY 4.0. Retrieved by the public workbook download control on the versioned landing page. The live page displays 2 November 2023 whereas the indexed landing page displayed 1 November 2023; the DOI and version agree, and the date-display difference is not resolved.

- File: `Dataset_on_Mechanical_and_physical_characterization_bamboo.xlsx`
- [Public source download](https://data.mendeley.com/public-files/datasets/dzccmchrtt/files/0a91f518-eeac-4237-8fe4-6548a80acc14/file_downloaded) (file ID `0a91f518-eeac-4237-8fe4-6548a80acc14`).
- Actual byte count: 7,396,309. SHA-256: `a7a20603256b4ad90b1025acd952d97c8e50c326e2a5a706635b6d89e9ae47a5`.
- Companion article: [DOI 10.1016/j.dib.2023.109969](https://doi.org/10.1016/j.dib.2023.109969), Tables 1–4 and §§ 4.4–4.7. The workbook and article represent the same study. The separate ANOVA.opj file was not downloaded or audited. Neither workbook nor source figures are distributed here. Selected factual transcriptions and derived audit results are attributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Reproducible compression check

Loaded both cached values and formulas with openpyxl 3.1.5; no workbook edits or external calculation engine. In `COMPRESSIVE RAW`, read rows 5–17 and these column blocks (ID, peak load in N, four outer diameters in mm, four inner diameters in mm, reported area in mm²):

- Bottom A:K, middle L:V, top W:AG.
- Ignore blank slots, preserve all nonblank specimens and original IDs. Compute `A = pi*(mean(outer)^2 - mean(inner)^2)/4`, then `peak_load/A` in N/mm² (MPa). Use arithmetic mean and sample SD (n−1).
- Compare to `COMPRESSIVE STRENGTH` rows 4–16 (A:C, D:F, G:I), and summary rows 22–24 columns C, E, G. Check formula references as well as printed IDs; row-aligned comparison is strictly a numerical formula audit, not identity proof.

| Section | n | Derived mean MPa | Derived sample SD MPa | Article mean ± SD MPa |
| --- | ---: | ---: | ---: | ---: |
| Bottom | 13 | 49.554622 | 7.011909 | 49.55 ± 7.01 |
| Middle | 12 | 44.022206 | 4.406285 | 44.02 ± 4.41 |
| Top | 12 | 41.802430 | 7.098530 | 41.80 ± 7.10 |

All 37 numeric peak stresses reproduce workbook cached values within max absolute residual 7.82e-14 MPa. Areas reproduce the workbook's formula within 2.73e-12 mm². These are floating-point consistency checks, not independent measurement uncertainty. No group mean is a physical limit, engineering allowable, or independent culm replicate. Culm-level dependencies and test-time temperature/humidity remain unverified.

## Specimen identity and moisture: hold three conflicts

Physical raw blocks in `MC&DENSITY RAW` rows 5–17, columns B:I, J:Q, R:Y; physical summaries `MOISTURE CONTENT` and `DENSITY` rows 4–16, columns B:C, D:E, F:G. At each height, compare exact IDs (do not infer equivalence from specimen number or row alone). Source formulas calculate moisture as (m−mo)/mo, a fraction; multiply by 100 for percent per article Eq. 5. All 37 physical-side compression rows reproduce their cached moisture, volume and density arithmetic and have matching IDs across physical raw and the two physical summaries.

| Height | All compression rows | Raw compression ↔ raw physical exact IDs | Exact IDs in raw compression, strength summary and raw physical |
| --- | ---: | ---: | ---: |
| Bottom | 13 | 13 | 13 |
| Middle | 12 | 11 | 11 |
| Top | 12 | 12 | 10 |
| Total | 37 | 36 | 34 |

Three explicit conflicts, transcribed without relabeling:

| Height/locator | Raw strength ID | Strength summary ID | Raw physical ID | Row-based arithmetic only (MPa; MC %) |
| --- | --- | --- | --- | --- |
| Middle: raw L7; summary D6; physical J7 | BC19M | BC19M | AC19M | 43.473722; 10.282042 |
| Top: raw W7; summary G6; physical R7 | AC33S | BC33S | AC33S | 40.203108; 10.424469 |
| Top: raw W8; summary G7; physical R8 | BC34S | AC34S | BC34S | 41.383378; 11.734343 |

The formulas in summary E6/F6, H6/I6, H7/I7 explicitly refer to the corresponding raw row number but do not resolve label conflicts. The two top cases have matching raw compression/physical IDs but inconsistent strength-summary IDs; the middle case crosses different clumps between mechanical and physical data. Preserve all source labels; no automatic correction or physical co-identity assertion. Quarantine all three from a fully reconciled specimen-level strength/moisture dataset. The 34 three-way exact-ID matches reproduce stored strength and moisture values; their post-test moisture ranges by height are bottom 9.791802–10.788892%, middle 10.172207–11.315886%, top 7.195234–10.883215%. These are measurement-derived post-test moisture results, not pretest controlled moisture levels.

## Unit and density caveat

`MC&DENSITY RAW` mass header says kg, while the density formula uses dry mass / mm³ volume × 10^6, a conversion consistent with grams rather than kilograms. For example `E5/I5*10^6` gives the cached 652.559246 kg/m³. `MOISTURE CONTENT` row 3 labels the moisture fraction as kg/m³, contrary to the dimensionless source equation. Moisture ratios are unaffected by a common mass scale; do not silently correct source mass units or import density as unqualified basic density. The article Table 1 says green volume; § 4.7 describes measuring dried specimens. This audit verifies workbook arithmetic, not the physical mass/volume basis.

## Disposition and next step

The published means and n are reproducible under the stated endpoint. Formal identity, state, property and source deltas remain zero. The existing Guadua identity must not be multiplied by three sections or 37 tests. Keep the group summaries as source-qualified candidates, separately from specimen-level linked physical values; retain the new discrepancy flags. Next assess how the formal catalog represents source-specific cohort states, n and SD, exact source worksheet references, and partial-condition objections, then verify a conservative admission decision. Do not introduce synthetic data or resolve disputed IDs by row order. No main merge, release, independent validation or full test/CI claim.
