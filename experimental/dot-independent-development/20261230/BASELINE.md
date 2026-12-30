# Independent development baseline — 2026-12-30

This evidence note records a read-only checkout of commit `c99708743c8af660f5958c0d5db021715c45b988` (documentation-only change from public main `488d67ce5d8b19f1458206a6f990017e6632a1dc`). No catalog records were changed.

## Loaded catalog

Python 3.12.16 on the Dot cloud computer loaded the complete native catalog through `materials_boundaries.database.Database()`, including all five property overlays and their checksum checks. The joined property records produce the following coverage by stored canonical identity ID. Fingerprint: `d835c5a0ab172f342738eb283790158d5bc939e43aed2bcb8145e0f877d06287`.

| Category | Identities with properties | States | Properties | Gap to 1,000 stored identities |
| --- | ---: | ---: | ---: | ---: |
| Composite | 1,057 | 1,224 | 1,516 | 0 |
| Inorganic | 1,138 | 1,423 | 1,966 | 0 |
| Metal | 1,037 | 1,037 | 1,042 | 0 |
| Natural | 1,010 | 1,010 | 1,010 | 0 |
| Polymer | 1,086 | 1,302 | 1,790 | 0 |
| Total | 5,328 | 5,996 | 7,324 | — |

Native index totals: 32 grades and 208 sources. These are distinct stored IDs and source-qualified property records, not independently audited materials, tests, or specimens. The count does not establish scientific peer review, external reuse rights or independent physical coverage.

| Category | Experimental-reference | Computational-reference | Measurement-derived-reference | Handbook-reference | Manufacturer-reference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Composite | 426 | 0 | 90 | 1,000 | 0 |
| Inorganic | 740 | 1,000 | 219 | 0 | 7 |
| Metal | 17 | 1,000 | 7 | 0 | 18 |
| Natural | 7 | 0 | 1,000 | 3 | 0 |
| Polymer | 619 | 1,000 | 167 | 0 | 4 |

Labels are exactly the catalog's evidence-kind classification, shortened for display; do not infer experimental independence from a label.

## Verification receipt

- `python -m materials_boundaries.database check --scientific-contracts` exited 0 with status `material_contracts_passed`, the fingerprint above, 7,324 properties, `independent_scientific_review: false`, and scope `current_material_graph_once_no_history_replay`.
- `python -m materials_boundaries --lang zh catalog claims --text` exited 0 (41 claims).
- The `database summary`, `tension --strain 0.001` and `mechanics knowledge` entry points each rejected `--lang zh` with exit 2 and an unrecognized-arguments message. This confirms the README correction against the checked-out source, not the previously published wheel.
- Full tests, history replay, independent scientific review and hosted CI were not verified by this run. No release, deployment, main merge, or change to material data occurred.

## Next evidence work

The numerical stored-identity target is met in this snapshot. Prioritize source diversity, physical/experimental evidence coverage, property and condition completeness, and canonical identity/provenance validation. Keep candidate and admitted records separate. Metal and natural reference labels make these categories useful starting points for new experimental-source assessment; counts alone do not warrant relabeling existing evidence.

