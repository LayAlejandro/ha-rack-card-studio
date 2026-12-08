"""Panel schema, geometry, transactional operations and scoped views."""
import sys, tempfile, unittest
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'custom_components'))
from rackcardstudio.registry.storage import RegistryStore
from rackcardstudio.registry.operations import RegistryOperations
from rackcardstudio.registry.validation import ValidationError
from rackcardstudio.registry.panel_rules import dimensions
from rackcardstudio.registry.views import component_view


def component(kind='table', **kw):
    content={'table':{'html':'<table><tr><td>{{state}}</td></tr></table>'},
             'card':{'config':{'type':'markdown','content':'Example'}},
             'media':{'source':'/local/example.png'}}[kind]
    return {'width':30,'height':148,**content,**kw}


def panel(kind='table',name='Example panel',**kw):
    return {'category':'panels','type':kind,'record':{'panel_name':name,'unit_size':1,'width':40,'components':[component(kind)],**kw}}


class PanelsTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/'registry.json';self.ops=RegistryOperations(RegistryStore(self.path));self.n=0
    def op(self,operation,*items):
        self.n+=1;return self.ops.execute(operation,request_id=f'panel-{self.n}',items=list(items))
    def get(self,id):return self.ops.query(identifier=id)['components']['panels'][0]
    def edit(self,id,record,**kw):return self.op('update',{'id':id,'record':record,**kw})
    def test_ids_and_defaults(self):
        self.op('create',panel(),panel('card','Card example'),panel('media','Media example'))
        p=self.get('panel_table_1');self.assertEqual(dimensions(p),(40,158));self.assertEqual(p['panel_type'],'table');self.assertEqual(p['components'][0]['x'],0);self.assertIsNone(p['parent_unit_id']);self.assertEqual(p['border_width']+p['padding_inside']+p['padding_outside'],5)
        self.assertEqual(self.get('panel_card_2')['components'][0]['config']['type'],'markdown');self.assertEqual(self.get('panel_media_3')['components'][0]['fit'],'contain')
        self.op('delete',{'id':'panel_card_2'});self.assertEqual(self.op('create',panel('card','Next card'))['results'][0]['id'],'panel_card_4')
    def test_all_u_sizes_and_extreme_widths(self):
        for u in range(1,5):
            self.op('create',panel(name=f'Panel size {u}',unit_size=u,width=1622,components=[component(width=1612,height=168*u-20)]))
            self.assertEqual(dimensions(self.get(f'panel_table_{u}')),(1622,168*u-10))
    def test_invalid_dimensions_and_allocation(self):
        for kw in [{'width':39},{'width':1623},{'unit_size':0},{'unit_size':5},{'width':40.5},{'unit_size':True},{'height':158},{'padding_inside':3},{'border_width':3},{'components':[]},{'components':[component(width=31)]},{'components':[component(height=149)]},{'components':[component(x=1)]},{'components':[component(y=1)]}]:
            with self.subTest(kw=kw),self.assertRaises(ValidationError):self.op('create',panel(**kw))
        self.assertEqual(self.ops.query(category='panels')['components']['panels'],[])
    def test_multiple_components_touch_not_overlap(self):
        self.op('create',panel(width=100,components=[component(width=45,height=148),component(width=45,height=148,x=45)]))
        before=self.path.read_bytes()
        with self.assertRaises(ValidationError):self.edit('panel_table_1',{'components':[component(width=45),component(width=45,x=44)]})
        self.assertEqual(self.path.read_bytes(),before)
    def test_remove_components_requires_confirmation(self):
        self.op('create',panel(width=100,components=[component(width=45),component(width=45,x=45)]))
        with self.assertRaises(ValidationError):self.edit('panel_table_1',{'components':[component(width=45)]})
        self.edit('panel_table_1',{'components':[component(width=45)]},confirm_destructive=True)
        self.assertEqual(len(self.get('panel_table_1')['components']),1)
    def test_border_hidden_values_retained(self):
        self.op('create',panel(show_border=False,border_width=2,padding_inside=1,border_color='#aabbcc',background_color='#123abc'))
        p=self.get('panel_table_1');self.assertEqual(p['border_width'],2);self.assertEqual(p['border_color'],'#AABBCC');self.assertEqual(p['background_color'],'#123ABC');self.assertFalse(p['show_border'])
    def test_table_binding_permissions(self):
        self.op('create',panel(components=[component(bindings={'allowed':{'entity':'sensor.allowed:temperature','colors':{'42':'#abc123'}},'denied':{'entity':'sensor.denied'}})]))
        state=self.ops.store.read();view=component_view(state,self.ops.schemas,'panel_table_1',lambda e:e=='sensor.allowed')
        self.assertEqual(set(view['panel']['components'][0]['bindings']),{'allowed'});self.assertEqual(view['panel']['components'][0]['bindings']['allowed']['colors']['42'],'#ABC123');self.assertEqual(len(self.get('panel_table_1')['components'][0]['bindings']),2)
    def test_invalid_type_specific_data(self):
        for item in [panel(components=[component(html=' ')]),panel(components=[component(bindings={'BAD':{'entity':'sensor.a'}})]),panel(components=[component(bindings={'value':{'entity':'bad'}})]),panel(components=[component(bindings={'value':{'entity':'sensor.a','colors':{'on':'red'}}})]),panel('card',components=[component('card',config={'entity':'light.a'})]),panel('card',components=[component('card',html='wrong')]),panel('media',components=[component('media',fit='invalid')])]:
            with self.subTest(item=item),self.assertRaises(ValidationError):self.op('create',item)
    def test_media_extensions_and_urls(self):
        for i,source in enumerate(['/local/a.PNG','https://example.com/a.gif?x=1','/local/a.jpeg','/local/a.svg','/local/a.webp','/local/a.jpg']):
            self.op('create',panel('media',f'Image example {i}',components=[component('media',source=source)]))
        self.op('create',panel('media','Video example',components=[component('media',source='/local/a.mp4',media_type='video',fit='stretch',muted=False,controls=True)]))
        p=self.get('panel_media_7')['components'][0];self.assertTrue(p['autoplay']);self.assertTrue(p['loop']);self.assertFalse(p['muted']);self.assertTrue(p['controls'])
        self.op('create',panel('media','Webm example',components=[component('media',source='/local/a.webm',media_type='video')]))
        for source in ['javascript:alert(1).png','//example.com/a.png','data:image/png,a.png','/local/a.mp4','/local/a.exe','https://user:pw@example.com/a.png','/local/a.png\n','/local/a\\b.png']:
            with self.subTest(source=source),self.assertRaises(ValidationError):self.op('create',panel('media','Invalid media',components=[component('media',source=source)]))
    def test_retype_requires_explicit_confirmation_and_content(self):
        self.op('create',panel())
        with self.assertRaises(ValidationError):self.edit('panel_table_1',{'components':[component('card')]},type='card')
        with self.assertRaises(ValidationError):self.edit('panel_table_1',{},type='card',confirm_destructive=True)
        result=self.edit('panel_table_1',{'components':[component('card')]},type='card',confirm_destructive=True)
        self.assertEqual(result['results'][0]['id'],'panel_card_1');self.assertEqual(self.get('panel_card_1')['panel_name'],'Example panel')
    def test_resize_requires_fit_and_unique_names(self):
        self.op('create',panel(unit_size=2,components=[component(height=316)]))
        with self.assertRaises(ValidationError):self.edit('panel_table_1',{'unit_size':1})
        with self.assertRaises(ValidationError):self.op('create',panel('media','example PANEL'))
        self.edit('panel_table_1',{'unit_size':1,'components':[component()]})
        self.assertEqual(self.get('panel_table_1')['unit_size'],1)
    def test_examples_import_and_export(self):
        example=yaml.safe_load((ROOT/'examples/panel-registry.yaml').read_text())
        self.ops.execute('import',**example['data']);result=self.ops.query(category='panels')['components']['panels'];self.assertEqual([p['panel_id'] for p in result],['panel_table_1','panel_card_2','panel_media_3']);self.assertEqual(len(result[0]['components']),2)
        self.assertEqual(len(yaml.safe_load(self.ops.export(category='panels')['yaml'])['components']['panels']),3)
    def test_card_config_retained_without_rewriting(self):
        config={'type':'vertical-stack','cards':[{'type':'button','entity':'light.example','tap_action':{'action':'toggle'}},{'type':'custom:example-card','styles':{'card':['color:red']}}]}
        self.op('create',panel('card',components=[component('card',config=config)]));self.assertEqual(self.get('panel_card_1')['components'][0]['config'],config)

if __name__=='__main__':unittest.main()
