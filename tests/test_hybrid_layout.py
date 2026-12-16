"""Regression coverage for native dimensions, nested layouts, PST and backups."""
import tempfile, unittest, yaml
from pathlib import Path
from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.storage import RegistryStore
from custom_components.rackcardstudio.registry.validation import ValidationError
from custom_components.rackcardstudio.registry.views import component_view
ROOT=Path(__file__).resolve().parents[1]

class HybridLayout(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.path=Path(d.name)/'registry.json';self.ops=RegistryOperations(RegistryStore(self.path));self.i=0
    def op(self,operation,*items):
        self.i+=1;return self.ops.execute(operation,request_id=f'hybrid-{self.i}',items=list(items))
    def get(self,ident):return next(iter(self.ops.query(identifier=ident)['components'].values()))[0]
    def example(self):return self.ops.execute('import',**yaml.safe_load((ROOT/'examples/custom-layout.yaml').read_text())['data'])
    def test_perimeters_and_native_dimensions(self):
        for u in range(1,5):
            for ep in (True,False):
                for cp in (True,False):
                    n=f'{u}-{int(ep)}-{int(cp)}';p={'category':'panels','type':'custom','alias':'p','record':{'panel_name':'Panel '+n,'components':[{'kind':'graphic','icon':'connector-db9-with-screws-above'}]}}
                    c={'category':'clusters','type':'custom','alias':'c','record':{'cluster_name':'Cluster '+n,'unit_size':u,'perimeter':cp,'panels':[{'panel_id':'@p'}]}}
                    e={'category':'units','type':'equip','record':{'unit_name':'Unit '+n,'unit_size':u,'perimeter':ep,'clusters':[{'cluster_id':'@c'}]}}
                    ids=[v['id'] for v in self.op('import',p,c,e)['results']];pr,cr=self.get(ids[0]),self.get(ids[1]);self.assertEqual((pr['layout_width'],pr['layout_height']),(116,30));self.assertEqual((cr['layout_width'],cr['layout_height']),(116+10*cp,u*168-10*ep))
    def test_invalid_native_size_css_and_alternate_geometry(self):
        for comp in ({'kind':'graphic','icon':'connector-usb-c','width':31},{'kind':'graphic','icon':'connector-usb-c','alternate_state_a_b_c_icon':'connector-usb-a-above'},{'kind':'text','text':'demo','width':20,'height':10,'alternate_state_a_b_c_width':10},{'kind':'text','text':'demo','width':20,'height':10,'alternate_state_a_b_default_text':'bad'}):
            with self.subTest(comp=comp),self.assertRaises(ValidationError):self.op('create',{'category':'panels','type':'custom','record':{'panel_name':'Invalid Panel','components':[comp]}})
        with self.assertRaises(ValidationError):self.op('create',{'category':'panels','type':'custom','record':{'panel_name':'Invalid CSS','css':'.panel-content { transform: scale(2); }','components':[{'kind':'text','width':20,'height':10,'text':'demo'}]}})
    def test_cycle_overflow_and_action_ids(self):
        self.example();before=self.path.read_bytes()
        for ident,record in [('panel_custom_1',{'panels':[{'panel_id':'panel_custom_2'}]}),('cid_custom_1',{'panels':[{'panel_id':'panel_custom_2','y':150}]}),('panel_custom_1',{'actions':[{'primary':'Upper','secondary':'mode','states':['default']}]}),('panel_custom_1',{'default_action_id':'missing'})]:
            with self.subTest(record=record),self.assertRaises(ValidationError):self.op('update',{'id':ident,'record':record})
            self.assertEqual(self.path.read_bytes(),before)
        self.op('update',{'id':'panel_custom_1','record':{'actions':[{'id':'action01','trigger':'tap','primary':'demoswitch','secondary':'display','states':['poe','default']},{'trigger':'custom','primary':'demoswitch','secondary':'display','states':['default']}]}})
        panel=self.get('panel_custom_1');self.assertEqual(panel['default_action_id'],'action01');self.assertEqual([a['id'] for a in panel['actions']],['action01','action02'])
    def test_backup_and_portable(self):
        self.example();components=self.get('panel_custom_2')['components'];components[1]['entity']='sensor.local_speed';components[1]['alternate_state_demoswitch_display_poe_entity']='sensor.local_poe';self.op('update',{'id':'panel_custom_2','record':{'components':components}})
        view=component_view(self.ops.store.read(),self.ops.schemas,'panel_custom_2',lambda e:e=='sensor.local_speed')['panel'];self.assertNotIn('alternate_state_demoswitch_display_poe_entity',view['components'][1]);self.assertEqual(view['components'][1]['entity'],'sensor.local_speed')
        backup=yaml.safe_load(self.ops.backup('rack_bottom_1')['yaml']);portable=self.ops.export_component('panel_custom_2');self.assertTrue(portable['review_required']);self.assertNotIn('sensor.local_',portable['yaml']);self.assertIn('alternate_state_demoswitch_display_poe_text',portable['yaml'])
        with tempfile.TemporaryDirectory() as d:
            restored=RegistryOperations(RegistryStore(Path(d)/'r.json'));restored.execute('restore_backup',request_id='restore',items=backup);self.assertEqual(restored.query(identifier='panel_custom_2')['components']['panels'][0],self.get('panel_custom_2'))
        result=self.op('import_component',*yaml.safe_load(portable['yaml']));self.assertNotEqual(result['results'][-1]['id'],'panel_custom_2')
        with self.assertRaises(ValidationError):self.ops.export_component('rack_bottom_1')
