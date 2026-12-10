"""Regression tests for the production Ethernet Port schema and action examples."""
import json
from pathlib import Path
import tempfile
import unittest
import yaml
from custom_components.rackcardstudio.registry.storage import RegistryStore
from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.validation import ValidationError

ROOT=Path(__file__).resolve().parents[1]
ZONES=('outer-outline','jack-outline','port-bg','jack-bg','alternate-status','link-status','trunk-status','pill-bg','pill-text')

def item(name, type_code='rj45', **properties):
    return {'category':'ethernet_ports','type':type_code,'record':{'port_name':name,**properties}}

class EthernetPorts(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'registry.json';self.ops=RegistryOperations(RegistryStore(self.path))
    def execute(self,operation,request,*items):
        return self.ops.execute(operation,request_id=request,items=list(items))
    def get(self,identifier):
        return self.ops.query(identifier=identifier)['components']['ethernet_ports'][0]
    def test_defaults_and_catalog(self):
        self.execute('create','first',item('Example RJ45'),item('Example SFP','sfp'))
        for id,mode in [('epc_rj45_1','poe'),('epc_sfp_2','optical')]:
            record=self.get(id);self.assertEqual(record['alternate_mode'],mode);self.assertEqual(record['jack_mode'],'default');self.assertEqual(record['entities'],{});self.assertTrue(record['blink_enabled'])
        self.assertEqual([r['port_id'] for r in self.ops.query(category='ethernet_ports',type_code='sfp')['components']['ethernet_ports']],['epc_sfp_0','epc_sfp_2'])
        self.assertEqual(set(self.get('epc_rj45_0')),{'port_id','port_name','port_type'})
    def test_all_associations_and_types(self):
        rules=self.ops.schemas.rule('ethernet_ports','rj45')['properties']['entities']['properties'];self.assertEqual(len(rules),100)
        self.assertEqual(rules,self.ops.schemas.rule('ethernet_ports','sfp')['properties']['entities']['properties'])
        bindings={key:f'sensor.example:{key}' for key in rules}
        self.execute('import','all',item('All RJ45 fields',entities=bindings),item('All SFP fields','sfp',entities=bindings))
        self.assertEqual(self.get('epc_rj45_1')['entities'],bindings)
        self.assertEqual(self.get('epc_sfp_2')['entities'],bindings)
    def test_all_zone_overrides(self):
        override={key:{'color':'#112233','background':'#334455','percentage_entity':'sensor.example:percentage','percentage':0,'steps':5,'cycles':5,'rate':10000,'alternate_steps':5,'alternate_cycles':5,'alternate_color':'ABCDEF'} for key in ZONES}
        self.execute('create','colors',item('Custom zone port',zone_overrides=override,pill_labels={'top':{'text':'X'},'number':{'text':'12'}},status_maps={'status':{'Up':'connected'}},fault_rules=[{'entity':'sensor.example','values':['bad'],'zone':'jack-outline'}]))
        self.assertEqual(self.get('epc_rj45_1')['zone_overrides'],override)
    def test_mode_choices(self):
        self.execute('import','modes',*[item(f'Port {t} {m}',t,alternate_mode=m,jack_mode='flow') for t in ('rj45','sfp') for m in ('default','flow','poe','optical')]);self.assertEqual(len(self.ops.query(category='ethernet_ports',include_generic=False)['components']['ethernet_ports']),8)
    def test_bad_values_are_atomic(self):
        self.execute('create','initial',item('Initial port'));before=self.path.read_bytes()
        for props in ({'port_type':'sfp'},{'entities':{'no_such_key':'sensor.example'}},{'entities':{'status':''}},{'entities':{'status':'sensor.example:bad:attribute'}},{'entities':{'status':'SENSOR.example'}},{'zone_overrides':{'no-zone':{'color':'FFFFFF'}}},{'zone_overrides':{'jack-bg':{'color':'url(x)'}}},{'zone_overrides':{'jack-bg':{'percentage':101}}},{'blink_timing':{'jack-bg':{'rate':2499}}},{'blink_enabled':'true'},{'alternate_mode':'POE'},{'jack_mode':'optical'},{'pill_labels':{'number':{'text':'123'}}},{'fault_rules':[{'entity':'sensor.example','values':[]}]},{'orientation':'above'},{'port_id':'epc_rj45_8'}):
            with self.subTest(props=props), self.assertRaises(ValidationError):self.execute('create','bad',item('Valid port'),item('Invalid port',**props))
            self.assertEqual(self.path.read_bytes(),before)
    def test_replace_retype(self):
        self.execute('create','create',item('Changing port',alternate_mode='flow'))
        result=self.execute('replace','retype',{'id':'epc_rj45_1','type':'sfp','record':{'port_name':'Changing port'}})
        self.assertEqual(result['results'][0]['id'],'epc_sfp_1');self.assertEqual(self.get('epc_sfp_1')['alternate_mode'],'optical')
    def test_examples(self):
        for filename in ('ethernet-ports.yaml','generic-switch-example.yaml'):
            for action in yaml.safe_load_all((ROOT/'examples'/filename).read_text()):
                op=action['action'].split('.')[1];data=action['data']
                if op in ('create','import'):self.ops.execute(op,request_id=data['request_id'],items=data['items'])
                else:
                    filters={('type_code' if k=='type' else k):v for k,v in data.items()};getattr(self.ops,op)(**filters)
        self.assertEqual(len(self.ops.query(category='ethernet_ports',include_generic=False)['components']['ethernet_ports']),4)
    def test_popup_schema_covers_associations(self):
        schema=json.loads((ROOT/'custom_components/rackcardstudio/schemas/ethernet_ports.json').read_text());keys={x['key'] for rows in schema['popup_groups'].values() for x in rows}|{x['key'] for g in schema['optical_groups'] for x in g['sensors']}
        self.assertEqual(keys,set(schema['shared']['properties']['entities']['properties']))
