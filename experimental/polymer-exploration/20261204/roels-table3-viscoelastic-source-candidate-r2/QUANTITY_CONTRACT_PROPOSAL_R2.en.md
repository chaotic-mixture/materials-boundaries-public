# Proposed native quantity contracts for Roels Table 3 (R2)

**Status:** English-first design proposal; R1 review found and documented a missing qualitative room-temperature statement, now incorporated here. R2 awaits independent re-review; it is not implemented. No native data or code changed.  
**Source input:** [`TABLE3_SOURCE_FACTS_R2.json`](TABLE3_SOURCE_FACTS_R2.json), frozen from current publisher HTML on 2026-12-04.

## Purpose

Represent the 50 fitted stress-relaxation parameters and ten compression-set percentages in Roels et al. Table 3 without treating unlike parameters as one quantity, conflating the two test protocols, or implying that fit coefficients are independent measurements.

## Proposed quantities

| Quantity ID | Dimension | Native unit | Definition | Source-specific descriptor |
| --- | --- | --- | --- | --- |
| `stress_relaxation_time_constant` | time | `s` | A time constant reported for a fitted stress-relaxation model. | `relaxation_model=generalized_maxwell_prony`; `relaxation_model_order=2`; `relaxation_time_parameter=tau_1/tau_2`. |
| `compressive_relaxation_modulus_component` | pressure | `MPa` | A modulus coefficient reported for a compressive stress-relaxation model. | `relaxation_model=generalized_maxwell_prony`; `relaxation_model_order=2`; `relaxation_modulus_component=equilibrium_modulus_e_infinity/prony_term_1_e1/prony_term_2_e2`. |
| `compression_set_percentage` | dimensionless | `percent` | Source-calculated percentage from the stated recovery-thickness ratio after fixed compression and recovery. | Preserve formula and distinguish this test from the relaxation hold. |

All three units already exist in the contract layer (`s`, `MPa`, and `percent`); that does not by itself make the new quantity IDs valid. The first two quantities are calculated model parameters fitted to the stress-relaxation experiment. The current contract maps `published_measurement_derived_reference` to `source_reports_calculation`; that pairing fits the source-reported parameters derived from measured relaxation data. Use `method_definition.type=source_reported_calculation` and state explicitly that the results are fit coefficients derived from measured relaxation. Do not encode `τ₁`, `τ₂`, E∞, E₁, or E₂ only in a free-text note that disappears from queries or output.

`compression_set_percentage` is a distinct source-calculated result. Keep its unit as percent, not a unitless ratio. **Do not impose a 0–100 range.** Under the source formula, a final thickness below the compressed thickness can yield a result over 100%; a final thickness above the original thickness can yield a negative result. Store a finite signed scalar and preserve the source formula. Any narrower domain rule would require an explicit, scientifically justified contract beyond the current evidence.

## Required typed parameter roles

Use quantity-specific required descriptors rather than free-text `additional_conditions`:

- On both model-parameter quantities, require `relaxation_model=generalized_maxwell_prony` and `relaxation_model_order=2`.
- On `stress_relaxation_time_constant`, require a closed `relaxation_time_parameter` enum: `tau_1` or `tau_2`.
- On `compressive_relaxation_modulus_component`, require a closed `relaxation_modulus_component` enum: `equilibrium_modulus_e_infinity`, `prony_term_1_e1`, or `prony_term_2_e2`.
- Keep the model and parameter-role descriptors visible in record, summary, identity, and export output and include them in source-cell duplicate detection. Different parameter roles are distinct source facts; a changed value for the same role/source cell is a correction or conflict, not additional coverage. The fitted terms must remain tied to the identified model and stress-relaxation state.

The registry currently supports quantity-specific required descriptors (for example `specified_compression`), but there is no Table 3-specific descriptor yet. Although `method_definition.type=source_reported_calculation` already exists, its optional `fit_parameter` object is specialized to moisture-response fits; do not repurpose it for Prony terms. Implementation must add closed schema branches and quantity-specific required descriptors, semantic validation, generated public schema, English-first labels plus the other supported-language labels, and focused query/output behavior. A generic quantity with a free-text role is not sufficient for native admission.

## Separate test states and conditions

Create two property-specific states per current material identity, with IDs from `candidate_identity_mapping` in the source-facts JSON. Do not reuse the Table 1 quasi-elastic state or share one test-condition bundle across these two procedures.

### Stress relaxation

- Locator: §3.2.1 and Table 3.
- The paper says the procedure is based on ISO 3384. It proposes loading faster than the standard's stated 30–120 s interval; 150 mm/min is reported as the speed used because of instrument limits. Do not claim full ISO compliance.
- Cylindrical specimen: 13 mm diameter, 6 mm initial thickness.
- Compression: 25% compressive strain; 3 h isostrain hold.
- Model: second-order generalized Maxwell / Prony series; Table 3 supplies τ₁, τ₂, E∞, E₁, and E₂.
- Section 3.3 describes the earlier mechanical-property measurements as taken at room temperature; preserve this qualitative statement. A Table 3-specific numeric temperature range is not reported.
- The article does not establish exact sample count, uncertainty meaning, or replicate-level fit results in the inspected text.

### Compression set

- Locator: §3.2.2 and Table 3.
- The source says the procedure follows ASTM D395. Do not infer a particular method variant beyond what the inspected article says.
- Cylindrical specimen: 13 mm diameter, 6 mm initial thickness, compressed thickness 4.5 mm.
- Fixed 25% deflection for 70 h, followed by removal and a 30 min rest before final-thickness measurement.
- Preserve the source formula: `100 × (t₀ − tᵢ) / (t₀ − tₙ)`.
- Section 3.3 describes the earlier mechanical-property measurements as taken at room temperature; preserve this qualitative statement. A Table 3-specific numeric temperature range is not reported.
- Exact specimen count, statistical aggregation and uncertainty meaning remain unknown. “Single measurement rather than detailed time-dependent data” describes the endpoint metric, not necessarily one specimen.

Section 3.3 supports qualitative room-temperature context for both Table 3 test families. Do not transfer the numeric 20–25 °C and 40–60% RH range from §3.1.1 to Table 3: its applicability to the §3.2 protocols is not explicit. Keep the Table 3 numeric temperature range, relative humidity, feedstock lot and cure/post-cure history unknown where not stated.

## Source-cell and revision behavior

- Bind each reported parameter to the same material identity, property-specific state, quantity, source document, and Table 3 locator.
- For model parameters, include the required typed parameter-role descriptor in the source-cell key. Two Prony terms or two modulus components are separate observations; a changed value at the same component and source cell is a correction/conflict, not new coverage.
- Compression-set duplicates are keyed to the same material state, quantity, source document, and table cell; do not merge with stress-relaxation parameters from the adjacent Table 3 columns.
- Preserve source numeric strings and MPa/s/% units. Do not recompute the fit, derive additional quantities, or infer time-dependent curves from the summary coefficients.

## Use boundary

These source-reported summaries can support screening of the ten study-linked elastomers for viscoelastic relaxation and compression recovery. They do not establish cyclic fatigue life, creep under a different load, response at another temperature or humidity, a current commercial lot, service limits, or a product design allowable. Table 3 values have not been reproduced from the Zenodo raw files; independent transcription review and source-to-archive mapping remain outstanding.

## Review and implementation gates

Before native admission, re-review the R2 room-temperature correction and independently review this proposal and source-value mapping; confirm existing evidence-kind and determination-basis semantics; decide the typed descriptor representation for Prony order/component; implement closed quantity/unit/schema branches and presentation labels; then add focused contract tests and run the applicable validation requested by the project workflow. This proposal itself adds or runs no tests.

