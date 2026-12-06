# Catalog update candidate — 2026-12-06

This candidate is reconciled against public `main` at
`69580c5bd8d9275e3e0e651e4fa0e42b0c3949a2`. The catalog base for the
property overlay is the unchanged public `reference_properties.json` from the
November 24 data snapshot. This is a source-branch update candidate, not a
merged release or a statement of independent scientific review.

## Record reconciliation

| Measure | Public base | Candidate | Change |
| --- | ---: | ---: | ---: |
| Material identities | 5,184 | 5,328 | +144 |
| Material states | 5,394 | 5,996 | +602 net |
| Reference properties | 5,643 | 7,324 | +1,681 net |
| Sources | 138 | 208 | +70 |

The property change consists of 1,681 added records and 2,355 revised records.
The 25 records in the previously published `polymer-r74` batch are retained
unchanged with their ten source-specific states; none of the public base
records are deleted. The overlay uses five category shards, each smaller
than GitHub's 100 MiB ordinary-file limit. Its manifest pins the unchanged base
by SHA-256 and records each shard's SHA-256, record count, additions, and
deletions.

Identity changes by family are polymer +49, inorganic +75, composite +20,
metal 0, and natural 0. Property counts change by polymer +407, inorganic
+859, composite +415, metal 0, and natural 0. A zero net count does not imply
that no records in a family were revised; the reconciliation is by record ID.

## Runtime and validation scope

The query loader and `Database` merge and verify the shards before exposing a
catalog. Snapshot fingerprints are calculated from the merged canonical
records. The data-directory update path accepts the same base-plus-overlay
layout, while directories containing only the older full JSON table remain
supported. Package data includes the manifest and shard files.

Local targeted checks are recorded in the pull request. Hosted CI and review
remain pending until this branch is pushed. No release or deployment is
represented by this candidate.
