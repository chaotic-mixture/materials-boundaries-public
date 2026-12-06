# Roels Table 3 viscoelastic source facts (R2)

**Checked:** 2026-12-04  
**Status:** English-first source transcription candidate. R1 passed value and mapping checks but failed on one room-temperature scope omission; this R2 records the correction and passed independent read-only review. It is not applied to native records. See the [R1 review report](../roels-table3-viscoelastic-source-candidate-r1/INDEPENDENT_REVIEW_R1.en.md) and [R2 review report](INDEPENDENT_REVIEW_R2.en.md).

## Source and scope

The current publisher article reports ten materials in Table 3: two Prony-series time constants, three compressive-relaxation modulus components, and one compression-set percentage per material. The values below are transcribed as displayed on the publisher's current HTML page; the R1 independent review matched all 60 values to Table 3. The current native Roels selection contains the 60 Table 1 quasi-elastic properties; these Table 3 observations are a separate, not-yet-accepted source extension.

The source describes the first five values as fitted stress-relaxation model parameters at 25% compressive strain (§3.2.1, Table 3). It reports the compression-set percentage as a distinct test result (§3.2.2, Table 3), with a different protocol. These must not share one material-state record or condition bundle without explicitly representing their separate tests.

## Transcribed source values

All values are source-reported; no recalculation or conversion was performed.

| Material | τ₁ (s) | τ₂ (s) | E∞ (MPa) | E₁ (MPa) | E₂ (MPa) | Compression set (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FsCO-BMI689 | 28 | 8003 | 0.22 | 0.0081 | 0.0063 | 42 |
| Dragon Skin 20 | 52 | 3183 | 0.19 | 0.0041 | 0.0033 | 1 |
| Dragon Skin 30 | 85 | 3229 | 0.26 | 0.0028 | 0.0032 | 2 |
| Ecoflex 00-20 | 56 | 3247 | 0.033 | 0.00071 | 0.00031 | 8 |
| Ecoflex 00-30 | 12 | 177 | 0.04 | 0.00053 | 0.00035 | 6 |
| Ecoflex 00-50 | 83 | 4417 | 0.057 | 0.00014 | 0.00084 | 13 |
| Mold Max 14NV | 116 | 3481 | 0.11 | 0.0012 | 0.0014 | 8 |
| Mold Star 30 | 34 | 1864 | 0.29 | 0.0024 | 0.0027 | 3 |
| Filaflex 60A (white) | 211 | 3975 | 1.95 | 0.18 | 0.18 | 22 |
| Cheetah (white) | 204 | 3999 | 5.61 | 0.72 | 0.73 | 24 |

The row-level values are also preserved as source strings in [`TABLE3_SOURCE_FACTS_R2.json`](TABLE3_SOURCE_FACTS_R2.json). The current local identity/state mapping can be derived from the ten Roels material identities already used for Table 1, but new property-specific state IDs should distinguish stress relaxation from compression set.

## Conditions and interpretation

For stress relaxation, the article describes a cylindrical specimen 13 mm in diameter and 6 mm initial thickness, compressed to 25% strain; it reports a 150 mm/min loading speed and a 3 h isostrain hold (§3.2.1). Table 3 gives two fitted relaxation times and three fitted modulus components for a second-order generalized Maxwell/Prony representation. These are model-fit parameters, not five independent direct measurements. The table heading reports properties at 25% compressive strain. Section 3.3 describes the earlier mechanical-property measurements as taken at room temperature; retain that qualitative temperature statement for this test. A Table 3-specific numeric temperature range is not given.

For compression set, the article describes ASTM D395, 25% fixed deflection for 70 h, specimen diameter 13 mm and initial thickness 6 mm, removal followed by a 30 min rest, and final-thickness measurement (§3.2.2). The described compressed thickness is 4.5 mm. The source defines compression set as 100 × (t₀ − tᵢ)/(t₀ − tₙ). Keep this test separate from the 3 h stress-relaxation hold. Section 3.3 describes the earlier mechanical-property measurements as taken at room temperature; retain that qualitative temperature statement for this test. A Table 3-specific numeric temperature range is not given. The source's phrase “single measurement rather than detailed time-dependent data” describes the compression-set metric, not an exact specimen count; replicate count and the meaning of any spread remain unreported in the inspected article text.

## Candidate quantity boundaries

The companion [quantity-contract proposal](QUANTITY_CONTRACT_PROPOSAL_R2.en.md) defines a candidate representation for these concepts. The source facts, proposed contract, current native tables, relevant contract/presentation code, and English guide are hash-bound in the [R2 frozen read-only review inputs](REVIEW_INPUTS_R2.json); its source transcription, identity mapping, and design review passed. The review does not authorize or perform native admission:

- relaxation time constants in seconds, with first/second order preserved;
- compressive-relaxation modulus components in MPa, distinguishing equilibrium modulus E∞ from Prony terms E₁ and E₂;
- compression-set percentage, defined by the source's stated thickness ratio and linked to the 70 h / 30 min protocol.

Do not label the fitted parameters as independent material constants without the model and test context. Section 3.3 supports qualitative room-temperature context for both Table 3 test families. Do not transfer the numeric 20–25 °C and 40–60% RH range from §3.1.1 to Table 3: its applicability to the §3.2 protocols is not explicit. Keep the Table 3 numeric temperature range and relative humidity unknown. Do not infer sample count, `±` meaning, uncertainty, production lot, cure/post-cure history, or application-specific suitability. These results can support source-specific viscoelastic screening; they are not fatigue data, design allowables, service limits, or product qualification.

Primary source: [Roels et al., publisher article](https://doi.org/10.1002/aisy.202500699), §§3.2.1–3.2.2 and Table 3. See the [current native polymer guide](../../../../docs/POLYMER_DATA_GUIDE.en.md#case-roels) and [R2 quantity-contract proposal for Table 1](../../20261203/roels-soft-robotics-elastomer-quantity-contract-proposal-r2/CONTRACT_PROPOSAL_R2.en.md) for the already implemented compression-target and Shore 00 concepts; that earlier contract does not cover this Table 3 extension.

No native data or code changed. No tests, CI, independent review, commit, push, merge to `main`, or deployment were performed for this candidate.
