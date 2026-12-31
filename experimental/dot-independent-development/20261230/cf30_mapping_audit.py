"""Run from repo root with PYTHONPATH=. and dev dependencies. No catalog writes."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator

from materials_boundaries.database import Database


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MAPPING = json.loads((HERE / "CUNHA_CF30_TENSILE_MAPPING.json").read_text("utf8"))
GRAPH = MAPPING["graph"]


def isolated(graph):
    return Database({
        "materials": {"identities": [graph["identity"]], "grades": [],
                      "records": [graph["state"]]},
        "sources": {"records": [graph["source"]]},
        "reference_properties": {"records": [graph["property"]]},
    })


def contract(name, pointer):
    schema = json.loads((ROOT / "schemas" / (name + ".schema.json")).read_text("utf8"))
    return Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER
                                ).evolve(schema={"$ref": pointer})


class MappingAudit(unittest.TestCase):
    def test_joins_do_not_imply_admission(self):
        self.assertEqual(len(isolated(GRAPH).properties), 1)
        self.assertEqual(MAPPING["status"], "candidate_only")
        self.assertIs(MAPPING["independent_review"], False)
        self.assertEqual(MAPPING["formal_catalog_delta"], 0)
        bad = deepcopy(GRAPH)
        bad["state"]["property_ids"] = []
        with self.assertRaisesRegex(ValueError, "Missing reverse property link"):
            isolated(bad)
        bad = deepcopy(GRAPH)
        bad["property"]["sample_count"]["evidence"][0]["source_id"] = "missing"
        with self.assertRaisesRegex(ValueError, "Unknown evidence source"):
            isolated(bad)

    def test_only_declared_required_fields_are_missing(self):
        # Select the tensile branch directly so oneOf does not hide leaf errors.
        for key, name, pointer in [
            ("source", "sources", "#/properties/records/items"),
            ("identity", "materials", "#/$defs/identity"),
            ("state", "materials", "#/$defs/state"),
            ("property", "reference_properties", "#/$defs/property/oneOf/0"),
        ]:
            with self.subTest(record=key):
                validator = contract(name, pointer)
                errors = list(validator.iter_errors(GRAPH[key]))
                self.assertTrue(errors)
                for error in errors:
                    self.assertEqual((list(error.path), error.validator), ([], "required"), error)
                self.assertCountEqual(
                    [error.message for error in errors],
                    [f"{field!r} is a required property"
                     for field in MAPPING["missing_required_fields"][key]],
                )

    def test_native_tensile_control_and_candidate_subrecords(self):
        db = Database()
        control = db.properties["refprop_zakrecki2025_pa2200_sls_reference_tensile_strength"]
        self.assertEqual(control["quantity"], "tensile_strength")
        contract("reference_properties", "#/$defs/property").validate(control)
        for key, table in [("identity", db.identities), ("state", db.states),
                           ("source", db.sources), ("property", db.properties)]:
            self.assertNotIn(GRAPH[key]["id"], table)
        for field, change in [("sample_count", {"value": 0}),
                              ("uncertainty", {"unit_code": "invalid"})]:
            validator = contract("reference_properties", "#/$defs/" + field)
            item = GRAPH["property"][field]
            validator.validate(item)
            self.assertFalse(validator.is_valid({**item, **change}))


if __name__ == "__main__":
    unittest.main()
