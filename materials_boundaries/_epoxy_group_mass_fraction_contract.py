"""Source-reported epoxy-group mass fractions; no cure-state inference."""
from copy import deepcopy
from decimal import Decimal
import json

QUANTITY = "source_reported_epoxy_group_mass_fraction_percentage"
UNIT = "percent_epoxy_group_mass_fraction"
FACT_FIELDS = (
    "article_reported_titration_method_and_standard",
    "specific_back_titration_reagent_variant",
    "sample_mass_and_dissolution",
    "reaction_time_and_temperature",
    "endpoint_detection_and_titration_execution",
    "sample_preparation_storage_and_additives",
    "replication_and_result_statistic",
    "measurement_environment",
    "uncertainty_and_precision_attributed_to_this_result",
)
LABEL_KEYS = ("code_" + QUANTITY, "epoxy_group_mass_fraction_definition",
              "epoxy_group_mass_fraction_notice",
              *("epoxy_group_mass_fraction_" + n for n in FACT_FIELDS))


def schema_branch(definitions, base, *, text, obj, array, ref):
    evidence = array(ref("evidence"), 1)
    unknown = {"type": "string", "enum": ["not_reported_in_inspected_source", "not_verified"]}
    definitions["epoxy_group_mass_fraction_fact"] = {"oneOf": [
        obj(dict(status={"const": "reported"}, text=text, evidence=evidence, notes=text)),
        obj(dict(status=unknown, text={"type": "null"}, evidence=evidence, notes=text)),
    ]}
    cell_text = deepcopy(text)
    cell_text["pattern"] = (r"^(?!\s)" + text["pattern"][1:]).replace(
        r"(?![\s\S])", r"(?<!\s)(?![\s\S])")
    definitions["epoxy_group_mass_fraction_source_cell"] = obj({
        "table_id": cell_text, "row_key": cell_text, "column_key": cell_text,
        "evidence": evidence,
    })
    definitions["epoxy_group_mass_fraction_definition"] = obj({
        "basis": {"const": QUANTITY},
        "state_basis": {"const": "source_resin_epoxy_group_characterization_context"},
        "method_family": {"const": "source_reported_back_titration_epoxy_group_mass_fraction"},
        "source_result_cell": ref("epoxy_group_mass_fraction_source_cell"),
        **{n: ref("epoxy_group_mass_fraction_fact") for n in FACT_FIELDS},
        "evidence": evidence, "notes": text,
    })
    scalar = next(deepcopy(v) for v in definitions["reported_value"]["oneOf"]
                  if v["properties"]["kind"].get("const") == "scalar")
    scalar["properties"].update(unit_code={"const": UNIT}, number={
        "type": "string", "maxLength": 30,
        "pattern": r"^(?:(?:0|[1-9][0-9]?)(?:\.[0-9]{1,24})?|100(?:\.0{1,24})?)(?![\s\S])"})
    definitions["epoxy_group_mass_fraction_reported_value"] = scalar

    def specialize(value):
        if isinstance(value, dict):
            if value.get("$ref") == "#/$defs/reported_measure":
                value["$ref"] = "#/$defs/epoxy_group_mass_fraction_reported_measure"
            fields = value.get("properties", {})
            if "enum" in fields.get("unit_code", {}): fields["unit_code"] = {"const": UNIT}
            for child in value.values(): specialize(child)
        elif isinstance(value, list):
            for child in value: specialize(child)
    for old, new in (("reported_measure", "epoxy_group_mass_fraction_reported_measure"),
                     ("uncertainty", "epoxy_group_mass_fraction_uncertainty")):
        definitions[new] = deepcopy(definitions[old]); specialize(definitions[new])
    branch = deepcopy(base); fields = branch["properties"]
    fields.update(quantity={"const": QUANTITY}, quantity_dimension={"const": "dimensionless"},
                  reported_value=ref("epoxy_group_mass_fraction_reported_value"),
                  epoxy_group_mass_fraction_definition=ref("epoxy_group_mass_fraction_definition"),
                  uncertainty={"anyOf": [ref("epoxy_group_mass_fraction_uncertainty"), {"type": "null"}]},
                  evidence_kind={"const": "published_experimental_reference"},
                  reporting_basis={"const": "reported_summary"},
                  determination_basis={"const": "source_reports_measurement"}, density_basis={"type": "null"})
    fields.pop("derivation", None)
    fields["method_definition"]["properties"].update(type={"const": "source_reported_conventional"},
                                                      extraction_window={"type": "null"})
    branch["required"].append("epoxy_group_mass_fraction_definition")
    return branch


def validate(prop, fail):
    if prop["quantity"] != QUANTITY: return
    if not 0 <= Decimal(prop["reported_value"]["number"]) <= 100:
        fail(prop["id"], "epoxy-group mass fraction central value must be 0..100; do not clamp")
    if prop["conditions"]["direction"]["status"] == "not_applicable":
        fail(prop["id"], "scalar epoxy-group mass fraction does not establish direction inapplicability")
    definition = prop["epoxy_group_mass_fraction_definition"]
    source, document = prop["source_id"], prop["source_document"]["url"]
    for name, fact in [("definition", definition), *((n, definition[n]) for n in FACT_FIELDS)]:
        if not fact["notes"].strip(): fail(prop["id"], "epoxy-group facts require scoped notes")
        reported = fact.get("status") == "reported"
        if reported and not fact["text"].strip(): fail(prop["id"], "reported epoxy-group facts require text")
        roles = ("method", "condition") if reported or name == "definition" else ("condition",)
        for role in roles:
            if not any(e["source_id"] == source and e["url"] == document and role in e["supports"]
                       for e in fact["evidence"]):
                fail(prop["id"], "epoxy-group facts require primary inspected-document " + role + " evidence")
    cell = definition["source_result_cell"]
    if any(not cell[n].strip() or cell[n] != cell[n].strip() for n in ("table_id", "row_key", "column_key")):
        fail(prop["id"], "epoxy-group source cell requires canonical unpadded table,row,column")
    locators = {e["locator"] for e in prop["evidence"] if e["source_id"] == source and
                e["url"] == document and "reported_value" in e["supports"]}
    if not any(e["locator"] in locators and {"reported_value", "classification"} <= set(e["supports"])
               and e["source_id"] == source and e["url"] == document for e in cell["evidence"]):
        fail(prop["id"], "epoxy-group source cell must identify its primary reported-value evidence")


def guard_cell(prop, seen):
    if prop["quantity"] != QUANTITY: return
    cell = prop["epoxy_group_mass_fraction_definition"]["source_result_cell"]
    source, document = prop["source_id"], prop["source_document"]["url"]
    key = "epoxy_group_mass_fraction_cell:" + json.dumps(
        [source, document, *(cell[n] for n in ("table_id", "row_key", "column_key"))], ensure_ascii=False)
    if key in seen: raise ValueError(prop["id"] + ": same epoxy-group source cell must be revised, not duplicated")
    seen.add(key)
    locators = {e["locator"].strip() for e in prop["evidence"]
                if e["source_id"] == source and e["url"] == document and "reported_value" in e["supports"]}
    for locator in locators:
        key = "epoxy_group_mass_fraction_locator:" + json.dumps([source, document, locator], ensure_ascii=False)
        if key in seen: raise ValueError(prop["id"] + ": same epoxy-group value locator must be revised, not duplicated")
        seen.add(key)


def validate_conditions(prop, fail):
    if prop["quantity"] != QUANTITY: return
    definition = prop["epoxy_group_mass_fraction_definition"]
    if definition["measurement_environment"]["status"] != "reported":
        for name in ("temperature", "conditioning"):
            if prop["conditions"][name]["status"] in ("reported", "not_applicable"):
                fail(prop["id"], "unknown epoxy-group assay environment cannot inherit another method's conditions")
    if prop["conditions"]["loading_rate"]["status"] in ("reported", "not_applicable"):
        fail(prop["id"], "titration has no mechanical or rheological loading rate")


def validate_state_context(prop, state):
    if prop["quantity"] != QUANTITY: return
    definition = prop["epoxy_group_mass_fraction_definition"]
    if definition["sample_preparation_storage_and_additives"]["status"] != "reported":
        for name in ("processing", "conditioning", "temper_or_heat_treatment"):
            if state["state"][name]["status"] in ("reported", "not_applicable"):
                raise ValueError(prop["id"] + ": unknown assay preparation cannot inherit another material-state history")
