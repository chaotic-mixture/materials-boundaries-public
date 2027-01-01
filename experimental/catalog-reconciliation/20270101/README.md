# Reconciled catalog | 2027-01-01

This branch preserves a reproducible **7,374-property** snapshot, not a replacement release. It combines the public catalog at `488d67ce5d8b19f1458206a6f990017e6632a1dc` (same native snapshot on `1c447a364d47bea1d3d6e2689b10ec76a45063a8`) with a reviewed selection from a working tree based on `6aa19ab3e70c8052ce8ccb159759a634ffe1f937`. The commit alone does not contain those working-tree edits. No private workspace dump, generated reports or raw papers are required.

## Rebuild from this checkout

From the repository root, Python 3.10+, set PYTHONPATH to the checkout root. No network or model needed.

```sh
PYTHONPATH=. python experimental/catalog-reconciliation/20270101/reconcile.py --export ../catalog-7374
```

PowerShell: `$env:PYTHONPATH = "."` then run the same Python command without the shell prefix. Omit `--export` to validate only. The destination must not exist. The three native JSON tables are a standalone snapshot, not a wheel or a history migration. Never copy the full property table over a sharded data directory. The default package still loads 7,324 properties. If a later base changes, check out this revision separately rather than disabling the checksum guard.

## Decisions

| Record-ID comparison | Count | Disposition |
|---|---:|---|
| Identical property objects | 7,278 | Keep public rows unchanged |
| Wu 2025 | 18 | Only the source key differs in case; retain canonical lowercase spelling throughout |
| Azami 2025 and Ivdre 2024 | 3 | Same reported values; keep public versions and preserve alternative fields in delta.json |
| Public only, Tarasov 2022 | 25 | Keep all, including state links |
| Working tree only, Ngwenya 2026 | 50 | Append eight DSC states for eight existing identities and extend the existing source record |

The intersection is 7,299 IDs. Neither side alone contains all records. The union is 5,328 identities, 32 grades, 6,004 states, 7,374 properties and 208 sources. IDs are not evidence of independent specimens. Previously cataloged Ngwenya TGA degradation temperatures are not the DSC measurements. No grades or new identity claims were inferred.

[delta.json](delta.json) includes the 50 full property objects, eight states, article metadata, table cells, retained ID lists and three field alternatives. Alternative fields are nested overrides relative to the pinned public rows; arrays replace whole arrays. They are **not** applied by the loader. Review the VPBS normalized melt enthalpy basis and the two rigid-PUR conditioning evidence links before changing the public interpretation. The Wu source spelling in the other working tree was `wu2025_diW_porous_mullite_pmma_thermal_flexural`.

## Attribution and checks

M. Ngwenya, T. P. Gumede and B. Motloung (2026), [Polymers 18(9), 1132](https://doi.org/10.3390/polym18091132), [Tables 3 and 4](https://www.mdpi.com/2073-4360/18/9/1132), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adapted into individual source-qualified records; 23 PCL and 27 PLA cells checked against publisher HTML. Two absent second melting peaks were not encoded as zero. Printed spreads do not establish replicate count or a specific error statistic. Crystallinity is author-derived, not a new measurement by this project.

Other metadata: [Wu](https://doi.org/10.3390/ma18050956), [Azami](https://doi.org/10.3390/polym17233117), [Ivdre](https://doi.org/10.3390/polym16070942); author lists, licensing and locators remain in the source registry. No new independent scientific review, raw-data reanalysis or supplementary-file review is asserted.

The verifier pins the delta and base, checks the new links and transcription, preserves every public property, runs native material contracts, and verifies export by reloading. Expected result SHA-256: `eb882f4cdfc87355bc53119aa90b7069bfd0cf10394fb895f45dd09c9df6c76a`. This is a graph validation, not certification of scientific truth or of the entire development workspace.
