"""Source-reported dielectric and piezoelectric property vocabulary."""

QUANTITY_DIMENSIONS = {
    "relative_dielectric_permittivity": "dimensionless",
    "dielectric_loss_tangent": "dimensionless",
    "piezoelectric_charge_coefficient": "length_per_voltage",
    "coercive_electric_field": "electric_field",
    "remanent_polarization": "electric_charge_per_area",
    "maximum_electric_field_induced_strain": "dimensionless",
    "negative_electric_field_induced_strain": "dimensionless",
    "mechanical_quality_factor": "dimensionless",
    "planar_electromechanical_coupling_factor": "dimensionless",
    "planar_resonance_quality_coupling_figure_of_merit": "dimensionless",
}

UNIT_DIMENSIONS = {
    "one_relative_dielectric_permittivity": "dimensionless",
    "one_dielectric_loss_tangent": "dimensionless",
    "pC_per_N_piezoelectric_charge_coefficient": "length_per_voltage",
    "uC_per_cm2_remanent_polarization": "electric_charge_per_area",
    "percent_electric_field_induced_strain": "dimensionless",
    "one_mechanical_quality_factor": "dimensionless",
    "one_planar_electromechanical_coupling_factor": "dimensionless",
    "one_planar_resonance_quality_coupling_figure_of_merit": "dimensionless",
}

UNIT_SPELLINGS = {
    "one_relative_dielectric_permittivity": {"1", "dimensionless"},
    "one_dielectric_loss_tangent": {"1", "dimensionless"},
    "pC_per_N_piezoelectric_charge_coefficient": {"pC/N"},
    "uC_per_cm2_remanent_polarization": {"µC/cm²", "μC/cm²", "uC/cm2", "µC/cm^2", "μC/cm^2"},
    "percent_electric_field_induced_strain": {"%"},
    "one_mechanical_quality_factor": {"1", "dimensionless"},
    "one_planar_electromechanical_coupling_factor": {"1", "dimensionless"},
    "one_planar_resonance_quality_coupling_figure_of_merit": {"1", "dimensionless"},
}

PROPERTY_UNIT = {
    "relative_dielectric_permittivity": "one_relative_dielectric_permittivity",
    "dielectric_loss_tangent": "one_dielectric_loss_tangent",
    "piezoelectric_charge_coefficient": "pC_per_N_piezoelectric_charge_coefficient",
    "coercive_electric_field": "kV/mm",
    "remanent_polarization": "uC_per_cm2_remanent_polarization",
    "maximum_electric_field_induced_strain": "percent_electric_field_induced_strain",
    "negative_electric_field_induced_strain": "percent_electric_field_induced_strain",
    "mechanical_quality_factor": "one_mechanical_quality_factor",
    "planar_electromechanical_coupling_factor": "one_planar_electromechanical_coupling_factor",
    "planar_resonance_quality_coupling_figure_of_merit": "one_planar_resonance_quality_coupling_figure_of_merit",
}

SIGNED_QUANTITIES = frozenset(("negative_electric_field_induced_strain",))
ZERO_ALLOWED_QUANTITIES = frozenset(("piezoelectric_charge_coefficient",))
QUANTITIES = tuple(QUANTITY_DIMENSIONS)
