# Independent read-only review: Roels Table 3 source candidate (R2)

**Result: PASS for source transcription, mapping, and design review**  
**Reviewed input manifest SHA-256:** `abb57fbd847eb66daf648499c5be80bd2efcd974cb8db13df40a89e521bffbd1`  
**Review date:** 2026-12-04.

## Findings

- All 17 input-file hashes matched the frozen R2 manifest.
- All 50 Prony-model parameters and 10 compression-set values matched the current Wiley Table 3.
- All ten identity IDs exist in the current native material registry; all 20 proposed property-specific state IDs are unique and collide with no current state IDs.
- R1's temperature finding is corrected: R2 records the qualitative room-temperature statement from §3.3 for both Table 3 test families. The numeric 20–25 °C / 40–60% RH values from §3.1.1 remain unassigned to Table 3 because the source does not clearly bind them to the §3.2 protocols.
- The ISO 3384 method basis, 150 mm/min loading caveat, 3 h hold, Table 3 25% compressive-strain heading, separate ASTM D395 protocol, 70 h / 30 min timing, and compression-set formula are accurate.
- The proposed units and derived-result basis align with existing code. New Table 3 quantity IDs, typed Prony roles, query/output support, and schema branches are not implemented; the proposal identifies these gates.

## Limits

The review did not reproduce values from Zenodo raw files; the publisher page was not archived; no tests or native admission were performed. No native data or code were changed by the reviewer.
