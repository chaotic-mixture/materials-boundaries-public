from __future__ import annotations

import json
import re
from pathlib import Path
import unittest

from materials_boundaries._roels_table3_contract import COMPRESSION_SET, MODULUS, TIME, guard_cell, validate
from materials_boundaries.catalog import read_catalog
from materials_boundaries.material_references import _PROPERTIES_SCHEMA, _validate_property

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def numeric_token_matches(text, number):
    return text.strip() == number


def fail_contract(record_id, message):
    raise AssertionError(f"{record_id}: {message}")


class RoelsTable3ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.materials = read_catalog("materials")
        cls.catalog = read_catalog("reference_properties")
        cls.states = {row["id"]: row for row in cls.materials["records"]}
        cls.records = [row for row in cls.catalog["records"] if "_table3_" in row["id"]]

    def test_native_mapping_keeps_twenty_property_specific_states(self):
        self.assertEqual(len(self.records), 60)
        states = {row["material_state_id"] for row in self.records}
        self.assertEqual(len(states), 20)
        for state_id in states:
            state = self.states[state_id]
            self.assertEqual(len(state["property_ids"]), 5 if "stress_relaxation" in state_id else 1)
            self.assertTrue(all("_table3_" in item for item in state["property_ids"]))

    def test_prony_quantities_retain_typed_roles_and_separate_fit_semantics(self):
        parameters = [row for row in self.records if row["quantity"] in (TIME, MODULUS)]
        self.assertEqual(len(parameters), 50)
        self.assertTrue(all(row["method_definition"]["type"] == "source_reported_calculation" for row in parameters))
        self.assertEqual({row["quantity"] for row in parameters}, {TIME, MODULUS})
        self.assertTrue(all(row["roels_relaxation_parameter"]["model"] == "generalized_maxwell_prony" for row in parameters))
        for row in parameters:
            self.assertIn("fit", row["roels_relaxation_parameter"]["notes"].casefold())

    def test_all_sixty_values_match_frozen_source_strings(self):
        candidate = read(ROOT / "experimental/polymer-exploration/20261204/roels-table3-viscoelastic-source-candidate-r2/TABLE3_SOURCE_FACTS_R2.json")
        by_id = {row["id"]: row for row in self.records}
        for source_row in candidate["stress_relaxation"]["records"]:
            key = source_row["material_key"]
            for suffix, quantity, value_key, role in (
                ("tau_1", TIME, "tau_1_s", "tau_1"),
                ("tau_2", TIME, "tau_2_s", "tau_2"),
                ("e_infinity", MODULUS, "E_infinity_MPa", "equilibrium_modulus_e_infinity"),
                ("e1", MODULUS, "E_1_MPa", "prony_term_1_e1"),
                ("e2", MODULUS, "E_2_MPa", "prony_term_2_e2"),
            ):
                prop = by_id[f"refprop_roels2025_{key}_table3_{suffix}"]
                self.assertEqual(prop["quantity"], quantity)
                self.assertEqual(prop["reported_value"]["number"], source_row[value_key])
                self.assertEqual(prop["roels_relaxation_parameter"]["parameter_role"], role)
        for source_row in candidate["compression_set"]["records"]:
            prop = by_id[f"refprop_roels2025_{source_row['material_key']}_table3_compression_set"]
            self.assertEqual(prop["reported_value"]["number"], source_row["compression_set_percent"])

    def test_compression_set_is_signed_scalar_without_percent_clipping(self):
        row = next(item for item in self.records if item["quantity"] == COMPRESSION_SET)
        self.assertEqual(row["reported_value"]["unit_code"], "percent")
        self.assertIn("signed values", row["roels_compression_set_definition"]["notes"])
        negative = json.loads(json.dumps(row))
        negative["reported_value"].update(value_text="-3.5", number="-3.5")
        self.assertTrue(validate(negative, fail_contract, numeric_token_matches))
        _validate_property(negative)
        schema = _PROPERTIES_SCHEMA["$defs"]["roels_compression_set_reported_value"]["properties"]["number"]["pattern"]
        self.assertIsNotNone(re.fullmatch(schema, "-3.5"))

    def test_duplicate_role_at_same_source_cell_is_rejected(self):
        original = next(item for item in self.records if item["quantity"] == TIME)
        seen = set()
        guard_cell(original, seen)
        with self.assertRaisesRegex(ValueError, "same Roels Table 3 result cell/role"):
            guard_cell(original, seen)

    def test_public_schema_matches_runtime_schema(self):
        stored = read(ROOT / "schemas/reference_properties.schema.json")
        self.assertEqual(stored, _PROPERTIES_SCHEMA)


if __name__ == "__main__":
    unittest.main()
