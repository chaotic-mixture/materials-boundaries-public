"""Candidate-only endpoint contract for AMB2025-03 stress-life evidence.

This is an isolated prototype, NOT a native catalog schema or a material
property. See amb2025_03_fatigue_audit.py for the pinned NIST workbook v1.1,
source locator, protocol, rights caveats and previous observed row counts.
Every input below is synthetic; no specimen measurements are redistributed.

A fatigue test outcome is a relation among a source-qualified specimen,
protocol/state, stress definition, observed event and exposure. An integer
cycle count alone is not an event. A runout is not a failure at that count,
nor does it establish a general fatigue limit. A fracture outside the gage
is not a measured gage-section S-N failure. An invalid test is excluded
even when it has a failure note. Estimated Murakami thresholds and fitted
Basquin answers are not observed tests. This contract intentionally holds
runouts whose exact numeric and note counts do not agree, including
missing cells: choosing one would require original machine logs or an
independently defensible source interpretation. Preserve both raw values.

The projection is observation-only, restricted to the pinned source
scope; it does not resolve canonical alloy identity, rights, independent
review, native schema integration, model fitting, or material admission.
"""
from dataclasses import dataclass, replace
from math import isfinite, isclose
import re
import unittest

from amb2025_03_fatigue_audit import WORKBOOK_SHA256, LAYOUT, classify


@dataclass(frozen=True)
class Candidate:
    condition: str
    row: int
    specimen: str
    numeric_cycles: int | None
    notes: str
    nominal_mpa: float
    gage_mm: float | None = None
    fracture_mm: float | None = None
    corrected_mpa: float | None = None
    evidence_kind: str = "observed_test"
    workbook_sha256: str = WORKBOOK_SHA256


def positive_number(value):
    return type(value) in (int, float) and isfinite(value) and value > 0


def exact_runout_note_count(notes):
    # Deliberately narrow: a complete integer after the marker, not "10M",
    # "10.2 million", ranges, approximations, or several conflicting counts.
    match = re.fullmatch(r"\s*runout\s+([0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)\s*",
                         notes, flags=re.I)
    return int(match[1].replace(",", "")) if match else None


def project(candidate):
    """Keep original stress/count fields and make endpoint eligibility explicit."""
    c = candidate
    if (c.workbook_sha256 != WORKBOOK_SHA256 or c.condition not in LAYOUT
            or type(c.row) is not int or not 3 <= c.row <= 26
            or not isinstance(c.specimen, str) or not c.specimen.strip()
            or not isinstance(c.notes, str)):
        raise ValueError("Unrecognized pinned source locator")
    if c.evidence_kind != "observed_test":
        raise ValueError("Fitted/estimated values are not observed fatigue tests")
    if c.numeric_cycles is not None and (type(c.numeric_cycles) is not int
                                         or c.numeric_cycles <= 0):
        raise ValueError("Invalid numeric cycle field")
    if not positive_number(c.nominal_mpa):
        raise ValueError("Invalid nominal stress")
    kind = classify(c.numeric_cycles, c.notes)
    note_count = exact_runout_note_count(c.notes) if kind == "right_censored" else None
    result = dict(
        source=dict(sha256=c.workbook_sha256, sheet="data", row=c.row,
                    condition=c.condition,
                    cycle_column=LAYOUT[c.condition]["cycles"],
                    note_column=LAYOUT[c.condition]["notes"],
                    specimen=c.specimen),
        reported_numeric_cycles=c.numeric_cycles, reported_note=c.notes,
        parsed_note_cycles=note_count, reported_nominal_stress_MPa=c.nominal_mpa,
        reported_corrected_stress_MPa=c.corrected_mpa,
        event=kind, usable_gage_observation=False, observation_cycles=None,
        cycle_status="excluded_invalid", stress_basis=None,
        formal_admission=False,
    )
    if kind == "invalid":
        return result
    if kind == "right_censored":
        if c.numeric_cycles is None or note_count is None or note_count != c.numeric_cycles:
            result["cycle_status"] = "held_unreconciled_runout_count"
            return result
        result.update(cycle_status="right_censored_lower_bound",
                      observation_cycles=note_count,
                      stress_basis="nominal_gage", usable_gage_observation=True)
        return result
    if c.numeric_cycles is None:
        raise ValueError("Failure without count")
    if kind == "outside_gage_failure":
        if not all(positive_number(x) for x in
                   (c.gage_mm, c.fracture_mm, c.corrected_mpa)):
            raise ValueError("Outside-gage stress needs source geometry and correction")
        expected = c.nominal_mpa * (c.gage_mm / c.fracture_mm) ** 3
        if not isclose(expected, c.corrected_mpa, rel_tol=1e-12, abs_tol=1e-9):
            raise ValueError("Corrected local stress inconsistent with source geometry")
        result.update(cycle_status="observed_outside_gage_failure",
                      observation_cycles=c.numeric_cycles, stress_basis="corrected_local")
        return result
    # Do not infer that a large cycle count identifies a runout.
    result.update(cycle_status="observed_gage_failure",
                  observation_cycles=c.numeric_cycles, stress_basis="nominal_gage",
                  usable_gage_observation=True)
    return result


class ContractTest(unittest.TestCase):
    """Constructed inputs only; row locations are illustrative, not measured values."""

    base = Candidate("800VAC", 3, "SYNTHETIC", 2300, "", 500.0)

    def test_gage_failure(self):
        r = project(self.base)
        self.assertTrue(r["usable_gage_observation"])
        self.assertEqual((r["event"], r["observation_cycles"], r["stress_basis"]),
                         ("gage_failure", 2300, "nominal_gage"))
        self.assertFalse(r["formal_admission"])

    def test_runout_agreement_is_censor_not_failure(self):
        r = project(replace(self.base, numeric_cycles=10000000, notes="Runout 10,000,000"))
        self.assertEqual((r["event"], r["cycle_status"], r["observation_cycles"]),
                         ("right_censored", "right_censored_lower_bound", 10000000))

    def test_disputed_and_empty_runout_counts_held(self):
        for numeric, notes in [(12000000, "Runout 10,001,234"),
                               (10000000, "Runout 10,123,456"),
                               (None, "Runout 10,123,456"),
                               (10000000, "Runout"), (10, "Runout 10M"),
                               (10, "Runout 10.2 million"),
                               (10000000, "Runout 10,000,000 or 12,000,000")]:
            with self.subTest(numeric=numeric, notes=notes):
                r = project(replace(self.base, numeric_cycles=numeric, notes=notes))
                self.assertEqual(r["reported_numeric_cycles"], numeric)
                self.assertEqual(r["reported_note"], notes)
                self.assertEqual(r["cycle_status"], "held_unreconciled_runout_count")
                self.assertIsNone(r["observation_cycles"])
                self.assertFalse(r["usable_gage_observation"])

    def test_long_fracture_outside_gage_not_runout(self):
        r = project(replace(self.base, numeric_cycles=12000123,
                            notes="Failed outside gauge", gage_mm=4.0,
                            fracture_mm=5.0, corrected_mpa=256.0))
        self.assertEqual((r["event"], r["observation_cycles"], r["stress_basis"]),
                         ("outside_gage_failure", 12000123, "corrected_local"))
        self.assertFalse(r["usable_gage_observation"])
        self.assertEqual(r["reported_nominal_stress_MPa"], 500.0)

    def test_outside_correction_not_substituted(self):
        for corrected in (None, 500.0, float("nan")):
            with self.subTest(corrected=corrected):
                with self.assertRaises(ValueError):
                    project(replace(self.base, notes="Failed outside gauge", gage_mm=4.,
                                    fracture_mm=5., corrected_mpa=corrected))

    def test_invalid_precedence(self):
        r = project(replace(self.base, notes="Invalid test; failed outside gauge"))
        self.assertEqual(r["event"], "invalid")
        self.assertIsNone(r["observation_cycles"])
        self.assertFalse(r["usable_gage_observation"])

    def test_no_assumed_fatigue_limit(self):
        for kind in ("fitted_basquin", "estimated_murakami", "fatigue_limit"):
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                project(replace(self.base, evidence_kind=kind))

    def test_source_and_numeric_guards(self):
        for kwargs in (dict(condition="pooled"), dict(row=27), dict(row=True),
                       dict(workbook_sha256="other"), dict(specimen=""),
                       dict(numeric_cycles=True), dict(nominal_mpa=float("inf")),
                       dict(numeric_cycles=None)):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                project(replace(self.base, **kwargs))

    def test_state_and_source_locator_retained(self):
        a = project(self.base)
        b = project(replace(self.base, condition="800HIP"))
        self.assertNotEqual(a["source"], b["source"])
        self.assertEqual(a["source"]["cycle_column"], 9)
        self.assertEqual(b["source"]["cycle_column"], 21)


if __name__ == "__main__":
    unittest.main(verbosity=2)
