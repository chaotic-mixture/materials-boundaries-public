"""Source-reported ionic conductivity vocabulary."""

QUANTITY_DIMENSIONS = {
    "ionic_conductivity": "electric_conductivity",
}

UNIT_DIMENSIONS = {
    "S_per_cm": "electric_conductivity",
    "S_per_m": "electric_conductivity",
}

UNIT_SPELLINGS = {
    "S_per_cm": {"S cm−1", "S cm-1", "S/cm", "S cm^-1"},
    "S_per_m": {"S m−1", "S m-1", "S/m", "S m^-1"},
}

PROPERTY_UNIT = {
    "ionic_conductivity": "S_per_cm",
}

QUANTITIES = tuple(QUANTITY_DIMENSIONS)
