# Candidate evidence: Ecuadorian Guadua internode compression

Status: **candidate only, not an admitted catalog record**. Assessed 2026-12-30 against branch parent `3e3390465ebfefecbd9a6cbc5349a53dd64e28f5`, public main `488d67ce5d8b19f1458206a6f990017e6632a1dc`.

## Sources and reuse

- Padilla et al., *Data in Brief* 52 (2024), 109969; published online 16 December 2023, [DOI 10.1016/j.dib.2023.109969](https://doi.org/10.1016/j.dib.2023.109969). Article-specific CC BY 4.0 notice on p. 1. Inspected indexed [primary article Table 2, p. 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC10751844/pdf/#page=7) and the [author-uploaded article](https://www.researchgate.net/publication/376560412_Dataset_on_the_mechanical_and_physical_characterization_of_the_Ecuadorian_Guadua_angustifolia_kunth_bamboo_culms_belonging_to_Cana_Mansa_biotype), §§ 3, 4.1–4.7 and Table 1. Direct PMC full-text request encountered browser verification; no source asset hash was recorded.
- Padilla et al., [Mendeley Data v1, DOI 10.17632/dzccmchrtt.1](https://data.mendeley.com/datasets/dzccmchrtt/1), 1 November 2023, dataset landing page explicitly identifies CC BY 4.0 and experimental dry-condition mechanical and physical measurements. Workbook entries and checksums were not inspected. Article and workbook are one study, not independent replicates.
- License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Only selected factual values, attribution and original interpretation are included; no source assets or figures are bundled.

## Candidate results

The three rows are reported group means and standard deviations from Table 2 (MPa), not individual observations, confidence intervals, material bounds or engineering allowables.

| Culm section | Reported mean (MPa) | Reported SD (MPa) | Relative to bottom mean (derived) |
| --- | ---: | ---: | ---: |
| Bottom | 49.55 | 7.01 | 0.00% |
| Middle | 44.02 | 4.41 | -11.16% |
| Top | 41.80 | 7.10 | -15.64% |

The authors' specimen protocol identifies *Guadua angustifolia* Kunth, Ecuadorian Caña Mansa biotype, harvested in Manabí from two clumps (A and B), approximately three years old (§ 4.1). About five months of atmospheric drying in Quito preceded fabrication; the reported 20% meter-based drying threshold is not a per-specimen test moisture value (§ 4.2). Only internodal compression specimens were fabricated (§ 4.4); height equaled the specimen's measured mean outer diameter. ISO 22157:2019 as reported by the study; axial loading, up to 1 kN seating preload, 0.6 mm/min head travel, Tinius Olsen Super L-120 (§ 4.6). Endpoint: maximum failure load divided by cross-sectional area (Table 1, equation 1). Figure 8 reuses the section-mean extrema, not additional experiments.

Do not assign a compression sample count from § 4.7's 44 physical-test samples per culm section across mechanical test types. The actual compression n per height, temperature/humidity at test, each specimen's moisture, clump/culm dependence, exact source spreadsheet and row locators still need verification. The source states physical samples were taken near fracture after testing (§ 4.7); do not apply Table 3 or 4 pooled means as specimen-matched conditions. For density specifically, Table 1 defines V as green volume whereas § 4.7 describes measurements on dried samples. The workbook and actual volume basis must be reconciled before comparing density values.

## Catalog crosswalk and admission gate

Native `Database()` loaded the entire sharded catalog with fingerprint `d835c5a0ab172f342738eb283790158d5bc939e43aed2bcb8145e0f877d06287`. Case-insensitive inspection of all loaded identity records for `guadua` found one existing entry: `mat_drury2023_guadua_bamboo_culm` (natural, Colombia, Drury 2023). Its single property is `refprop_drury2023_guadua_bamboo_culm_mass_density` (655 kg/m³, source-reported cohort mean), linked through `state_drury2023_guadua_bamboo_culm`. No Padilla dataset DOI, article PMC ID, author name or Caña Mansa designation matched the loaded source records. This is a scoped text/ID search, not a proof of exhaustive semantic deduplication.

Species identity is shared, but geography, biotype, preparation and sampling differ. Preserve each source-specific cohort/state and height, without counting the three groups as new material identities. The earlier Drury conditioned and preservative-treated cohort, including both nodal and internodal specimens, cannot be treated as the same test state. Do not pool their strengths or infer a preparation effect. No change in catalog identity count is proposed.

Next:
1. Retrieve the licensed workbook at the pinned v1 DOI; record file names, source hashes and exact sheet/row locators. Parse specimen IDs using Fig. 12; separate height, clump, and test type.
2. Verify compression n, recompute ultimate stress from each load and area using source units, and reproduce Table 2 means and SD to reporting precision. Retain original reported fields and independently derived values.
3. Verify any post-test moisture join by explicit shared specimen identifier, not row order or height only; preserve missing or ambiguous links. Preserve density denominator ambiguity separately.
4. Review identity/state crosswalk and source provenance before formal admission, then run native structure and scientific-contract checks. No independent scientific validation or raw-data reanalysis has occurred.

## Verification scope

A fresh native catalog load matched the previous fingerprint and identified the existing Guadua density record. Relative differences above were recomputed from the printed means to two decimals. This note makes no catalog or runtime change; formal material identity/state/property/source deltas are zero. No new raw-data checksum, independent scientific review, full test suite or CI result is claimed.
