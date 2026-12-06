"""Typed source contract for Roels et al. Table 3 elastomer results."""
from __future__ import annotations

from copy import deepcopy
from decimal import Decimal
import json

TIME = "stress_relaxation_time_constant"
MODULUS = "compressive_relaxation_modulus_component"
COMPRESSION_SET = "compression_set_percentage"
QUANTITIES = (TIME, MODULUS, COMPRESSION_SET)
QUANTITY_DIMENSIONS = {TIME: "time", MODULUS: "pressure", COMPRESSION_SET: "dimensionless"}
UNIT_DIMENSIONS = {"s": "time", "MPa": "pressure", "percent": "dimensionless"}
PROPERTY_UNITS = {TIME: "s", MODULUS: "MPa", COMPRESSION_SET: "percent"}
ROLES = {
    TIME: ("tau_1", "tau_2"),
    MODULUS: ("equilibrium_modulus_e_infinity", "prony_term_1_e1", "prony_term_2_e2"),
}
LABEL_KEYS = (
    "code_" + TIME, "code_" + MODULUS, "code_" + COMPRESSION_SET,
    "code_generalized_maxwell_prony", "code_tau_1", "code_tau_2",
    "code_equilibrium_modulus_e_infinity", "code_prony_term_1_e1", "code_prony_term_2_e2",
    "roels_relaxation_parameter", "roels_relaxation_model", "roels_relaxation_model_order",
    "roels_relaxation_parameter_role", "roels_compression_set_definition",
    "roels_table3_notice",
)


def schema_branches(definitions, base, *, text, obj, array, ref):
    evidence = array(ref("evidence"), 1)
    role_names = tuple(sorted({role for roles in ROLES.values() for role in roles}))
    definitions["roels_table3_source_cell"] = obj({
        "table_id": text, "row_key": text, "column_key": text,
        "evidence": evidence,
    })
    definitions["roels_relaxation_parameter"] = obj({
        "model": {"const": "generalized_maxwell_prony"},
        "order": {"const": 2},
        "parameter_role": {"enum": list(role_names)},
        "source_result_cell": ref("roels_table3_source_cell"),
        "notes": text, "evidence": evidence,
    })
    definitions["roels_compression_set_definition"] = obj({
        "formula": {"const": "100 * (t0 - ti) / (t0 - tn)"},
        "source_result_cell": ref("roels_table3_source_cell"),
        "notes": text, "evidence": evidence,
    })
    signed_decimal = {"type": "string", "maxLength": 50,
        "pattern": r"^-?(?:0|[1-9][0-9]{0,23})(?:\.[0-9]{1,24})?(?![\s\S])"}
    scalar_template = next(deepcopy(item) for item in definitions["reported_value"]["oneOf"]
                           if item["properties"]["kind"].get("const") == "scalar")
    definitions["roels_compression_set_reported_value"] = deepcopy(scalar_template)
    definitions["roels_compression_set_reported_value"]["properties"].update(
        unit_code={"const": "percent"}, number=signed_decimal)
    branches = []
    for quantity in QUANTITIES:
        branch = deepcopy(base)
        fields = branch["properties"]
        fields.update(quantity={"const": quantity}, quantity_dimension={"const": QUANTITY_DIMENSIONS[quantity]},
                      evidence_kind={"const": "published_measurement_derived_reference"},
                      determination_basis={"const": "source_reports_calculation"},
                      reporting_basis={"const": "reported_summary"}, density_basis={"type": "null"})
        fields.pop("derivation", None)
        fields["method_definition"]["properties"].update(
            type={"const": "source_reported_calculation"}, extraction_window={"type": "null"})
        if quantity in (TIME, MODULUS):
            fields["reported_value"] = deepcopy(scalar_template)
            fields["reported_value"]["properties"]["unit_code"] = {"const": PROPERTY_UNITS[quantity]}
            fields["roels_relaxation_parameter"] = ref("roels_relaxation_parameter")
            branch["required"].append("roels_relaxation_parameter")
        else:
            fields["reported_value"] = ref("roels_compression_set_reported_value")
            fields["roels_compression_set_definition"] = ref("roels_compression_set_definition")
            branch["required"].append("roels_compression_set_definition")
        branches.append(branch)
    return branches


def validate(prop, fail, numeric_token_matches):
    quantity = prop["quantity"]
    if quantity not in QUANTITIES:
        return False
    value = prop["reported_value"]
    unit = PROPERTY_UNITS[quantity]
    if value["kind"] != "scalar" or value["unit_code"] != unit:
        fail(prop["id"], "Roels Table 3 values require a scalar with the quantity-specific native unit")
    value_text = value["value_text"].strip()
    numeric_text = value_text
    numeric_value = value["number"]
    if quantity == COMPRESSION_SET:
        number_sign = Decimal(numeric_value).is_signed()
        text_sign = numeric_text.startswith("-")
        if number_sign != text_sign:
            fail(prop["id"], "compression-set source text must preserve the reported sign")
        numeric_text = numeric_text[1:] if text_sign else numeric_text
        numeric_value = str(abs(Decimal(numeric_value)))
    if not numeric_token_matches(numeric_text, numeric_value):
        fail(prop["id"], "Roels Table 3 source text must preserve its numeric value and precision")
    number = Decimal(value["number"])
    if quantity in (TIME, MODULUS) and number < 0:
        fail(prop["id"], "Prony time and modulus components must be nonnegative")
    if quantity == TIME and number == 0:
        fail(prop["id"], "Prony time constants must be positive")
    if prop["method_definition"]["type"] != "source_reported_calculation":
        fail(prop["id"], "Roels Table 3 fitted/calculated results require source_reported_calculation")
    if prop["evidence_kind"] != "published_measurement_derived_reference":
        fail(prop["id"], "Roels Table 3 results are derived from measured experiments")
    if quantity in (TIME, MODULUS):
        descriptor = prop["roels_relaxation_parameter"]
        if descriptor["model"] != "generalized_maxwell_prony" or descriptor["order"] != 2:
            fail(prop["id"], "Prony parameter needs its source-reported model and second-order role")
        expected = "tau_1" if quantity == TIME and descriptor["parameter_role"] == "tau_1" else None
        roles = ROLES[quantity]
        if descriptor["parameter_role"] not in roles:
            fail(prop["id"], "Prony parameter role is not valid for this quantity")
        if not descriptor["notes"].strip():
            fail(prop["id"], "Prony parameter needs a scope note distinguishing fitted coefficients from direct measurements")
        if "fit" not in descriptor["notes"].casefold() and "fitted" not in descriptor["notes"].casefold():
            fail(prop["id"], "Prony parameter note must identify the value as a fitted coefficient")
        cell = descriptor["source_result_cell"]
        if cell["table_id"] != "Table 3" or not cell["row_key"].strip() or not cell["column_key"].strip():
            fail(prop["id"], "Prony source cell requires Table 3 and exact row/column keys")
    else:
        definition = prop["roels_compression_set_definition"]
        if definition["formula"] != "100 * (t0 - ti) / (t0 - tn)" or not definition["notes"].strip():
            fail(prop["id"], "compression set must preserve the source formula and its scope")
        cell = definition["source_result_cell"]
        if cell["table_id"] != "Table 3" or not cell["row_key"].strip() or cell["column_key"] != "Compression set":
            fail(prop["id"], "compression-set source cell requires the exact Table 3 column")
    source, url = prop["source_id"], prop["source_document"]["url"]
    for evidence in cell["evidence"]:
        if evidence["source_id"] != source or evidence["url"] != url or not {"reported_value", "classification"} <= set(evidence["supports"]):
            fail(prop["id"], "Roels Table 3 source-cell evidence must bind the primary value and classification")
    return quantity == COMPRESSION_SET


def guard_cell(prop, seen):
    quantity = prop["quantity"]
    if quantity not in QUANTITIES:
        return
    descriptor = (prop.get("roels_relaxation_parameter") or prop.get("roels_compression_set_definition"))
    cell = descriptor["source_result_cell"]
    role = descriptor.get("parameter_role")
    key = "roels_table3:" + json.dumps([prop["source_id"], prop["source_document"]["url"],
        prop["material_state_id"], quantity, cell["table_id"], cell["row_key"], cell["column_key"], role],
        ensure_ascii=False)
    if key in seen:
        raise ValueError(prop["id"] + ": same Roels Table 3 result cell/role must be revised, not duplicated")
    seen.add(key)
