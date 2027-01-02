# Commercial Typha fibres: one source, not five species

Source review only · 2027-01-02 · No catalogue changes or independent scientific sign-off.

Douglas Santos Silva et al., [Diameter-Dependent Mechanical Behavior of Typha Natural Fibers: Morphological, Chemical, Thermal, and Statistical Insights](https://doi.org/10.3390/fib14110127), Fibers 14(11), 127 (30 October 2026). [Publisher HTML](https://www.mdpi.com/2079-6439/14/11/127), accessed 2027-01-02; [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This note summarizes the methods and compares tables; no specimen records reconstructed.

## What to count

- Section 2.1 identifies a commercial supply purchased in Brazil, not a verified growing location or botanical species. No additional chemical or surface treatment by the investigators. Do not infer the supplier's extraction history. Do not assign a species from a comparator in Table 7.
- The 100 fibres describe the geometry and density sample. Tensile groups have **9 or 10 valid observations depending on property**. Do not divide 100 by five or impute ten to every cell. Keep exact group-by-property counts unresolved until separately evidenced.
- Preserve INT01 through INT05 as published diameter strata in mm. Do not fill rounding gaps between intervals. These are not five canonical identities. Table 7's overall apparent density is not an INT01-specific measurement.

## Repeated evidence

Comparing Table 4 against the five present-study entries in Table 7 by group and printed diameter interval gave five matching intervals and ten matching mean/SD pairs (strength in MPa and modulus in GPa). These are repeated summaries, not independent replications. Table 4 also gives failure strain in mm/mm, not percent. Table 6 reports Weibull characteristic strength, not another arithmetic mean. Preserve the shared significance grouping for INT04 and INT05 strength: different means alone do not establish a significant difference.

The tensile method uses a 15 mm gauge, 0.5 mm/min crosshead motion and 25 °C laboratory temperature. Equations 5–8 use estimated external elliptical area and displacement-based engineering strain. Treat strength and modulus as apparent properties. Do not equate them with solid-wall stress or local extensometer modulus. Diameter enters the grouping and the stress denominator; the trend alone cannot isolate a causal size effect.

## Pooled fit versus class mixture

The overall Weibull fit in Table 6 is not a weighted average of the five fitted class distributions. For each printed shape m and scale b in MPa, evaluate F(x) = 1 − exp(−(x/b)^m). Compare the overall fit with the average of the five class CDFs, not an average of their parameters.

| Hypothetical x (MPa) | Overall fit | Equal class weights | Range over 32 weight choices |
| ---: | ---: | ---: | ---: |
| 25 | 10.45% | 6.32% | 5.93–6.72% |
| 50 | 23.10% | 27.05% | 25.47–28.67% |

For the last column, independently assign each class a weight of 9 or 10 and divide the weighted sum by the sum of weights. The ordering reverses between these thresholds for every combination. These illustrative outputs use rounded fit parameters. They are not observed frequencies, confidence limits, supplier proportions or reliability estimates. No exact sample counts are inferred.

## Native search and admission hold

At c6348d43d60e20fc8ccbe6ada735ddb335a2b0ad, the lowercased JSON serialization of each loaded database's data returned no matches for `typha|cat[ -]?tail|fib14110127|2079-6439/14/11/127`:

- Default Database(): 5,328 identities, 5,996 states, 7,324 properties; snapshot `d835c5a0ab172f342738eb283790158d5bc939e43aed2bcb8145e0f877d06287`.
- Reconstructed via [reconcile()](../../catalog-reconciliation/20270101/reconcile.py): 5,328 identities, 6,004 states, 7,374 properties; snapshot `eb882f4cdfc87355bc53119aa90b7069bfd0cf10394fb895f45dd09c9df6c76a`.

This lexical check cannot rule out unrelated aliases. Keep the identity provisional. Exact group-by-property counts, tensile relative humidity and pre-test conditioning remain unresolved. A thermal mass loss is not a humidity measurement. No new source IDs, records or coverage credit.
