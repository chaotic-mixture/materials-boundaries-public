"""Source-bounded moisture sorption and moisture-response fit contracts."""
from copy import deepcopy

QUANTITIES = {
    "equilibrium_moisture_sorption_capacity_mass_percentage": ("dimensionless", "percent_change_from_initial_mass"),
    "moisture_sorption_time_to_80_percent_equilibrium": ("time", "hour"),
    "tensile_modulus_moisture_fit_slope": ("pressure_per_mass_percentage_point", "GPa_per_mass_percentage_point"),
    "tensile_modulus_as_produced_fit_intercept": ("pressure", "GPa"),
    "tensile_strength_moisture_fit_slope": ("pressure_per_mass_percentage_point", "MPa_per_mass_percentage_point"),
    "tensile_strength_as_produced_fit_intercept": ("pressure", "MPa"),
    "equilibrium_swelling_strain_moisture_fit_slope": ("dimensionless", "swelling_strain_per_mass_percentage_point"),
    "equilibrium_swelling_strain_moisture_fit_intercept": ("dimensionless", "percent"),
}
SIGNED_FIT_QUANTITIES = {
    "tensile_modulus_moisture_fit_slope",
    "tensile_strength_moisture_fit_slope",
    "equilibrium_swelling_strain_moisture_fit_slope",
    "equilibrium_swelling_strain_moisture_fit_intercept",
}
FIT_QUANTITIES = set(QUANTITIES) - {
    "equilibrium_moisture_sorption_capacity_mass_percentage",
    "moisture_sorption_time_to_80_percent_equilibrium",
}
RESPONSE_BY_QUANTITY = {
    "tensile_modulus_moisture_fit_slope": "tensile_modulus",
    "tensile_modulus_as_produced_fit_intercept": "tensile_modulus",
    "tensile_strength_moisture_fit_slope": "tensile_strength",
    "tensile_strength_as_produced_fit_intercept": "tensile_strength",
    "equilibrium_swelling_strain_moisture_fit_slope": "equilibrium_swelling_strain",
    "equilibrium_swelling_strain_moisture_fit_intercept": "equilibrium_swelling_strain",
}
ROLE_BY_QUANTITY = {
    "tensile_modulus_moisture_fit_slope": "slope",
    "tensile_modulus_as_produced_fit_intercept": "intercept",
    "tensile_strength_moisture_fit_slope": "slope",
    "tensile_strength_as_produced_fit_intercept": "intercept",
    "equilibrium_swelling_strain_moisture_fit_slope": "slope",
    "equilibrium_swelling_strain_moisture_fit_intercept": "intercept",
}
LABEL_KEYS = (
    "code_source_reported_moisture_response_fit", "moisture_fit_parameter",
    "moisture_fit_response", "moisture_fit_role", "moisture_fit_model_id",
    "moisture_fit_equation", "moisture_fit_input_definition",
    "moisture_fit_notice",
    "code_equilibrium_swelling_strain",
)


def schema_branches(definitions, base, *, text, obj, array, ref):
    definitions["moisture_fit_parameter"] = obj({
        "model_id": text,
        "response_quantity": {"enum": ["tensile_modulus", "tensile_strength", "equilibrium_swelling_strain"]},
        "parameter_role": {"enum": ["slope", "intercept"]},
        "equation": text,
        "input_variable_definition": text,
    })
    branches = []
    for quantity, (dimension, unit) in QUANTITIES.items():
        value_name = "moisture_" + quantity + "_value"
        scalar = next(deepcopy(v) for v in definitions["reported_value"]["oneOf"]
                      if v["properties"]["kind"].get("const") == "scalar")
        scalar["properties"]["unit_code"] = {"const": unit}
        if quantity in SIGNED_FIT_QUANTITIES:
            scalar["properties"]["number"] = {
                "type": "string", "maxLength": 50,
                "pattern": r"^-?(?:0|[1-9][0-9]{0,23})(?:\.[0-9]{1,24})?(?![\s\S])",
            }
        definitions[value_name] = scalar
        branch = deepcopy(base)
        fields = branch["properties"]
        fields.update(quantity={"const": quantity}, quantity_dimension={"const": dimension},
                      reported_value=ref(value_name))
        if quantity in FIT_QUANTITIES:
            fields["method_definition"]["properties"]["type"] = {"const": "source_reported_moisture_response_fit"}
            fields["method_definition"]["required"].append("fit_parameter")
        else:
            fields["method_definition"]["properties"]["type"] = {"const": "source_reported_moisture_sorption_calculation"}
        branches.append(branch)
    return branches


def validate(prop, fail):
    quantity = prop["quantity"]
    if quantity not in QUANTITIES:
        if prop["method_definition"]["type"] == "source_reported_moisture_response_fit":
            fail(prop["id"], "moisture-response fit method is restricted to registered fit parameters")
        if "fit_parameter" in prop["method_definition"]:
            fail(prop["id"], "fit parameter metadata is restricted to registered fit parameters")
        return
    if (prop["evidence_kind"] != "published_measurement_derived_reference"
            or prop["determination_basis"] != "source_reports_calculation"):
        fail(prop["id"], "moisture-derived quantities require measurement-derived evidence and calculation basis")
    method = prop["method_definition"]
    if quantity in FIT_QUANTITIES:
        expected_response = RESPONSE_BY_QUANTITY[quantity]
        expected_role = ROLE_BY_QUANTITY[quantity]
        if method["type"] != "source_reported_moisture_response_fit":
            fail(prop["id"], "moisture regression parameter requires the moisture-response-fit method")
        parameter = method["fit_parameter"]
        if (parameter["response_quantity"], parameter["parameter_role"]) != (expected_response, expected_role):
            fail(prop["id"], "fit parameter response/role does not match its registered quantity")
        expected_equation = {
            "tensile_modulus": "E=aE·w+E0",
            "tensile_strength": "σ=aσ·w+σ0",
            "equilibrium_swelling_strain": "ε=a_w·w∞+ε_0",
        }[expected_response]
        if "".join(parameter["equation"].split()) != "".join(expected_equation.split()):
            fail(prop["id"], "fit parameter equation does not match the source model")
        if not parameter["model_id"].startswith("aniskevich2023:"):
            fail(prop["id"], "fit model ID must identify the source and model")
        if "w=(m−m0)/m0×100%" not in parameter["input_variable_definition"]:
            fail(prop["id"], "fit input definition must retain the source mass-change basis")
        if expected_response == "equilibrium_swelling_strain" and "w∞" not in parameter["input_variable_definition"]:
            fail(prop["id"], "swelling fit input definition must identify equilibrium moisture content")
    else:
        if method["type"] != "source_reported_moisture_sorption_calculation":
            fail(prop["id"], "sorption calculations require the moisture-sorption calculation method")
        if "fit_parameter" in method:
            fail(prop["id"], "sorption calculations cannot carry fit-parameter metadata")


def validate_signed_fit_value(prop, fail, unit_dimensions, spellings):
    if prop["quantity"] not in SIGNED_FIT_QUANTITIES:
        return False
    value = prop["reported_value"]
    expected_units = {
        "tensile_modulus_moisture_fit_slope": ("pressure_per_mass_percentage_point", "GPa_per_mass_percentage_point"),
        "tensile_strength_moisture_fit_slope": ("pressure_per_mass_percentage_point", "MPa_per_mass_percentage_point"),
        "equilibrium_swelling_strain_moisture_fit_slope": ("dimensionless", "swelling_strain_per_mass_percentage_point"),
        "equilibrium_swelling_strain_moisture_fit_intercept": ("dimensionless", "percent"),
    }
    expected_dimension, expected_unit = expected_units[prop["quantity"]]
    if (value["unit_code"] not in unit_dimensions
            or unit_dimensions[value["unit_code"]] != expected_dimension
            or value["unit_code"] != expected_unit
            or value["unit_text"].strip() not in spellings[value["unit_code"]]):
        fail(prop["id"], "moisture-fit coefficient requires its registered signed unit")
    import re
    pattern = r"^-?(?:0|[1-9][0-9]{0,23})(?:\.[0-9]{1,24})?(?![\s\S])"
    if not re.fullmatch(pattern, value["number"]) or value["value_text"].strip() != value["number"]:
        fail(prop["id"], "signed fit coefficient must preserve its exact source scalar")
    return True


def validate_groups(properties, fail):
    groups = {}
    for prop in properties:
        if prop["quantity"] not in FIT_QUANTITIES:
            continue
        parameter = prop["method_definition"]["fit_parameter"]
        key = (prop["source_id"], prop["material_state_id"], parameter["model_id"])
        groups.setdefault(key, []).append((prop["id"], parameter["response_quantity"], parameter["parameter_role"]))
    for key, members in groups.items():
        if len(members) != 2 or {member[2] for member in members} != {"slope", "intercept"} or len({member[1] for member in members}) != 1:
            fail(key[2], "each moisture response fit must retain exactly one same-response slope/intercept pair")
