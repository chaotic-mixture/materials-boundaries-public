"""Source-reported DSC crystallization peak-area enthalpy; no sign/statistic inference."""
from copy import deepcopy
from decimal import Decimal
import json

QUANTITY = "dsc_reported_crystallization_specific_enthalpy"
UNIT = "J_per_g_dsc_crystallization_enthalpy"
EVENTS = ("crystallization_on_cooling", "cold_crystallization_on_heating")
FACT_FIELDS = ("thermal_program", "cycle_assignment", "integration_scope", "normalization_mass_basis",
               "baseline_and_limits", "apparatus_and_calibration", "sample_replication_conditioning",
               "sign_convention")
LABEL_KEYS = ("code_" + QUANTITY, "dsc_crystallization_enthalpy_definition",
              "dsc_crystallization_enthalpy_reference_notice",
              "dsc_crystallization_enthalpy_thermal_event",
              "code_crystallization_on_cooling", "code_cold_crystallization_on_heating",
              *("dsc_crystallization_enthalpy_" + name for name in FACT_FIELDS))


def schema_branch(definitions, base, *, text, obj, array, ref):
    evidence = array(ref("evidence"), 1)
    definitions["dsc_crystallization_enthalpy_fact"] = {"oneOf": [
        obj({"status": {"const": "reported"}, "text": text, "evidence": evidence, "notes": text}),
        obj({"status": {"type": "string", "enum": ["not_reported_in_inspected_source", "not_verified"]},
             "text": {"type": "null"}, "evidence": evidence, "notes": text}),
    ]}
    definitions["dsc_crystallization_enthalpy_definition"] = obj({
        "basis": {"const": "source_reported_dsc_crystallization_peak_area_specific_enthalpy"},
        "thermal_event": {"enum": list(EVENTS)},
        **{name: ref("dsc_crystallization_enthalpy_fact") for name in FACT_FIELDS},
        "evidence": evidence, "notes": text,
    })
    scalar = next(deepcopy(v) for v in definitions["reported_value"]["oneOf"]
                  if v["properties"]["kind"].get("const") == "scalar")
    scalar["properties"]["unit_code"] = {"const": UNIT}
    scalar["properties"]["number"] = {"type": "string", "maxLength": 50,
        "pattern": r"^-?(?:0|[1-9][0-9]{0,23})(?:\.[0-9]{1,24})?(?![\s\S])"}
    definitions["dsc_crystallization_enthalpy_reported_value"] = scalar

    def specialize(value):
        if isinstance(value, dict):
            if value.get("$ref") == "#/$defs/reported_measure":
                value["$ref"] = "#/$defs/dsc_crystallization_enthalpy_reported_measure"
            fields = value.get("properties", {})
            if "enum" in fields.get("unit_code", {}):
                fields["unit_code"] = {"const": UNIT}
            for child in value.values():
                specialize(child)
        elif isinstance(value, list):
            for child in value:
                specialize(child)
    for old, new in (("reported_measure", "dsc_crystallization_enthalpy_reported_measure"),
                     ("uncertainty", "dsc_crystallization_enthalpy_uncertainty")):
        definitions[new] = deepcopy(definitions[old])
        specialize(definitions[new])
    branch = deepcopy(base)
    fields = branch["properties"]
    fields.update(quantity={"const": QUANTITY}, quantity_dimension={"const": "energy_per_mass"},
                  reported_value=ref("dsc_crystallization_enthalpy_reported_value"),
                  dsc_crystallization_enthalpy_definition=ref("dsc_crystallization_enthalpy_definition"),
                  uncertainty={"anyOf": [ref("dsc_crystallization_enthalpy_uncertainty"), {"type": "null"}]},
                  evidence_kind={"const": "published_experimental_reference"},
                  reporting_basis={"const": "reported_summary"},
                  determination_basis={"const": "source_reports_measurement"}, density_basis={"type": "null"})
    fields.pop("derivation", None)
    fields["method_definition"]["properties"]["type"] = {"const": "source_reported_conventional"}
    fields["method_definition"]["properties"]["extraction_window"] = {"type": "null"}
    branch["required"].append("dsc_crystallization_enthalpy_definition")
    return branch


def validate_value(value, path, fail, signed_token_matches):
    if (value["kind"] != "scalar" or value["unit_code"] != UNIT
            or value["unit_text"].strip() not in {"J/g", "J g^-1", "J g−1"}):
        fail(path, "DSC crystallization enthalpy requires its dedicated J/g scalar role")
    if not Decimal(value["number"]).is_finite():
        fail(path, "DSC crystallization enthalpy must be finite")
    if not signed_token_matches(value["value_text"], value["number"]):
        fail(path, "DSC crystallization enthalpy text must preserve source sign and precision")


def validate(prop, fail):
    if prop["quantity"] != QUANTITY:
        return
    if prop["conditions"]["direction"]["status"] == "not_applicable":
        fail(prop["id"], "scalar DSC crystallization enthalpy does not establish direction inapplicability")
    definition = prop["dsc_crystallization_enthalpy_definition"]
    source, document = prop["source_id"], prop["source_document"]["url"]
    checks = [("dsc_crystallization_enthalpy_definition", definition),
              *((name, definition[name]) for name in FACT_FIELDS)]
    for name, fact in checks:
        if not fact["notes"].strip():
            fail(prop["id"], "DSC crystallization enthalpy facts require explanatory notes")
        reported = fact.get("status") == "reported"
        if reported and not fact["text"].strip():
            fail(prop["id"], "reported DSC crystallization enthalpy facts require text")
        roles = ("method", "condition") if reported or name == "dsc_crystallization_enthalpy_definition" else ("condition",)
        for role in roles:
            if not any(e["source_id"] == source and e["url"] == document and role in e["supports"]
                       for e in fact["evidence"]):
                fail(prop["id"], "DSC crystallization enthalpy facts require primary inspected-document " + role + " evidence")


def source_cell_key(prop, identity_id=None):
    """Identify the source cell independently of its value or event classification."""
    locators = sorted({item["locator"] for item in prop["evidence"]
                       if item["source_id"] == prop["source_id"]
                       and item["supports"] and "reported_value" in item["supports"]})
    if not locators:
        raise ValueError(prop["id"] + ": DSC crystallization enthalpy needs a reported-value cell locator")
    return json.dumps({
        "identity_id": identity_id or prop["material_state_id"],
        "source_id": prop["source_id"],
        "document_url": prop["source_document"]["url"],
        "reported_value_locators": locators,
    }, sort_keys=True, ensure_ascii=False)
