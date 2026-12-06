"""Source-reported electronic conductivity vocabulary for material references."""

QUANTITY_DIMENSIONS = {
    "electrical_conductivity": "electric_conductivity",
}

UNIT_DIMENSIONS = {
    "percent_IACS": "electric_conductivity",
    "S_per_m": "electric_conductivity",
    "MS_per_m": "electric_conductivity",
}

UNIT_SPELLINGS = {
    "percent_IACS": {"%IACS", "% IACS", "percent IACS"},
    "S_per_m": {"S/m", "S m−1", "S m-1", "S m^-1"},
    "MS_per_m": {"MS/m", "MS m−1", "MS m-1", "MS m^-1"},
}

UNIT_CODES = tuple(UNIT_DIMENSIONS)
QUANTITIES = tuple(QUANTITY_DIMENSIONS)
