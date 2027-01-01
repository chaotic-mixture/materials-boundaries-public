# Printed PEEK/PEI: tensile evidence screen

Candidate only. No identity, grade, state or property added. No independent review.

Conor McCrickard, Adrian Boyd, Krzysztof Rodzen, Edward Archer, Faisal Manzoor and Jawad Ullah, [PEEK/PEI Polymer Blends for Fused Filament Fabrication: Processing, Properties, and Printability](https://doi.org/10.3390/polym18010113), Polymers 18(1), 113 (2026). [Publisher HTML](https://www.mdpi.com/2073-4360/18/1/113) accessed 2027-01-01 UTC, methods and Tables 2 and 5. © 2025 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adaptation: transposed two rows, retained printed precision, omitted strain and force, calculated differences below.

PEEK/PEI by feed mass. Neat endpoints are controls. Both columns are group means ± SD in MPa, n=5 per formulation, not individual measurements. No unit conversion.

| Formulation | Ultimate tensile strength (MPa) | Young's modulus (MPa) |
|---|---:|---:|
| PEEK | 74.5 ± 4.04 | 1428 ± 41.8 |
| 80/20 | 75.6 ± 2.4 | 1338 ± 40.9 |
| 70/30 | 70.4 ± 6.4 | 1198 ± 65.9 |
| 60/40 | 70.9 ± 2.4 | 1112 ± 38.3 |
| 50/50 | 58.4 ± 6.2 | 1039 ± 78.4 |
| 40/60 | 82.6 ± 5 | 1280 ± 43.5 |
| 20/80 | 80.3 ± 5.8 | 1238 ± 36.7 |
| PEI | 94.5 ± 5.97 | 1342 ± 32.2 |

Feedstock: Evonik Vestakeep 2000FP and SABIC Ultem 1010P200 powders dried overnight at 120 °C, manually blended and extruded into filament. Data above are for printed bodies, not filament or resin specifications. SpiderBot 4.0 HT: nozzle 380 °C, bed 180 °C, IR heaters 450 °C, chamber 75 °C, 30 mm/s, 0.2 mm layers, nominal 100% infill (not measured density). Grip areas sanded. ISO 527-2 type 5A, room temperature, Instron 5500R, 5 kN load cell, reported speed 5 mm/min.

The 80/20 blend differs from neat PEEK by +1.1 MPa in strength but −90 MPa in modulus. The 40/60 blend has the highest blend mean strength, not the highest blend modulus. Do not infer statistical significance, a universal optimum or a monotone composition law.

Hold for native identity and source reconciliation, article revision check, print orientation, actual conditioning, strain measurement and modulus fitting interval. Raw data are listed as available on request, not obtained. Do not count eight new materials or treat one paper as independent replication.

## Catalog collision check (2027-01-01)

The native base (snapshot `d835c5a0`, 7,324 properties) and the [in-memory reconstruction](../../catalog-reconciliation/20270101/reconcile.py) (7,374 properties) share an important near-match. Searching the base's 5,328 identity records found one matching product: `mat_aniskevich_2023_stratasys_ultem9085cg`. The reconstruction adds no identities. Do **not** use this Stratasys ULTEM 9085 CG product as the neat PEI endpoint here: the paper uses SABIC ULTEM 1010P200 powder and its own filament preparation. A family name does not establish grade equivalence.

To reproduce, search serialized records case-insensitively for PEEK or PEI bounded by nonletters, polyetheretherketone or polyetherimide (allow nonletters between words), Vestakeep, Ultem, 2000FP, 1010P200 and polym18010113. None of the 208 base source rows matched. Inspect linked identities before interpreting state or property hits: a process additive can match the same search without identifying the tested material. A negative text search does not exclude a synonym or an unlinked source. No identity, state or property was added.

## Version provenance (2027-01-01 UTC)

The 2026 issue year is not a file version. The [publisher's revision log](https://www.mdpi.com/2073-4360/18/1/113/notes) distinguishes the [initial PDF](https://www.mdpi.com/2073-4360/18/1/113/pdf-vor) (2025-12-30 15:48 CET), [updated PDF](https://www.mdpi.com/2073-4360/18/1/113/pdf) (2025-12-31 12:42 CET) and HTML update (2026-09-02 13:47 CEST).

This screen uses the HTML, not either PDF. Rechecked Table 5 by matching the ordered eight formulation labels and both rows of mean/SD pairs as printed, including decimal precision (16 of 16 pairs matched). Its caption specifies five specimens per formulation for these measures. This is a transcription check, not independent scientific review. The log alone cannot establish whether any result changed. Do not pool file versions as independent experiments. Before admission, archive a permitted version fingerprint and compare Table 5 and test conditions across versions; preserve discrepancies rather than silently replacing values.

### Negative control: a processing hit is not a polymer specimen

At [c977814](https://github.com/chaotic-mixture/materials-boundaries-public/blob/c9778143b34b7343fdd34da18038336b801170f1/materials_boundaries/data/materials.json), search each serialized entry of `records` (not `identities`) for the case-insensitive pattern `(?<![a-z])PEI(?![a-z])`. Group the 14 matching state records by `identity_id` and repeat the test within `state.processing`:

| Identity suffix | Matching states | Also matched in processing |
| --- | ---: | ---: |
| `stratasys_ultem9085cg` | 6 | 0 |
| `slip_cast_silicon_nitride_yb2o3_series` | 7 | 7 |
| `slip_cast_silicon_nitride_ya_series` | 1 | 1 |

The eight Kimery rows describe ceramic processing ([source 1](https://doi.org/10.1111/ijac.70228), [source 2](https://doi.org/10.1111/ijac.70162)). Keep the processing evidence, but exclude those rows from polymer specimen matches. This classification follows the tested identity, not an inferred expansion of the acronym. The other six rows represent one product, not six identities or a match to 1010P200.

## Archived PDF cross-check (2027-01-01 UTC)

The [PMC copy, Table 5, p. 12](https://pmc.ncbi.nlm.nih.gov/articles/PMC12787488/pdf/#page=12) matches all eight ordered formulation labels and all 16 strength/modulus mean–SD pairs above. The check compared trimmed cell strings without numeric rounding after transposing the two property rows. The caption confirms five specimens for these summaries. Strain and maximum force were not part of the comparison.

[Table 2 and the tensile method, pp. 4–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC12787488/pdf/#page=4) agree on all seven print settings, specimen type, machine, load cell, temperature description and reported speed. Two distinctions matter for extraction:

- The 210 °C bed limit is a machine capability, not the 180 °C bedplate setting.
- The method calls 5 mm/min a “cross-hatch speed”. Keep that wording in provenance. Do not silently assign a crosshead-control mode or derive strain rate from it.

This checks one archived rendering of the same paper. Neither publisher PDF endpoint was accessible for direct comparison, so the PMC copy cannot yet be assigned to either revision. Agreement does not resolve the admission holds above.

## Why the crystallinity comparison changes direction

Use [McCrickard et al., Eq. 1 and Table 4](https://www.mdpi.com/2073-4360/18/1/113) for the first DSC heating of **printed specimens**. Do not mix this with filament measurements or the XRD peak-area estimate. The following arithmetic uses the displayed enthalpies in J/g and the paper's reference of 130 J/g for fully crystalline PEEK. It is a sensitivity check, not another set of measurements.

- **Per mass of PEEK:** 100 × (melting enthalpy − cold-crystallization enthalpy) / (130 × PEEK mass fraction). Where no cold-crystallization peak was reported for these two rows, the calculation subtracts zero without encoding a measured zero. Neat PEEK gives 32.15% from 41.8 J/g. The 80/20 blend gives 35.38% from 36.8 J/g at a nominal PEEK fraction of 0.8.
- **Per mass of specimen:** omitting the fraction from the denominator gives 28.31% for 80/20, below neat PEEK. This is a derived DSC equivalent, not the paper's reported blend percentage. A larger fraction of the PEEK can crystallize while less crystalline PEEK is present per gram of blend.

Preserve the printed Table 4 values (32% neat, 35% for 80/20). The discussion also mentions 33% for neat PEEK; keep that discrepancy visible rather than averaging the two.

For 20/80, the table reports 4%. Displayed inputs give 100 × (11.4 − 10.2) / (130 × 0.2) = 4.62%. For example, hypothetical inputs 11.36 and 10.24 would display identically at one decimal place but yield 4.31%, rounding to 4%. This demonstrates compatibility, not the actual unrounded inputs. Do not overwrite the source.
