"""Candidate-only cohort and identity admission gate (2026-12-31).

Run from the repository root:
  PYTHONPATH=. python experimental/dot-independent-development/20261230/guadua_admission_gate.py

Source: Padilla et al., version 1, DOI 10.17632/dzccmchrtt.1 (CC BY 4.0),
https://data.mendeley.com/datasets/dzccmchrtt/1 ; companion article DOI
10.1016/j.dib.2023.109969, Table 2, maximal axial load / cross-sectional
area, internode-only Ecuadorian Caña Mansa culms. See GUADUA_WORKBOOK_AUDIT.md
for original workbook hash, exact sheet/cell locators and three disputed IDs.
The workbook was not available in this run; the subset estimates are calculated
from previously audited six-decimal summaries and excluded peak stresses, NOT
another raw-workbook analysis. Published full-cohort summaries are the candidates.
The subset statistics are estimates from rounded inputs, never source results.
Full-cohort n comes from the audited workbook rows, not an assertion of independent culms.

The native generic property model has explicit reported_mean, an SD envelope,
sample_count, method, conditions.additional_conditions and source_discrepancies.
However, source/cohort scopes are free text and a plausible but different count
can pass the property-local validator. The existing Drury identity is scoped to
Colombian bamboo and has no canonical_taxon; the wood baseline exclusion maps
its species to WFO wfo-0000873500. Adding an Ecuadorian state under that identity
would misstate its scope; adding a second species identity would inflate counts.
Formal admission requires a separately reviewed species-level identity migration,
retaining source-specific Drury and Padilla states and evidence, and a cohort gate.
No catalog records, source registry, schema, identity scope or source assets are
changed here. The synthetic native negative control never leaves memory.
"""
from copy import deepcopy
from math import sqrt
import json

from materials_boundaries.database import Database
from materials_boundaries.material_references import _validate_property

SNAPSHOT = 'd835c5a0ab172f342738eb283790158d5bc939e43aed2bcb8145e0f877d06287'
IDENTITY = 'mat_drury2023_guadua_bamboo_culm'
SOURCE = '10.17632/dzccmchrtt.1'
ENDPOINT = 'internode-only axial peak compressive stress'
# n, derived mean, sample SD, published mean, published SD, omitted peak stresses
GROUPS = {
    'bottom': (13, 49.554622, 7.011909, '49.55', '7.01', ()),
    'middle': (12, 44.022206, 4.406285, '44.02', '4.41', (43.473722,)),
    'top': (12, 41.802430, 7.098530, '41.80', '7.10', (40.203108, 41.383378)),
}


def reconstructed_subset(group):
    n, mean, sd, _, _, excluded = group
    k = n - len(excluded)
    total = n * mean - sum(excluded)
    squares = (n - 1) * sd**2 + n * mean**2 - sum(x*x for x in excluded)
    return dict(n=k, mean_estimate=round(total/k, 5),
                sample_sd_estimate=round(sqrt((squares-total*total/k)/(k-1)), 5))


def full_candidate(height):
    n, _, _, mean, sd, _ = GROUPS[height]
    return dict(source_version=SOURCE, identity_crosswalk=IDENTITY, height=height,
                cohort='all_compression_specimens_at_height', n=n,
                endpoint=ENDPOINT, statistic='reported_mean', mean=mean,
                sample_sd=sd, unit='MPa', moisture_condition=None,
                paired_moisture=False, density_basis=None,
                universal_bound=False, engineering_allowable=False,
                formal_admission=False)


def check_candidate(row):
    """Source-specific gate; validates only these three frozen candidates."""
    height = row.get('height')
    bool_fields = ('paired_moisture', 'universal_bound', 'engineering_allowable', 'formal_admission')
    if (height not in GROUPS or row != full_candidate(height)
            or type(row.get('n')) is not int
            or any(type(row.get(key)) is not bool for key in bool_fields)):
        raise ValueError('candidate is not the full, source-specific compression cohort')


def main():
    db = Database()
    assert db.snapshot == SNAPSHOT
    identity = db.identities[IDENTITY]
    assert 'from Colombia' in identity['identity_scope'] and 'canonical_taxon' not in identity
    catalog_states = [state for state in db.states.values() if state['identity_id'] == IDENTITY]
    assert len(catalog_states) == 1
    assert len(catalog_states[0]['property_ids']) == 1
    assert db.properties[catalog_states[0]['property_ids'][0]]['quantity'] == 'mass_density'
    # Verify the same-species crosswalk is an exclusion from NEW identity counts.
    with open('materials_boundaries/data/wood_baseline_crosswalk_v2.json', encoding='utf-8') as f:
        crosswalk = next(x for x in json.load(f) if x['baseline_identity_id'] == IDENTITY)
    assert crosswalk['accepted_wfo_ids'] == ['wfo-0000873500']
    assert crosswalk['disposition'] == 'exclude_all_these_accepted_ids_from_new_wood_count'

    # Demonstrate the property-local validation limit using a genuine existing
    # record and an in-memory, intentionally false changed denominator only.
    original = db.properties['refprop_lou2025_snitic_sn_compressive_strength']
    _validate_property(original)
    mutant = deepcopy(original)
    mutant['sample_count']['value'] = 2
    mutant['sample_count']['scope'] = 'Synthetic mismatched subset, not source evidence.'
    assert mutant['reported_value'] == original['reported_value'] and mutant['uncertainty'] == original['uncertainty']
    _validate_property(mutant)  # Shape/role consistency cannot establish source truth.
    assert original['sample_count']['value'] == 3

    rows = [full_candidate(height) for height in GROUPS]
    for row in rows:
        check_candidate(row)
    subset = {height: reconstructed_subset(group) for height, group in GROUPS.items()}
    assert sum(row['n'] for row in rows) == 37
    assert sum(x['n'] for x in subset.values()) == 34
    middle = full_candidate('middle')
    negative = [
        dict(middle, n=11),  # Full mean/SD falsely attached to strict subset n.
        dict(middle, cohort='three_way_exact_ids_only'),
        dict(middle, paired_moisture=True, moisture_condition='10.17-11.32%'),
        dict(middle, identity_crosswalk='mat_padilla_middle'),
        dict(middle, density_basis='basic_wood_density'),
        dict(middle, universal_bound=True),
        dict(middle, formal_admission=True),
        dict(middle, paired_moisture=0),  # Numeric zero is not an explicit false flag.
    ]
    for bad in negative:
        try:
            check_candidate(bad)
        except ValueError:
            continue
        raise AssertionError('candidate gate accepted a deliberately invalid cohort/scope')
    db._require_unchanged()
    print(json.dumps(dict(snapshot=db.snapshot, identity_count=len(db.identities),
                          state_count=len(db.states), property_count=len(db.properties),
                          source_count=len(db.sources), written_records=0,
                          full_candidates=rows, strict_subset_estimates=subset,
                          positive_checks=len(rows), negative_rejections=len(negative),
                          native_mutant_showed_validation_limit=True,
                          formal_admission='held_pending_identity_migration_and_cohort_review'), indent=2))


if __name__ == '__main__':
    main()
