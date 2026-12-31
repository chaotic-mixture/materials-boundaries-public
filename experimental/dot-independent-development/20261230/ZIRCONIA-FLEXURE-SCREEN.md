# Zirconia flexure: surface history screen

Candidate evidence only. No canonical identity, catalog property or independent review is claimed.

Source: Kazumichi Nonaka, Mitsuji Teramae and Giuseppe Pezzotti (2025-02-04), [Mechanisms of Strength Degradation of Dental Zirconia Due to Glazing: Dependence on Glaze Thickness](https://doi.org/10.3390/ma18030684), Materials 18(3), 684. [Publisher HTML](https://www.mdpi.com/1996-1944/18/3/684), sections 2.1–2.2, equation 1 and Table 1, accessed 2026-12-31 UTC. © 2025 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adaptation: selected group statistics, powder mapping, rearranged columns and calculated contrasts. No GP glass or retained-glaze values.

| Group | Tosoh starting powder | Control strength | SD | Glaze removed strength | SD | Removed minus control |
|---|---|---:|---:|---:|---:|---:|
| 3Y | Zpex | 1502.2 | 169.0 | 1511.7 | 120.2 | 9.5 |
| 4Y | Zpex4 | 1301.9 | 125.8 | 1294.2 | 126.5 | -7.7 |
| 5Y | Zpex smile | 919.7 | 121.1 | 901.2 | 65.4 | -18.5 |

Units: Table 1 HTML has no visible unit header. MPa is inferred from equation 1 (N and mm), not a verified table label. Preserve the published figures unchanged until independently checked. Each cell pair is a group result and standard deviation, n=10 per group and treatment. Do not turn summaries into specimen records or interpret SD as measurement uncertainty. Differences are descriptive, not paired effects or equivalence evidence.

- Preparation: sinter 1500 °C for 2 h; diamond grinding to nominal 16 × 4.0 × 1.2 mm; #1000 SiC finish and 45° chamfer. The comparison is never glazed versus fired with glaze at 740 °C under vacuum and then polished to remove it. There is no residual layer assumption for a coated-beam calculation.
- Three-point bending, ISO 6872 as reported, Instron 5967, 12 mm span, crosshead 1.0 mm/s. Do not import the dimensions of the pre-sintered bars or substitute nominal geometry to reconstruct individual loads.
- Admission holds: verify the table unit and statistic definition; resolve finished-body chemistry, phase fractions, lot, final individual dimensions, test temperature and medium. Powder names alone do not identify the sintered material. The [native alias screen](zirconia_alias_screen.py) cannot establish novelty from missing trade names. The two surface histories are states, not separate identities.

## Cross-check against the published ANOVA

[Publisher version history](https://www.mdpi.com/1996-1944/18/3/684/notes), checked 2026-12-31 UTC: the original PDF is dated 2025-02-04 12:47 CET, the updated PDF 2025-02-05 08:17 CET and the latest listed HTML update 2026-08-30 19:56 CEST. This check uses that HTML (section 3.3, Tables 1–2), not a comparison of PDF revisions. The log alone does not identify changed results.

Treat the six strengths provisionally as cell means and the six SDs as sample SDs. For the balanced 3 × 2 design, exclude GP and retained glaze. Let m be each material's midpoint across treatments and d its removed-minus-control difference. Let SS(x) denote the sum of squared deviations from the vector's own mean.

| Sum of squares | Calculation | From rounded Table 1 | Published Table 2 |
|---|---|---:|---:|
| Material | 20 × SS(m) | 3,664,568.13 | 3,664,159.80 |
| Surface history | 15 × mean(d)² | 464.82 | 459.56 |
| Interaction | 5 × SS(d) | 1,994.13 | 1,989.51 |
| Within cells | 9 × sum of six squared SDs | 844,013.70 | 844,236.02 |

The residual has 6 × (10 − 1) = 54 degrees of freedom; 844,236.02 / 54 rounds to the reported 15,634.00. Under nearest-tenth rounding, shifting all SDs by ±0.05 bounds the within-cell sum at 843,358.635 to 844,669.035. For each between-cell effect, the absolute change in the square root of its sum of squares is at most 0.05 × √60: repeating each cell mean ten times bounds the perturbation norm, and orthogonal projection cannot increase it. Each reported term falls within its separate bound. This is a consistency check, not proof of a joint reconstruction, the original unit, or treatment equivalence. No specimen data were generated.
