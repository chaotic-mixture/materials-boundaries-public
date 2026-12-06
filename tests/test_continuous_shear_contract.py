"""Fictional resin rheology contracts; never laboratory measurements."""
from copy import deepcopy
import json
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator
from materials_boundaries._continuous_shear_contract import QUANTITY, UNIT, FACT_FIELDS
from materials_boundaries.database import Database, read_snapshot
from materials_boundaries.material_references import _PROPERTIES_SCHEMA, validate_material_catalog
from materials_boundaries.material_presentation import material_labels, render_material_catalog
from test_material_reference_contract import synthetic_mean_catalog
from test_material_uncertainty_contract import uncertainty_catalog
from test_material_reported_measures_contract import synthetic_reported_measures_catalog
from test_tga_endpoint_contract import add_clone


def fixture(graph=None):
    default = graph is None
    graph = synthetic_mean_catalog() if graph is None else graph
    prop = graph[1]['records'][0]
    prop.update(quantity=QUANTITY, quantity_dimension='pressure_time', density_basis=None,
                source_property_label='Fictional continuous shear viscosity')
    prop['reported_value'].update(number='12.50', value_text='12.50', unit_code=UNIT, unit_text='Pa.s')
    prop['method_definition'].update(type='source_reported_conventional', extraction_window=None)
    prop.pop('derivation', None)
    if default:
        prop.update(uncertainty=None, uncertainty_status='not_reported_in_inspected_source',
                    uncertainty_note='Fictional source does not report uncertainty.')
    evidence = deepcopy(prop['method_definition']['evidence'])
    for e in evidence: e['supports'] = ['method', 'condition']
    unknown = dict(status='not_verified', text=None, evidence=deepcopy(evidence),
                   notes='Fictional source does not establish this preparation or method fact.')
    prop['conditions']['direction'] = deepcopy(unknown)
    for key in ('processing', 'conditioning', 'temper_or_heat_treatment'):
        graph[0]['records'][0]['state'][key] = deepcopy(unknown)
    cell_evidence = deepcopy([e for e in prop['evidence'] if 'reported_value' in e['supports']
                             and e['url'] == prop['source_document']['url']])
    for e in cell_evidence: e['supports'] = ['reported_value', 'condition', 'classification']
    prop['continuous_shear_definition'] = dict(basis='source_reported_continuous_shear_viscosity',
        state_basis='source_resin_rheology_context',
        source_result_cell=dict(table_id='FictionalTable', row_key='FictionalResin',
                                column_key='23C', evidence=deepcopy(cell_evidence)),
        **{n: deepcopy(unknown) for n in FACT_FIELDS}, evidence=deepcopy(evidence),
        notes='Fictional resin context; no steady-state, Newtonian or hardener assertion.')
    for name, number, code, spelling in (('shear_rate', '10', 'per_s_continuous_shear_rate', 's^-1'),
                                        ('shear_temperature', '23', 'degC', '°C')):
        prop[name] = dict(status='reported', number=number, value_text=number, unit_code=code,
                          unit_text=spelling, evidence=deepcopy(cell_evidence),
                          notes='Fictional source coordinate, no inferred rate conversion.')
    return graph


class ContinuousShearContractTests(unittest.TestCase):
    def test_all_31_legacy_branches_and_definitions_are_preserved(self):
        baseline=json.loads((Path(__file__).resolve().parent/'fixtures/continuous_shear_schema_baseline.json').read_text())
        digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
        self.assertGreaterEqual(len(_PROPERTIES_SCHEMA['$defs']['property']['oneOf']),33)
        self.assertEqual([digest(x) for x in _PROPERTIES_SCHEMA['$defs']['property']['oneOf'][:31]],baseline['old_branch_sha256'])
        for name, expected in baseline['old_definition_sha256'].items():
            self.assertEqual(digest(_PROPERTIES_SCHEMA['$defs'][name]),expected,name)

    def test_schema_runtime_and_fictional_catalog(self):
        public = json.loads((Path(__file__).resolve().parents[1]/'schemas/reference_properties.schema.json').read_bytes())
        self.assertEqual(public, _PROPERTIES_SCHEMA)
        Draft202012Validator.check_schema(public)
        graph = fixture(); before = deepcopy(graph)
        Draft202012Validator(public).validate(graph[1]); validate_material_catalog(*graph)
        self.assertEqual(graph, before)

    def test_wrong_quantity_units_and_oscillation_metadata_rejected(self):
        for key, value in [('quantity', 'oscillatory_complex_viscosity_magnitude'),
                           ('quantity_dimension', 'area_per_time'), ('oscillation_frequency', {})]:
            g=fixture();g[1]['records'][0][key]=value
            with self.subTest(key=key), self.assertRaises(ValueError): validate_material_catalog(*g)
        for unit in ['kPa_s_complex_viscosity', 'MPa', 'm^2/s']:
            g=fixture();g[1]['records'][0]['reported_value'].update(unit_code=unit, unit_text=unit)
            with self.subTest(unit=unit), self.assertRaises(ValueError): validate_material_catalog(*g)

    def test_shear_rate_is_positive_inverse_seconds_not_hz(self):
        for number, text in [('0','0'),('-1','-1'),('NaN','NaN'),('1e3','1e3'),('10.00','10.0'),('10\n','10')]:
            g=fixture();g[1]['records'][0]['shear_rate'].update(number=number,value_text=text)
            with self.subTest(number=number), self.assertRaises(ValueError): validate_material_catalog(*g)
        for unit in ['Hz','rad/s','s','percent']:
            g=fixture();g[1]['records'][0]['shear_rate'].update(unit_code=unit,unit_text=unit)
            with self.subTest(unit=unit), self.assertRaises(ValueError): validate_material_catalog(*g)

    def test_temperature_coordinate_has_own_units_precision_and_physical_floor(self):
        for number, text, code in [('-274','-274','degC'),('-1','-1','K'),('23.00','23','degC')]:
            g=fixture();g[1]['records'][0]['shear_temperature'].update(number=number,value_text=text,unit_code=code)
            with self.subTest(number=number), self.assertRaises(ValueError): validate_material_catalog(*g)

    def test_explicit_unknown_coordinates_not_defaulted(self):
        for name in ('shear_rate','shear_temperature'):
            g=fixture();c=g[1]['records'][0][name]
            c.update(status='not_verified',**{k:None for k in ('number','value_text','unit_code','unit_text')})
            validate_material_catalog(*g)
            c['number']='0'
            with self.assertRaises(ValueError): validate_material_catalog(*g)

    def test_selected_cell_and_primary_source_evidence_required(self):
        for target in ('shear_rate','shear_temperature','source_result_cell'):
            for change in ('url','locator','supports'):
                g=fixture();p=g[1]['records'][0]
                item=p['continuous_shear_definition'][target] if target=='source_result_cell' else p[target]
                item['evidence'][0][change]={'url':'https://example.invalid/other.pdf','locator':'Other cell','supports':['method']}[change]
                with self.subTest(target=target,change=change), self.assertRaises(ValueError): validate_material_catalog(*g)

    def test_source_cell_cannot_be_duplicated_by_value_coordinate_or_state_changes(self):
        for change in ('value','rate','temperature','definition','state'):
            for reverse in (False, True):
                g=fixture();p=add_clone(g)
                if change=='value': p['reported_value'].update(number='15',value_text='15')
                elif change=='rate': p['shear_rate'].update(number='20',value_text='20')
                elif change=='temperature': p['shear_temperature'].update(number='40',value_text='40')
                elif change=='definition': p['continuous_shear_definition']['notes']='Enriched definition, same cell.'
                else:
                    state=deepcopy(g[0]['records'][0]);state['id']+='_another';state['property_ids']=[p['id']]
                    g[0]['records'][0]['property_ids'].remove(p['id']);p['material_state_id']=state['id'];g[0]['records'].append(state)
                if reverse:g[1]['records'].reverse()
                with self.subTest(change=change,reverse=reverse), self.assertRaises(ValueError): validate_material_catalog(*g)

    def test_distinct_temperature_columns_are_distinct_cells(self):
        g=fixture();p=add_clone(g);p['shear_temperature'].update(number='40',value_text='40')
        p['conditions']['temperature']['text']='40 °C'
        p['continuous_shear_definition']['source_result_cell']['column_key']='40C'
        for e in p['evidence']:
            if 'reported_value' in e['supports']:e['locator']+=' /40C'
        for item in [p['shear_rate'],p['shear_temperature'],p['continuous_shear_definition']['source_result_cell']]:
            for e in item['evidence']:e['locator']+=' /40C'
        validate_material_catalog(*g)

    def test_source_cell_padding_cannot_bypass_duplicate_guard(self):
        for name in ('table_id','row_key','column_key'):
            for padding in (' ', '\u00a0'):
                for leading in (False,True):
                    for reverse in (False,True):
                        for change in ('value','coordinate','state'):
                            g=fixture();p=add_clone(g)
                            p['reported_value'].update(number='13.50',value_text='13.50')
                            if change=='coordinate':
                                p['shear_rate'].update(number='20',value_text='20')
                                p['shear_temperature'].update(number='40',value_text='40')
                                p['conditions']['temperature']['text']='40 °C'
                            elif change=='state':
                                state=deepcopy(g[0]['records'][0]);state['id']+='_another';state['property_ids']=[p['id']]
                                g[0]['records'][0]['property_ids'].remove(p['id']);p['material_state_id']=state['id'];g[0]['records'].append(state)
                            cell=p['continuous_shear_definition']['source_result_cell']
                            cell[name]=padding+cell[name] if leading else cell[name]+padding
                            if reverse:g[1]['records'].reverse()
                            with self.subTest(name=name,padding=padding,leading=leading,reverse=reverse,change=change):
                                with self.assertRaises(ValueError):validate_material_catalog(*g)
                                self.assertFalse(Draft202012Validator(_PROPERTIES_SCHEMA).is_valid(g[1]))

    def test_unknown_preparation_cannot_inherit_cured_state(self):
        for name in ('processing','conditioning','temper_or_heat_treatment'):
            g=fixture();g[0]['records'][0]['state'][name].update(status='reported',text='Fictional cured DDS specimen history')
            with self.subTest(name=name), self.assertRaises(ValueError): validate_material_catalog(*g)

    def test_unknown_facts_cannot_claim_inapplicability_or_control_characters(self):
        for name in FACT_FIELDS:
            for change in ('status','text','notes'):
                g=fixture();f=g[1]['records'][0]['continuous_shear_definition'][name]
                f[change]={'status':'not_applicable','text':'invented','notes':'bad\ntext'}[change]
                with self.subTest(name=name,change=change), self.assertRaises(ValueError): validate_material_catalog(*g)

    def test_absolute_amplitudes_and_relative_cv_remain_separate(self):
        for multiple in (False,True):
            g=fixture(synthetic_reported_measures_catalog('unnamed_center_sd') if multiple else uncertainty_catalog())
            amp=g[1]['records'][0]['uncertainty']['measures'][0]['reported_value'] if multiple else g[1]['records'][0]['uncertainty']
            amp.update(unit_code=UNIT,unit_text='Pa.s');validate_material_catalog(*g)
            amp.update(unit_code='MPa',unit_text='MPa')
            with self.assertRaises(ValueError):validate_material_catalog(*g)
        g=fixture(synthetic_reported_measures_catalog('cv'));validate_material_catalog(*g)
        amp=g[1]['records'][0]['uncertainty']['measures'][0]['reported_value']
        self.assertEqual(amp['unit_code'],'percent');amp.update(unit_code=UNIT,unit_text='Pa.s')
        with self.assertRaises(ValueError):validate_material_catalog(*g)

    def test_zero_central_value_is_not_unknown_and_negative_is_rejected(self):
        g=fixture();p=g[1]['records'][0];p['reported_value'].update(number='0',value_text='0');validate_material_catalog(*g)
        p['reported_value'].update(number='-1',value_text='-1')
        with self.assertRaises(ValueError):validate_material_catalog(*g)

    def test_consumer_export_copy_and_languages_preserve_coordinates_and_unknowns(self):
        g=fixture();p=g[1]['records'][0];data=dict(zip(('materials','reference_properties','sources'),g));db=Database(data)
        rows=list(db.records(quantity=QUANTITY));self.assertEqual(len(rows),1)
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory)/'shear';db.export(folder,quantity=QUANTITY)
            self.assertEqual(read_snapshot(folder)[1][p['id']]['property'],p)
        rows[0]['property']['shear_rate']['number']='999';self.assertEqual(list(db.records(quantity=QUANTITY))[0]['property'],p)
        for language in ('en','zh','ja','de'):
            with patch('materials_boundaries.catalog.read_catalog',side_effect=lambda name:deepcopy(data[name])):
                rendered=render_material_catalog(g[1],'reference-properties',language)
            labels=material_labels(language)
            for key in ('shear_rate','shear_temperature','continuous_shear_reference_notice','code_not_verified'):
                self.assertIn(labels[key],rendered)
            self.assertIn('12.50 Pa.s',rendered);self.assertIn('10 s^-1',rendered)


if __name__ == '__main__': unittest.main()
