"""Read-only identity migration feasibility fixture; NOT a catalog migration.

Run from repo root:
  PYTHONPATH=. python experimental/dot-independent-development/20261230/guadua_identity_compatibility.py

WFO June 2025 snapshot accepts Guadua angustifolia Kunth, species ID
wfo-0000873500: https://wfoplantlist.org/taxon/wfo-0000873500-2025-06
Kew's accepted name agrees, https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:1074014-2
(inspected 2026-12-31). Both Colombia and Ecuador are in its native range.
Neither establishes experimental equivalence. Caña Mansa is the Padilla study's
biotype, not an independently established formal botanical variety.

Native exact identity_id filters and database text lookup select all linked
states, so adding a different-country state under the historical Drury identity
would silently broaden the old lookup. The native reviewed wood exclusion also
rejects tagging the retained identity itself with its excluded accepted WFO ID
in the imported woody-tissue scope. A safe migration needs explicit revised
exclusion/identity policy and backwards-compatible scoped lookup semantics.

This fixture proves the existing lookup and both barriers, and demonstrates a
candidate-only species discovery projection that does not change the native
legacy record or the stored identity count. It does not supply a formally
validated taxonomy record, add aliases to the runtime, or change any table.
The temporary thought experiment contains a deliberately NON-SCIENTIFIC sentinel
record; it is used only for Database referential/query behavior, never for the
scientific validator or a published result.
"""
from copy import deepcopy
import json

from materials_boundaries.catalog import query_catalog
from materials_boundaries.database import Database
from materials_boundaries._material_derivation import TISSUE, validate_baseline_exclusions
from guadua_admission_gate import GROUPS, IDENTITY, SNAPSHOT, SOURCE, check_candidate, full_candidate

TAXON = 'wfo-0000873500'
DRURY_SOURCE = 'drury_2023_bamboo_compression'
DRURY_STATE = 'state_drury2023_guadua_bamboo_culm'
DRURY_PROPERTY = 'refprop_drury2023_guadua_bamboo_culm_mass_density'
SENTINEL_STATE = 'state_synthetic_non_scientific_scope_probe'
SENTINEL_PROPERTY = 'refprop_synthetic_non_scientific_scope_probe'
SENTINEL_SOURCE = 'synthetic_non_scientific_scope_probe'


def scoped_legacy(db):
    return list(db.records(query=IDENTITY, source=DRURY_SOURCE))


def species_projection(db, taxon):
    if taxon != TAXON:
        raise KeyError(taxon)
    rows = [full_candidate(height) for height in GROUPS]
    for row in rows:
        check_candidate(row)
    return dict(taxon_id=TAXON, accepted_name='Guadua angustifolia Kunth',
                scope='candidate_discovery_only_not_native_catalog',
                botanical_species_count=1, native_identity_delta=0,
                cohorts=[dict(cohort='Drury 2023 Colombia', admission='existing_catalog',
                              records=scoped_legacy(db)),
                         dict(cohort='Padilla 2023 Ecuador Caña Mansa',
                              admission='held_candidate_only', source_version=SOURCE,
                              records=rows)])


def expect_excluded(identities):
    try:
        validate_baseline_exclusions(dict(identities=identities))
    except ValueError as error:
        assert 'duplicates a retained baseline identity' in str(error), error
    else:
        raise AssertionError('expected reviewed baseline exclusion')


def main():
    db = Database()
    assert db.snapshot == SNAPSHOT
    original = db.identities[IDENTITY]
    exact_native = query_catalog('materials', identity_id=IDENTITY)
    assert [r['id'] for r in exact_native['records']] == [DRURY_STATE]
    assert exact_native['records'][0]['property_ids'] == [DRURY_PROPERTY]
    legacy = list(db.records(query=IDENTITY))
    assert legacy == scoped_legacy(db) and len(legacy) == 1
    assert legacy[0]['property']['reported_value']['number'] == '655'
    assert legacy[0]['property']['reported_value']['unit_code'] == 'kg/m^3'
    assert 'Colombia' in original['identity_scope']

    # Native exclusion behavior, not a complete canonical_taxon schema record.
    taxon = dict(accepted_taxon_id=TAXON, tissue_scope=TISSUE)
    validate_baseline_exclusions(dict(identities=[original]))
    expect_excluded([dict(original, canonical_taxon=taxon)])
    expect_excluded([original, dict(id='mat_synthetic_second_identity', canonical_taxon=taxon)])

    # Construct a tiny disposable referential graph. No invented numerical
    # evidence: the sentinel property is intentionally not a scientific row.
    tiny = {'materials': dict(schema_version='1.0.0', identities=[original], grades=[],
                              records=[db.states[DRURY_STATE]]),
            'reference_properties': dict(schema_version='1.0.0', records=[db.properties[DRURY_PROPERTY]]),
            'sources': dict(schema_version='1.0.0', records=[db.sources[DRURY_SOURCE]])}
    tiny = deepcopy(tiny)
    tiny['materials']['records'].append(dict(id=SENTINEL_STATE, identity_id=IDENTITY,
                                             grade_id=None, property_ids=[SENTINEL_PROPERTY],
                                             name='SYNTHETIC non-scientific query scope sentinel'))
    tiny['reference_properties']['records'].append(dict(id=SENTINEL_PROPERTY, version='1.0.0',
                    material_state_id=SENTINEL_STATE, source_id=SENTINEL_SOURCE,
                    quantity='synthetic_scope_probe_only', reported_value=None))
    tiny['sources']['records'].append(dict(id=SENTINEL_SOURCE, title='SYNTHETIC probe only'))
    probe = Database(tiny)  # Referential checks only; not scientific validation.
    broad = list(probe.records(query=IDENTITY))
    assert {r['record_id'] for r in broad} == {DRURY_PROPERTY, SENTINEL_PROPERTY}
    assert len(scoped_legacy(probe)) == 1
    # Snapshot fingerprint differs for the synthetic graph; all original data
    # fields in the explicit source-filtered record must still agree.
    def without_snapshot(record):
        return {k: v for k, v in record.items() if k != 'database_snapshot'}
    assert without_snapshot(scoped_legacy(probe)[0]) == without_snapshot(legacy[0])

    discovery = species_projection(db, TAXON)
    assert discovery['botanical_species_count'] == 1 and discovery['native_identity_delta'] == 0
    first, second = discovery['cohorts']
    assert first['records'] == legacy
    assert [r['height'] for r in second['records']] == ['bottom', 'middle', 'top']
    assert [r['n'] for r in second['records']] == [13, 12, 12]
    assert [r['mean'] for r in second['records']] == ['49.55', '44.02', '41.80']
    assert all(not row['formal_admission'] and row['density_basis'] is None
               and not row['paired_moisture'] for row in second['records'])
    db._require_unchanged()
    print(json.dumps(dict(snapshot=db.snapshot, native_identities=len(db.identities),
                          native_properties=len(db.properties), native_legacy_property=DRURY_PROPERTY,
                          exact_native_lookup_states=len(exact_native['records']),
                          synthetic_unscoped_lookup_records=len(broad),
                          synthetic_scoped_lookup_records=len(scoped_legacy(probe)),
                          exclusion_probes_rejected=2, projection_species_count=1,
                          projection_existing_cohorts=1, projection_held_cohorts=1,
                          projection_held_strength_summaries=3,
                          native_delta=0, migration='held_not_implemented'), indent=2))


if __name__ == '__main__':
    main()
