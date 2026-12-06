# Current local status: Roels Table 3 source candidate (R2)

**Status checked:** 2026-12-05  
**Disposition:** The R2 source candidate was implemented and locally admitted on 2026-12-04. The earlier review-time documents remain unchanged as historical evidence; their “not applied” wording records the review-time candidate status and is not the current catalog disposition.

## Current native readback

A read-only query of the current polymer catalog returned the Roels source group at database snapshot `52889fb95a23536e77c269030b0af49f21152f4e26f0f101c9fdeaf41633b725` with **120 properties**, **10 study-linked identities**, and **30 linked states**. It contains the original 60 Table 1 properties plus 60 Table 3 properties:

| Quantity | Current rows | Table 3 meaning |
|---|---:|---|
| `stress_relaxation_time_constant` | 20 | Two fitted time constants for each of ten materials |
| `compressive_relaxation_modulus_component` | 30 | Three fitted modulus components for each of ten materials |
| `compression_set_percentage` | 10 | One compression-set result for each of ten materials |

This readback confirms the current source-linked row counts and separate linked states. It is not a fresh scientific review, full catalog validation, or reproduction from the Zenodo archives.

## Evidence and boundaries

- The [R2 independent source and mapping review](INDEPENDENT_REVIEW_R2.en.md) matched all 50 Prony parameters and ten compression-set values to the publisher's current Table 3 and reviewed the identity/state mapping.
- The [contract review](../roels-table3-native-acceptance-r1/CONTRACT_INDEPENDENT_REVIEW_R1.en.md) records the typed quantity, sign, model-role, and duplicate-detection requirements implemented for these properties.
- The [local acceptance record](../roels-table3-native-acceptance-r1/LOCAL_ACCEPTANCE_R1.en.md) describes the 60-row admission, source conditions, prior validation results, and retained unknowns. Those historical tests and validation were not rerun for this status check.
- Numeric Table 3 test temperature, relative humidity, specimen count, replicate-level results, uncertainty meaning, cure/post-cure history, and pre-test conditioning remain unknown. The raw Zenodo archives and Wiley supplement have not been inspected; no raw-data reanalysis is claimed.

For interpretation, stress-relaxation coefficients are fit parameters derived from measured data, not five independent direct measurements. Keep the 3 h relaxation protocol and the 70 h compression-set protocol in their separate states. These records support source-specific screening, not fatigue life, service limits, design allowables, or product qualification.

The [R2 review-time manifest](REVIEW_INPUTS_R2.json), [review report](INDEPENDENT_REVIEW_R2.en.md), and [post-review receipt R1](POST_REVIEW_STATUS_RECEIPT_R1.en.md) are retained without rewriting their frozen review-time content. The post-review receipt predates local admission; use this status note and the acceptance record for the current disposition.

No commit, push, merge to `main`, or deployment is recorded.
