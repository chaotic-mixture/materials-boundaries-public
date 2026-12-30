"""Read-only AMB2025-03 v1.1 fatigue-workbook evidence audit (candidate only).

Benzing et al. (2025), NIST Public Data Repository, version 1.1, inspected
2026-12-31: https://doi.org/10.18434/mds2-3734
File: answers_data/fatigue_both_conditions.xlsx
https://data.nist.gov/od/ds/ark:/88434/mds2-3734/answers_data/fatigue_both_conditions.xlsx
Companion paper (version of record 2026-12-08; CC BY 4.0):
https://doi.org/10.1007/s40192-026-00491-0
See publisher's Methods, Prediction #1, Figure 13, and Table 5.
The workbook is publicly accessible; NIST's general non-SRD data terms are at
https://www.nist.gov/open/license (including attribution and modification
notice). This audit does not redistribute the workbook; dataset-specific
redistribution terms and third-party rights remain to be confirmed.

One build, two material states (800VAC, 800HIP), source reports nominal 800 C,
2 h, different argon pressure; vertically built, then machined and polished.
Fully reversed four-point rotating bending, ISO 1143, 100 Hz (paper). The
reported desired maximum stress is not a universal material constant.
Do not pool states or interpret Table 5's fitted Basquin answers as measured
properties: the authors explicitly restrict the fit to a challenge curve.
Do not reinterpret the workbook's estimated Murakami thresholds as measured.
No test temperature or measurement uncertainty is assumed here.

Run with a separately downloaded workbook and optional native catalog check:
  PYTHONPATH=. python experimental/dot-independent-development/20261230/amb2025_03_fatigue_audit.py FILE --catalog

Source hash pinned, no download or catalog writes; optional openpyxl is
required. Classify notes before numeric cycle cells: the workbook includes
runouts with empty/plotting-placeholder cycle values, invalid tests with
fracture notes, and a genuine outside-gage fracture beyond 10^7 cycles.
The reported note count is retained separately from the numeric column. This
is source-row reconciliation, not life-model fitting or scientific admission.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

WORKBOOK_SHA256 = "b5a963ef01055c9ecd02b3ed08f712513517918162d0eb3b918562aea6e28e09"
SNAPSHOT = "d835c5a0ab172f342738eb283790158d5bc939e43aed2bcb8145e0f877d06287"
# Column numbers below are one-based, as displayed in Excel.
LAYOUT = {
    "800VAC": dict(test=1, specimen=2, gage_diameter=4, stress=5,
                   fracture_diameter=7, corrected_stress=8, cycles=9, notes=13),
    "800HIP": dict(test=15, specimen=16, gage_diameter=18, stress=19,
                   cycles=21, fracture_diameter=22, corrected_stress=23, notes=25),
}


def classify(cycles, notes):
    note = (notes or "").lower()
    if "invalid test" in note:
        return "invalid"
    if "runout" in note:
        return "right_censored"
    if "failed outside gauge" in note:
        return "outside_gage_failure"
    if type(cycles) is int and cycles > 0:
        return "gage_failure"
    raise ValueError("Unclassified source row")


def note_cycles(notes):
    # Only exact displayed integer counts; 10M is a nominal runout notation.
    match = re.search(r"runout\s+([\d,]+)", notes or "", flags=re.I)
    return int(match.group(1).replace(",", "")) if match else None


def audit(path):
    import openpyxl
    fingerprint = hashlib.sha256(path.read_bytes()).hexdigest()
    if fingerprint != WORKBOOK_SHA256:
        raise ValueError("Unexpected evidence bytes; re-audit dataset revision")
    with path.open("rb") as stream:
        book = openpyxl.load_workbook(stream, data_only=True)
        sheet = book["data"]
        if sheet["A1"].value != "800VAC12C/min" or sheet["O1"].value != "800HIP12C/min":
            raise ValueError("Unexpected condition headings")
        output = {}
        for name, layout in LAYOUT.items():
            counts, seen = Counter(), set()
            runout_numeric_conflicts = []
            runout_empty = []
            runout_note_greater_than_numeric = []
            runout_note_less_than_numeric = []
            correction_errors = []
            long_failures = []
            for i in range(3, 27):
                entry = {k: sheet.cell(i, j).value for k, j in layout.items()}
                if entry["test"] != i - 2 or entry["specimen"] is None:
                    raise ValueError(f"Unexpected source row {name}:{i}")
                identity = str(entry["specimen"])
                if identity in seen:
                    raise ValueError("Repeated source specimen designation")
                seen.add(identity)
                cycles, notes = entry["cycles"], entry["notes"]
                kind = classify(cycles, notes)
                counts[kind] += 1
                if kind == "right_censored":
                    exact_note = note_cycles(notes)
                    if cycles is None:
                        runout_empty.append(i)
                    elif exact_note is not None and cycles != exact_note:
                        runout_numeric_conflicts.append(i)
                        (runout_note_greater_than_numeric if exact_note > cycles
                         else runout_note_less_than_numeric).append(i)
                elif kind.endswith("failure"):
                    if type(cycles) is not int or cycles <= 0:
                        raise ValueError("Failure row without observed count")
                    if cycles > 10_000_000:
                        long_failures.append(i)
                    if kind == "outside_gage_failure":
                        # Circular-section bending stress scales with d^-3.
                        recalculated = entry["stress"] * (
                            float(entry["gage_diameter"]) / float(entry["fracture_diameter"])
                        ) ** 3
                        correction_errors.append(abs(recalculated - entry["corrected_stress"]))
            assert sheet.cell(27, layout["test"]).value is None
            output[name] = dict(
                rows=24, counts=dict(counts), empty_runout_cycle_cells=runout_empty,
                unequal_runout_cycle_notes=runout_numeric_conflicts,
                note_count_above_numeric_rows=runout_note_greater_than_numeric,
                note_count_below_numeric_rows=runout_note_less_than_numeric,
                corrected_stress_max_abs_error_MPa=max(correction_errors),
                observed_failure_above_10M_rows=long_failures,
            )
        book.close()
    assert output["800VAC"]["counts"] == dict(
        gage_failure=13, outside_gage_failure=3, right_censored=6, invalid=2)
    assert output["800HIP"]["counts"] == dict(
        gage_failure=11, outside_gage_failure=3, right_censored=9, invalid=1)
    assert output["800VAC"]["note_count_below_numeric_rows"] == [13]
    assert output["800HIP"]["note_count_below_numeric_rows"] == [13]
    assert output["800VAC"]["observed_failure_above_10M_rows"] == [16]
    assert output["800HIP"]["observed_failure_above_10M_rows"] == []
    assert max(v["corrected_stress_max_abs_error_MPa"] for v in output.values()) < 1e-9
    return dict(source_sha256=fingerprint, sheet="data", results=output,
                candidate_only=True, formal_catalog_delta=0)


def catalog_check():
    from materials_boundaries.database import Database
    from materials_boundaries.material_references import QUANTITY_DIMENSIONS
    db = Database()
    assert db.snapshot == SNAPSHOT
    pattern = re.compile(r"ti[\s-]*6\s*al[\s-]*4\s*v|titanium.{0,35}alumini.{0,35}vanadium|grade\s*5\b|ti64\b")
    matches = [k for k, row in db.identities.items() if pattern.search(
        json.dumps(row, ensure_ascii=False).lower().replace("–", "-").replace("−", "-"))]
    assert matches == ["mat_timet_timetal6_4_grade5"], matches
    # A named supplier's Grade 5 product is not the AM Bench PBF-L cohort.
    assert "named formulation/product only" in db.identities[matches[0]]["identity_scope"]
    source_matches = [k for k, row in db.sources.items() if any(
        term in json.dumps(row).lower() for term in
        ("mds2-3734", "s40192-026-00491-0", "benzing", "amb2025-03"))]
    fatigue_quantities = [q for q in QUANTITY_DIMENSIONS if "fatigue" in q or "cycle" in q]
    assert not source_matches and not fatigue_quantities
    db._require_unchanged()
    return dict(snapshot=db.snapshot, identities=len(db.identities),
                states=len(db.states), properties=len(db.properties), sources=len(db.sources),
                named_identity_matches=matches, source_matches=source_matches,
                fatigue_or_cycle_quantities=fatigue_quantities,
                formal_admission="held_new_censored_endpoint_contract_and_identity_resolution")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--catalog", action="store_true")
    args = parser.parse_args()
    result = audit(args.workbook)
    if args.catalog:
        result["catalog"] = catalog_check()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
