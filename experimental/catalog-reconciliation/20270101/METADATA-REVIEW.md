# Three metadata alternatives: source check, 2027-01-01

Scope: [delta.json](delta.json) at commit `6eca0b43efeb55201cb1e2c2d4479a70cdf848e0`, blob `97efa4d0d9cfaf593a469aaf7893727a5e7ecf55`. This review does not apply the alternatives. Neither the 7,324-property default nor the 7,374-property experimental reconstruction changes. Independent scientific review remains outstanding.

## VPBS: distinguish reported heat from inferred basis

`refprop_azami2025_vpbs_hm_normalized` — [Azami et al., Polymers 17 (2025) 3117](https://doi.org/10.3390/polym17233117), §2.6 Eq. 2, §3.2 and Table 4.

Keep **59.4 J/g** as reported normalized melting enthalpy on second heating. Section 3.2 discusses normalization for PLA blends; the neat PBS interpretation follows from the virgin PBS fraction of 1 in §2.6. Do not divide again or represent the inferred basis as an instrument reading.

Cross-check from the printed row: 100 × (59.4 − 5.57) / (1 × 110.3) = 48.8033%, rounding to the second-scan 48.8%, not the first-scan 49.7%. The subtraction belongs to crystallinity, not to the stored melting enthalpy. This checks internal consistency only; neither a raw integral nor replicate precision follows from it.

### Blend-only limitation: the neat control cannot resolve normalization

For neat PBS, dividing by a mass fraction of one changes nothing. Do **not** use that agreement to infer the basis of blend enthalpies. Section 3.2 describes dividing PLA melting enthalpy by the PLA fraction, while Table 4 labels only the melting column as normalized. The following are diagnostics, not corrections.

For SSE20, let m = 25.2 and c = 10.3 J/g be the displayed melting and cold-crystallization values, w = 0.80 the PLA mass fraction, and 93 J/g the PLA reference (§2.6). The second scan reports 20.0%.

| Assumption about displayed inputs | Calculation of crystallinity (%) | SSE20 |
| --- | --- | ---: |
| Substitute both directly into Eq. 2 | 100(m − c)/(93w) | 20.027 |
| Both already per gram of PLA | 100(m − c)/93 | 16.022 |
| Only m per gram of PLA | 100(m − c/w)/93 | 13.253 |

Across both routes at 5, 10, 15, 20 and 40 wt.% PBS, direct substitution agrees to within 0.15 percentage point of all ten printed second-scan results (largest absolute difference ≈ 0.145 at TSSE15). This reproduces the arithmetic, not the underlying mass basis. At TSSE40 the last interpretation even gives −0.179% versus the reported 13.4%; that negative diagnostic is not a measurement.

Preserve the printed labels and values. Until the basis is clarified, do not normalize again, pool across conventions or admit recalculations as independent properties. Section 2.10 reports two DSC replicates at method level; it does not establish how individual Table 4 cells were aggregated.

## Rigid PUR: keep cure and exposure separate

[Ivdre et al., Polymers 16 (2024) 942](https://doi.org/10.3390/polym16070942), §§2.7–2.8 and Table 10, volume-percent water absorption. Column order is LPO-1 through LPO-3, then SPO-1 through SPO-3.

| Property ID | Column | Printed V% |
| --- | --- | --- |
| `refprop_ivdre2024_lpo3_rigid_pur_water_absorption_volume_percentage` | third, LPO-3 | 1.92 ± 0.01 |
| `refprop_ivdre2024_spo1_rigid_pur_water_absorption_volume_percentage` | fourth, SPO-1 | 2.02 ± 0.25 |

Both evidence pairs are supported, but have different roles. Map §2.7 to preparation (24 h room-temperature cure before testing), and §2.8 to test exposure (50 × 50 × 50 mm specimens in water for four days, ISO 2896:2001 as cited). Do not infer a bath temperature from the cure, add the durations as immersion time, or substitute mass percent. Leave n and the meaning of ± unresolved unless specific evidence is linked.

Both publisher HTML versions checked 2027-01-01; [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Selected facts paraphrased and calculation added. Before applying, compare field-level evidence with the target revision, retain previous provenance and rerun native validation and export/reload checks.

## Revision gate for a future overlay

[Contributor guidance](../../../CONTRIBUTING.md) separates scientific record versions from software releases. The pinned alternatives are **partial patches**, not three versioned replacement rows:

| Patch | Explicit record version | Evidence check before promotion |
|---|---|---|
| VPBS | 1.0.1 | Compare with the target record first; this number is not a package release. |
| LPO-3 and SPO-1 | Absent in both patches | Keep each Table 10 column tied to its own result. Cite §2.8 for the method at the top level; retain both §2.7 and §2.8 in `conditions.conditioning.evidence`. |

A direct merge would inherit both foam records' versions despite changing provenance. Do not treat a passing [dry run](audit_metadata.py) as approval of that choice. Before promotion, document whether evidence-only edits require a record revision, check for concurrent edits, and preserve the original snapshot. Reject a swapped LPO/SPO column even if the DOI and source ID match. A corrected citation is not a new measurement.
