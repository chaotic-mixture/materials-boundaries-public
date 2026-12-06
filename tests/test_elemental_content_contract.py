"""Fictional XRF mass contents and source-role boundaries, never real assays."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from jsonschema import Draft202012Validator
from materials_boundaries._elemental_content_contract import QUANTITY, UNIT, FACT_FIELDS
from materials_boundaries.material_references import _PROPERTIES_SCHEMA, validate_material_catalog
from materials_boundaries.material_presentation import render_material_catalog, material_labels
from materials_boundaries.database import Database, read_snapshot
from test_continuous_shear_contract import fixture as shear_fixture
from test_material_uncertainty_contract import uncertainty_catalog
from test_material_reported_measures_contract import synthetic_reported_measures_catalog
from test_tga_endpoint_contract import add_clone


def fixture(graph=None):
    graph=shear_fixture(graph);p=graph[1]['records'][0]
    old=p.pop('continuous_shear_definition');p.pop('shear_rate');p.pop('shear_temperature')
    unknown=deepcopy(old['sample_preparation_conditioning'])
    for name in ('temperature','conditioning','loading_rate'):p['conditions'][name]=deepcopy(unknown)
    p.update(quantity=QUANTITY,quantity_dimension='dimensionless',source_property_label='Fictional source P content,wt.%')
    p['reported_value'].update(number='3.9',value_text='3.9',unit_code=UNIT,unit_text='wt.%')
    for e in p['evidence']:
        if 'reported_value' in e['supports']:e['locator']='FictionalTable,rowA,Pcolumn'
    cell_evidence=deepcopy([e for e in p['evidence'] if 'reported_value' in e['supports']])
    for e in cell_evidence:e['supports']=['reported_value','classification']
    p['elemental_analyte']=dict(status='reported',symbol='P',evidence=deepcopy(cell_evidence),notes='Source-labelled P,not phosphorus speciation.')
    p['elemental_content_definition']=dict(basis=QUANTITY,method_family='source_reported_XRF',
        state_basis='source_resin_elemental_characterization_context',
        source_result_cell=dict(table_id='FictionalTable',row_key='rowA',column_key='P',evidence=deepcopy(cell_evidence)),
        **{name:deepcopy(unknown) for name in FACT_FIELDS},evidence=deepcopy(old['evidence']),
        notes='Fictional partial elemental mass percentage,not complete composition or certified purity.')
    return graph


class ElementalContentContractTests(unittest.TestCase):
    def test_public_schema_and_32_legacy_branches_and_definitions(self):
        root=Path(__file__).resolve().parents[1]
        public=json.loads((root/'schemas/reference_properties.schema.json').read_bytes());self.assertEqual(public,_PROPERTIES_SCHEMA)
        Draft202012Validator.check_schema(public)
        b=json.loads((root/'tests/fixtures/elemental_content_schema_baseline.json').read_text())
        digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
        self.assertGreaterEqual(len(public['$defs']['property']['oneOf']),33)
        self.assertEqual([digest(x) for x in public['$defs']['property']['oneOf'][:32]],b['old_branch_sha256'])
        for name,h in b['old_definition_sha256'].items():self.assertEqual(digest(public['$defs'][name]),h,name)

    def test_valid_graph_does_not_change_input(self):
        g=fixture();before=deepcopy(g);Draft202012Validator(_PROPERTIES_SCHEMA).validate(g[1]);validate_material_catalog(*g);self.assertEqual(g,before)

    def test_central_zero_and_100_retained_out_of_domain_held(self):
        for number in ('0','100'):
            g=fixture();g[1]['records'][0]['reported_value'].update(number=number,value_text=number);validate_material_catalog(*g)
        for number in ('-0.1','100.1','NaN','3e1','3.9\n'):
            g=fixture();g[1]['records'][0]['reported_value'].update(number=number,value_text=number)
            with self.subTest(number=number),self.assertRaises(ValueError):validate_material_catalog(*g)

    def test_wrong_roles_units_and_foreign_coordinates_rejected(self):
        for unit in ('percent','percent_elongation','percent_solvent_extraction_gel_fraction','Pa_s_continuous_shear_viscosity'):
            g=fixture();g[1]['records'][0]['reported_value'].update(unit_code=unit,unit_text='%')
            with self.subTest(unit=unit),self.assertRaises(ValueError):validate_material_catalog(*g)
        for field in ('shear_rate','shear_temperature','oscillation_frequency'):
            g=fixture();g[1]['records'][0][field]={}
            with self.assertRaises(ValueError):validate_material_catalog(*g)

    def test_analyte_explicit_and_matches_source_column(self):
        for symbol in ('C','cl','P\n',None):
            g=fixture();g[1]['records'][0]['elemental_analyte']['symbol']=symbol
            with self.assertRaises(ValueError):validate_material_catalog(*g)
        g=fixture();g[1]['records'][0]['elemental_analyte']['symbol']='Cl'
        with self.assertRaises(ValueError):validate_material_catalog(*g)

    def test_all_ten_unknown_facts_closed_null_notes_and_primary_evidence(self):
        for name in FACT_FIELDS:
            for change in ('missing','text','notes','evidence','url','status'):
                g=fixture();d=g[1]['records'][0]['elemental_content_definition'];f=d[name]
                if change=='missing':del d[name]
                elif change=='text':f['text']='invented'
                elif change=='notes':f['notes']=' '
                elif change=='evidence':f['evidence']=[]
                elif change=='url':f['evidence'][0]['url']='https://example.invalid/other.pdf'
                else:f['status']='not_applicable'
                with self.subTest(name=name,change=change),self.assertRaises(ValueError):validate_material_catalog(*g)

    def test_reported_fact_requires_method_and_condition_evidence(self):
        for supports in (['method'],['condition']):
            g=fixture();f=g[1]['records'][0]['elemental_content_definition']['reported_calibration_statement']
            f.update(status='reported',text='Fictional fundamental-parameter statement');f['evidence'][0]['supports']=supports
            with self.assertRaises(ValueError):validate_material_catalog(*g)

    def test_unknown_environment_and_preparation_cannot_borrow_rheology_or_cure(self):
        for field in ('temperature','conditioning','loading_rate'):
            g=fixture();g[1]['records'][0]['conditions'][field].update(status='reported',text='Fictional adjacent-method20C/10s^-1')
            with self.assertRaises(ValueError):validate_material_catalog(*g)
        for field in ('processing','conditioning','temper_or_heat_treatment'):
            g=fixture();g[0]['records'][0]['state'][field].update(status='reported',text='Fictional DDS cure')
            with self.assertRaises(ValueError):validate_material_catalog(*g)

    def test_same_cell_value_analyte_address_or_state_changes_are_not_new_facts(self):
        for change in ('value','analyte','address','state','definition'):
            for reverse in (False,True):
                g=fixture();p=add_clone(g);p['reported_value'].update(number='4.2',value_text='4.2')
                if change=='analyte':p['elemental_analyte']['symbol']='Cl';p['elemental_content_definition']['source_result_cell']['column_key']='Cl'
                elif change=='address':p['elemental_content_definition']['source_result_cell']['row_key']='renamedRow'
                elif change=='definition':p['elemental_content_definition']['notes']='Enriched definition,same cell'
                elif change=='state':
                    state=deepcopy(g[0]['records'][0]);state['id']+='_another';state['property_ids']=[p['id']]
                    g[0]['records'][0]['property_ids'].remove(p['id']);p['material_state_id']=state['id'];g[0]['records'].append(state)
                if reverse:g[1]['records'].reverse()
                with self.subTest(change=change,reverse=reverse),self.assertRaises(ValueError):validate_material_catalog(*g)

    def test_padded_cells_rejected_in_both_orders(self):
        for field in ('table_id','row_key','column_key'):
            for pad in (' ','\u00a0'):
                for reverse in (False,True):
                    g=fixture();p=add_clone(g);cell=p['elemental_content_definition']['source_result_cell'];cell[field]=pad+cell[field]+pad
                    if reverse:g[1]['records'].reverse()
                    with self.subTest(field=field,pad=pad,reverse=reverse),self.assertRaises(ValueError):validate_material_catalog(*g)

    def test_actual_distinct_P_and_Cl_cells_can_share_a_number_without_normalization(self):
        g=fixture();p=add_clone(g);p['elemental_analyte']['symbol']='Cl';p['elemental_content_definition']['source_result_cell']['column_key']='Cl'
        for item in [p,*[p['elemental_analyte'],p['elemental_content_definition']['source_result_cell']]]:
            for e in item['evidence']:
                if 'reported_value' in e['supports']:e['locator']='FictionalTable,rowA,Clcolumn'
        validate_material_catalog(*g)
        self.assertEqual([p['reported_value']['number'] for p in g[1]['records']],['3.9','3.9'])

    def test_absolute_amplitude_150_has_no_central_100_cap_in_both_forms(self):
        for multiple in (False,True):
            g=fixture(synthetic_reported_measures_catalog('unnamed_center_sd') if multiple else uncertainty_catalog())
            amp=g[1]['records'][0]['uncertainty']['measures'][0]['reported_value'] if multiple else g[1]['records'][0]['uncertainty']
            amp.update(number='150',value_text='150',unit_code=UNIT,unit_text='wt.%');validate_material_catalog(*g)
            amp.update(number='-1',value_text='-1')
            with self.assertRaises(ValueError):validate_material_catalog(*g)

    def test_relative_cv_150_percent_cannot_become_absolute_content(self):
        g=fixture(synthetic_reported_measures_catalog('cv'));amp=g[1]['records'][0]['uncertainty']['measures'][0]['reported_value']
        amp.update(number='150',value_text='150');self.assertEqual(amp['unit_code'],'percent');validate_material_catalog(*g)
        amp.update(unit_code=UNIT,unit_text='wt.%')
        with self.assertRaises(ValueError):validate_material_catalog(*g)

    def test_query_export_copy_and_four_language_unknowns(self):
        g=fixture();p=g[1]['records'][0];data=dict(zip(('materials','reference_properties','sources'),g));db=Database(data)
        rows=list(db.records(quantity=QUANTITY));self.assertEqual(len(rows),1)
        with tempfile.TemporaryDirectory() as folder:
            dest=Path(folder)/'elemental';db.export(dest,quantity=QUANTITY);self.assertEqual(read_snapshot(dest)[1][p['id']]['property'],p)
        rows[0]['property']['elemental_analyte']['symbol']='Cl';self.assertEqual(list(db.records(quantity=QUANTITY))[0]['property'],p)
        for language in ('en','zh','ja','de'):
            with patch('materials_boundaries.catalog.read_catalog',side_effect=lambda name:deepcopy(data[name])):
                text=render_material_catalog(g[1],'reference-properties',language)
            for key in ('elemental_analyte','elemental_content_reference_notice','code_not_verified'):
                self.assertIn(material_labels(language)[key],text)
            self.assertIn('3.9 wt.%',text)


if __name__=='__main__':unittest.main()
