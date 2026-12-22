"""Source-independent graphical rules: schema, permission and sharing contracts."""
import copy
import tempfile
import unittest
from pathlib import Path
import yaml
from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.storage import RegistryStore
from custom_components.rackcardstudio.registry.validation import ValidationError
from custom_components.rackcardstudio.registry.views import component_view

COND={'entity':'sensor.example:uptime','operator':'gte','threshold':0}
RULE={'conditions':[COND],'color':'#00FF66','percentage_sources':[{'entity':'sensor.example:rx'},{'entity':'sensor.private'}],'background':'#303538'}
ALT='alternate_state_demo_mode_poe_'

def panel(comp):
    return {'category':'panels','type':'custom','record':{'panel_name':'Power status','components':[comp]}}
def indicator(**extra):
    return {'kind':'indicator','icon':'generic-status-circle-standard-border-1px','color':'#999999',**extra}
def port(**extra):
    return {'category':'ethernet_ports','type':'rj45','record':{'port_name':'Example port',**extra}}

class VisualRulesTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup);self.ops=RegistryOperations(RegistryStore(Path(d.name)/'registry.json'));self.n=0
    def create(self,*items):
        self.n+=1;return self.ops.execute('create',request_id=f'visual-{self.n}',items=list(items))
    def view(self,ident,allowed):
        return component_view(self.ops.store.read(),self.ops.schemas,ident,lambda e:e in allowed)
    def test_no_entity_existence_or_health_requirement(self):
        self.create(port(entities={'speed':'sensor.absent:speed'},entity_units={'speed':'bps'},zone_overrides={'link-status':{'rules':[RULE]}}),panel(indicator(rules=[RULE])))
        item=self.ops.query(identifier='epc_rj45_1')['components']['ethernet_ports'][0]
        self.assertEqual(item['entity_units'],{'speed':'bps'})
        self.assertEqual(item['zone_overrides']['link-status']['rules'][0],RULE)
    def test_invalid_conditions_and_units_are_atomic(self):
        for bad in [{'operator':'gte'},{'operator':'between','threshold':2,'upper':1},{'operator':'eq','threshold':0},{'operator':'number','value':'bad'},{'operator':'gte','threshold':True},{'operator':'gte','threshold':1,'upper':5}]:
            with self.subTest(bad=bad),self.assertRaises(ValidationError):self.create(panel(indicator(rules=[{'color':'#00FF66','conditions':[bad]}])))
        for bad in [{'speed':'W'},{'not_a_role':'bps'}]:
            with self.subTest(bad=bad),self.assertRaises(ValidationError):self.create(port(entity_units=bad))
        self.assertEqual(self.ops.query(category='panels')['components']['panels'],[])
    def test_rule_condition_and_percentage_permissions(self):
        self.create(panel(indicator(rules=[RULE],**{ALT+'rules':[RULE]})))
        c=self.view('panel_custom_1',{'sensor.example'})['panel']['components'][0]
        for key in ('rules',ALT+'rules'):
            self.assertEqual(c[key][0]['conditions'][0]['entity'],'sensor.example:uptime')
            self.assertNotIn('entity',c[key][0]['percentage_sources'][1])
        c=self.view('panel_custom_1',set())['panel']['components'][0]
        self.assertNotIn('entity',c['rules'][0]['conditions'][0]);self.assertNotIn('sensor.private',str(c))
    def test_portable_export_keeps_rules_but_removes_references(self):
        self.create(panel(indicator(rules=[RULE])))
        exported=yaml.safe_load(self.ops.export_component('panel_custom_1')['yaml']);r=exported[-1]['record']['components'][0]['rules'][0]
        self.assertEqual(r['conditions'],[{'operator':'gte','threshold':0}]);self.assertEqual(r['color'],'#00FF66');self.assertEqual(r['percentage_sources'],[{},{}]);self.assertNotIn('sensor.',str(exported))
        self.ops.execute('import_component',request_id='visual-import',items=exported)
    def test_kind_and_table_rules_validation(self):
        with self.assertRaises(ValidationError):self.create(panel({'kind':'text','text':'Example','width':40,'height':10,'rules':[RULE]}))
        c={'kind':'table','html':'<table><tr><td data-color="reading">{{reading}}</td></tr></table>','width':60,'height':20,'bindings':{'reading':{'entity':'sensor.hidden','rules':[{'conditions':[COND],'color':'#00FF66'}]}}}
        self.create(panel(c));b=self.view('panel_custom_1',{'sensor.example'})['panel']['components'][0]['bindings']['reading'];self.assertNotIn('entity',b);self.assertEqual(b['rules'][0]['conditions'][0]['entity'],'sensor.example:uptime')
        c=copy.deepcopy(c);c['bindings']['reading']['rules']=[RULE]
        with self.assertRaises(ValidationError):self.create(panel(c))
