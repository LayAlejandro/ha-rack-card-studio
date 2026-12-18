"""Adversarial registry regressions for recovery, permissions and validation."""
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import yaml
from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.storage import RegistryStore, StorageError
from custom_components.rackcardstudio.registry.validation import ValidationError
from custom_components.rackcardstudio.registry.views import component_view
from custom_components.rackcardstudio.registry.messages import error_details
from custom_components.rackcardstudio.registry.layout_rules import GRAPHIC_COLORS

ROOT=Path(__file__).resolve().parents[1]
ALT='alternate_state_demo_mode_alert_'

def panel(name,components=None,kind='custom',**fields):
    return {'category':'panels','type':kind,'record':{'panel_name':name,'components':components if components is not None else [{'kind':'text','text':'Primary','width':20,'height':10}],**fields}}

class ForensicRegistry(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.path=Path(d.name)/'registry.json';self.ops=RegistryOperations(RegistryStore(self.path));self.n=0
    def op(self,operation,*items,**kw):
        self.n+=1;return self.ops.execute(operation,request_id=f'forensic-{self.n}',items=list(items),**kw)
    def get(self,ident):return next(iter(self.ops.query(identifier=ident)['components'].values()))[0]
    def view(self,ident,allowed):return component_view(self.ops.store.read(),self.ops.schemas,ident,lambda e:e in allowed)
    def test_F01_restore_retired_identity_and_dependencies(self):
        self.op('import',dict(panel('Child'),alias='child'),panel('Parent',[],panels=[{'panel_id':'@child'}]))
        original=self.ops.backup('panel_custom_2')['yaml'];items=yaml.safe_load(original)
        self.op('delete',{'id':'panel_custom_2'},{'id':'panel_custom_1'})
        response=self.ops.execute('restore_backup',request_id='recover',items=items)
        self.assertEqual([r['id'] for r in response['results']],['panel_custom_1','panel_custom_2'])
        self.assertEqual(self.get('panel_custom_2')['panels'][0]['panel_id'],'panel_custom_1')
        self.assertTrue(self.ops.execute('restore_backup',request_id='recover',items=items)['replayed'])
        before=self.path.read_bytes()
        with self.assertRaises(ValidationError):self.op('restore_backup',*items)
        self.assertEqual(before,self.path.read_bytes())
        self.assertEqual(self.op('create',panel('New'))['results'][0]['id'],'panel_custom_3')
    def test_F01_collision_by_numeric_id_and_rollback(self):
        self.op('create',panel('Old'));items=yaml.safe_load(self.ops.backup()['yaml'])
        self.op('replace',{'id':'panel_custom_1','type':'table','record':{'panel_name':'Retyped','components':[{'html':'<table></table>','width':10,'height':10}]},'confirm_destructive':True})
        before=self.path.read_bytes()
        with self.assertRaises(ValidationError):self.op('restore_backup',*items)
        self.assertEqual(before,self.path.read_bytes())
    def test_F02_full_backup_over_normal_batch_limit(self):
        for start,end in ((0,999),(999,1001)):
            self.op('create',*(panel(f'Panel {i}') for i in range(start,end)))
        items=yaml.safe_load(self.ops.backup()['yaml']);self.assertEqual(len(items),1001)
        new=RegistryOperations(RegistryStore(self.path.with_name('restored.json')))
        with self.assertRaises(ValidationError):new.execute('create',request_id='too-many',items=[panel(f'New {i}') for i in range(1001)])
        new.execute('restore_backup',request_id='recover-all',items=items)
        self.assertEqual(new.query(category='panels')['components']['panels'],self.ops.query(category='panels')['components']['panels'])
    def test_F02_reject_unrestorable_oversized_backup(self):
        # Multibyte data and YAML/JSON escaping have distinct size costs.
        self.op('create',*(panel(f'Large {i}',[{'kind':'text','text':'x'*2048,'width':20,'height':10} for j in range(128)],css='.component-text { color: red; }') for i in range(3)))
        self.op('create',panel('Large fourth',[{'kind':'text','text':'y'*2048,'width':20,'height':10} for j in range(128)],css='.component-text { color: red; }'))
        with self.assertRaisesRegex(ValidationError,'Backup exceeds'):self.ops.backup()
    def test_F03_F04_binding_names_and_permission_matrix(self):
        bindings={name:{'entity':'sensor.primary',ALT+'entity':'sensor.alternate','colors':{ALT+'text':'#FF0000','entities':'#00FF00'},'fallback_color':'#123456'} for name in ('config','entities','ports','actions','sensor_entity','alternate_state_a_b_c_text')}
        self.op('create',panel('Table',[{'html':'<table><tr><td>{{config}}</td></tr></table>','width':50,'height':10,'bindings':bindings}],kind='table'))
        for allowed in (set(),{'sensor.primary'},{'sensor.alternate'},{'sensor.primary','sensor.alternate'}):
            with self.subTest(allowed=allowed):
                result=self.view('panel_table_1',allowed)['panel']['components'][0]['bindings']
                self.assertEqual(set(result),set(bindings) if allowed else set())
                for binding in result.values():
                    self.assertEqual('entity' in binding,'sensor.primary' in allowed)
                    self.assertEqual(ALT+'entity' in binding,'sensor.alternate' in allowed)
                    self.assertEqual(binding['colors'][ALT+'text'],'#FF0000')
                    self.assertEqual(binding['fallback_color'],'#123456')
    def test_F04_port_status_maps_primary_and_alternate(self):
        self.op('create',{'category':'ethernet_ports','type':'rj45','record':{'port_name':'Port','entities':{'status':'sensor.primary'},ALT+'entities':{'status':'sensor.alternate'},'status_maps':{'status':{'vendor':'connected'}}}},panel('Port panel',[{'kind':'port','port_id':'epc_rj45_1'}]),{'category':'clusters','type':'swi','record':{'cluster_name':'Port cluster','columns':1,'ports':{'R01C01':{'port_id':'epc_rj45_1'}}}})
        for ident in ('panel_custom_1','cid_swi_1'):
            for allowed in (set(),{'sensor.primary'},{'sensor.alternate'},{'sensor.primary','sensor.alternate'}):
                with self.subTest(ident=ident,allowed=allowed):
                    d=self.view(ident,allowed)['definitions'][0]
                    self.assertEqual('status' in d['entities'],'sensor.primary' in allowed)
                    self.assertEqual('status' in d[ALT+'entities'],'sensor.alternate' in allowed)
                    self.assertEqual('status' in d['status_maps'],bool(allowed))
    def test_F09_reconcile_default_actions(self):
        a={'action':'select_state','primary':'demo','secondary':'mode','states':['alert']}
        self.op('create',panel('Actions',actions=[a,{**a,'trigger':'tap'}]))
        self.op('update',{'id':'panel_custom_1','record':{'actions':[{'id':'action02',**a}]}})
        self.assertEqual(self.get('panel_custom_1')['default_action_id'],'action02')
        self.op('update',{'id':'panel_custom_1','record':{'actions':[]}})
        self.assertNotIn('default_action_id',self.get('panel_custom_1'))
        self.op('update',{'id':'panel_custom_1','record':{'actions':[a]}})
        self.assertEqual(self.get('panel_custom_1')['default_action_id'],'action03')
        with self.assertRaises(ValidationError):self.op('update',{'id':'panel_custom_1','record':{'actions':[],'default_action_id':'action03'}})
    def test_F10_literal_map_keys_survive_export(self):
        colors={ALT+'text':'#FF0000','entity':'#00FF00','config':'#123456'}
        self.op('create',panel('Literal',[{'kind':'indicator','icon':'generic-status-rectangle-xs','colors':colors}]))
        self.assertEqual(self.get('panel_custom_1')['components'][0]['colors'],colors)
        record=yaml.safe_load(self.ops.export_component('panel_custom_1')['yaml'])[0]['record']
        self.assertEqual(record['components'][0]['colors'],colors)
    def test_F11_token_lengths(self):
        for i in range(3):
            parts=['a','b','c'];parts[i]='x'*64
            k='alternate_state_'+'_'.join(parts)+'_text'
            self.op('create',panel(f'Token {i}',[{'kind':'text','width':20,'height':10,k:'yes'}]))
            parts[i]='x'*65;k='alternate_state_'+'_'.join(parts)+'_text'
            with self.assertRaises(ValidationError):self.op('create',panel('Invalid token',[{'kind':'text','width':20,'height':10,k:'no'}]))
    def test_F12_kind_specific_fields_and_native_zones(self):
        for component in ({'kind':'indicator','icon':'connector-usb-c'}, {'kind':'indicator','icon':'generic-status-rectangle-xs','port_id':'epc_rj45_0'}, {'kind':'indicator','icon':'generic-status-rectangle-xs','source':'/local/a.png'}, {'kind':'graphic','icon':'connector-usb-c','colors':{'not-css':'#123456'}}, {'kind':'graphic','icon':'connector-usb-c','colors':{'--not-supported':'#123456'}}, {'kind':'text','width':20,'height':10,ALT+'source':'/local/a.png'}):
            with self.subTest(component=component),self.assertRaises(ValidationError):self.op('create',panel('Invalid fields',[component]))
        self.op('create',panel('Valid graphic',[{'kind':'graphic','icon':'connector-usb-c','colors':{'--connector-bg':'#123456'}}]))
        self.assertEqual(GRAPHIC_COLORS,{p.stem:sorted(set(re.findall(r'var\(\s*(--[a-z0-9-]+)',p.read_text()))) for p in (ROOT/'media').rglob('*.svg')})
    def test_F14_storage_lock_failure_and_recovery(self):
        self.ops.store.lock_path.mkdir()
        with self.assertRaises(StorageError):self.ops.query()
        self.ops.store.lock_path.rmdir()
        with patch('fcntl.flock',side_effect=OSError('injected')):
            with self.assertRaises(StorageError):self.ops.query()
        self.op('create',panel('After repair'));self.assertEqual(self.get('panel_custom_1')['panel_name'],'After repair')
    def test_F15_validation_details(self):
        result=error_details(ValidationError('Default action ID requires an action'))
        self.assertEqual(result['translation_key'],'registry_validation_detail')
        self.assertEqual(result['translation_placeholders'],{'detail':'Default action ID requires an action'})
        for path in (ROOT/'custom_components/rackcardstudio/translations').glob('*.json'):
            self.assertIn('{detail}',json.loads(path.read_text())['exceptions']['registry_validation_detail']['message'])
        self.assertEqual(error_details(StorageError('/private/path'),'registry_failure')['translation_placeholders'],{})
    def test_O02_nested_overlap_requires_custom_css(self):
        self.op('create',panel('Child'))
        component={'html':'<table></table>','width':50,'height':20}
        with self.assertRaises(ValidationError):self.op('create',panel('Overlap',[component],kind='table',panels=[{'panel_id':'panel_custom_1'}]))
        self.op('create',panel('Adjacent',[component],kind='table',panels=[{'panel_id':'panel_custom_1','x':50}]))
        self.op('delete',{'id':'panel_table_2'})
        self.op('create',panel('Layered',[component],kind='table',css='.nested-panel { z-index: 2; }',panels=[{'panel_id':'panel_custom_1'}]))
        self.op('delete',{'id':'panel_table_3'})
        with self.assertRaises(ValidationError):self.op('create',{'category':'clusters','type':'pp','record':{'cluster_name':'Overlap cluster','columns':1,'panels':[{'panel_id':'panel_custom_1'}]}})
        self.op('create',{'category':'clusters','type':'pp','record':{'cluster_name':'Adjacent cluster','columns':1,'panels':[{'panel_id':'panel_custom_1','x':52}]}})

if __name__=='__main__':unittest.main()
