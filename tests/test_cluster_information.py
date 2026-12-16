"""Status-free geometry and external information-area registry rules."""
import json
import tempfile
import unittest
from pathlib import Path
import yaml
from custom_components.rackcardstudio.registry.cluster_rules import cluster_dimensions
from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.storage import RegistryStore
from custom_components.rackcardstudio.registry.validation import ValidationError

ROOT = Path(__file__).resolve().parents[1]


def cluster(name, kind='swi', **record):
    return {'category':'clusters','type':kind,'record':{'cluster_name':name,**record}}


def table(position, *kinds):
    return {'position':position,'type':'table','rows':[{'kind':kind} if isinstance(kind,str) else kind for kind in kinds]}


class ClusterInformationTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.ops=RegistryOperations(RegistryStore(Path(tmp.name)/'registry.json'));self.n=0

    def execute(self, op, *items):
        self.n+=1
        return self.ops.execute(op,request_id=f'test-{self.n}',items=list(items))

    def get(self, id):
        return self.ops.query(identifier=id)['components']['clusters'][0]

    def test_legacy_records_keep_integrated_geometry_without_new_fields(self):
        self.execute('create',cluster('Existing switch',rows=2,columns=8,show_port_numbers=True,show_description=True))
        old=self.get('cid_swi_1');self.assertNotIn('graphic_style',old);self.assertNotIn('information_areas',old)
        self.assertEqual(cluster_dimensions(old),(440,158))
        self.execute('create',cluster('Another switch'))
        self.assertEqual(self.get('cid_swi_1'),old)

    def test_status_free_dimensions_and_passive_geometry(self):
        for i,(kind,medium,height) in enumerate([('swi','rj45',106),('swi','sfp',96),('pp','rj45',106)],1):
            id=self.execute('create',cluster('Status free '+str(i),kind,port_type=medium,rows=2,columns=2,graphic_style='status_free'))['results'][0]['id']
            self.assertEqual(cluster_dimensions(self.get(id)),(136 if medium=='sfp' else 116,158))
        id=self.execute('create',cluster('Mixed console','con',rows=2,columns=2,ports={'R01C01':{'connector':'sfp'},'R01C02':{'connector':'usb-c'},'R02C01':{'connector':'rj45'},'R02C02':{'connector':'sfp'}}))['results'][0]['id']
        self.assertEqual(cluster_dimensions(self.get(id)),(136,158))

    def test_table_height_and_label_replacement(self):
        indicator={'kind':'indicator','icon':'generic-status-rectangle-standard','zone':'link-status'}
        id=self.execute('create',cluster('External switch',rows=2,columns=8,graphic_style='status_free',show_port_numbers=True,information_areas=[table('above','number',indicator,'direction')]))['results'][0]['id']
        self.assertEqual(cluster_dimensions(self.get(id)),(440,158))
        self.execute('update',{'id':id,'record':{'show_description':True,'information_areas':[table('below','number',indicator,'direction'),table('between','description')]}})
        self.assertEqual(cluster_dimensions(self.get(id)),(440,158))

    def test_invalid_areas_atomic(self):
        for areas in [[table('between','number')],[table('above',{'kind':'indicator','icon':'invalid','zone':'link-status'})],[table('above',{'kind':'indicator','icon':'generic-status-circle-small'})],[{'position':'above','type':'image','height':12,'source':'javascript:bad.svg'}],[{'position':'above','type':'image','height':12,'source':'/local/a.mp4'}],[{'position':'above','type':'table','rows':[{'kind':'number','zone':'link-status'}]}]]:
            with self.subTest(areas=areas),self.assertRaises(ValidationError):self.execute('create',cluster('Rejected area',information_areas=areas))
        with self.assertRaises(ValidationError):self.execute('create',cluster('Passive indicator','pp',information_areas=[table('above',{'kind':'indicator','icon':'generic-status-circle-small','zone':'link-status'})]))
        self.assertEqual(self.ops.query(category='clusters')['components']['clusters'],[])

    def test_pst_keeps_information_graphics_fixed(self):
        prefix='alternate_state_demo_mode_alert_'
        indicator={'kind':'indicator','icon':'generic-status-circle-small','zone':'link-status'}
        for areas in [
            [table('above',{**indicator,prefix+'icon':'generic-status-circle-small'})],
            [table('above',{**indicator,prefix+'icon':'generic-status-circle-medium'})],
            [{'position':'above','type':'image','height':12,'source':'/local/a.png',prefix+'source':'/local/b.png'}],
        ]:
            with self.subTest(areas=areas),self.assertRaises(ValidationError):
                self.execute('create',cluster('Invalid alternate',information_areas=areas))
        cid=self.execute('create',cluster('Indicator outline',information_areas=[table('above',{**indicator,prefix+'border_color':'#FF0000'})]))['results'][0]['id']
        self.assertEqual(self.get(cid)['information_areas'][0]['rows'][0][prefix+'border_color'],'#FF0000')

    def test_inherited_area_cleanup_on_confirmed_conversion(self):
        indicator={'kind':'indicator','icon':'generic-status-circle-small','zone':'link-status'}
        id=self.execute('create',cluster('Converted switch',rows=2,information_areas=[table('above','number',indicator),table('between','description')]))['results'][0]['id']
        with self.assertRaises(ValidationError):self.execute('update',{'id':id,'record':{'rows':1},'type':'pp'})
        result=self.execute('update',{'id':id,'record':{'rows':1},'type':'pp','confirm_destructive':True})
        self.assertEqual(self.get(result['results'][0]['id'])['information_areas'],[table('above','number')])

    def test_unit_bounds_and_portable_image_privacy(self):
        source='/local/private-location.svg'
        item=cluster('Image cluster',rows=2,graphic_style='status_free',information_areas=[{'position':'above','type':'image','height':20,'source':source}]);item['alias']='c'
        unit={'category':'units','type':'equip','record':{'unit_name':'Example equipment','clusters':[{'cluster_id':'@c'}]}}
        result=self.execute('import',item,unit);cid,uid=[x['id'] for x in result['results']]
        old=self.get(cid)
        with self.assertRaises(ValidationError):self.execute('update',{'id':cid,'record':{'information_areas':[{'position':'above','type':'image','height':100,'source':source}]}})
        self.assertEqual(self.get(cid),old)
        bundle=yaml.safe_load(self.ops.export_unit(uid)['yaml']);exported=next(i['record'] for i in bundle if i['category']=='clusters')
        self.assertIn(source,str(bundle));self.assertEqual(exported['graphic_style'],'status_free');self.assertEqual(exported['information_areas'][0]['height'],20);self.assertEqual(exported['information_areas'][0]['source'],source)
        self.execute('import_unit',*bundle)

    def test_examples_and_artwork(self):
        example=yaml.safe_load((ROOT/'examples/cluster-information-areas.yaml').read_text());r=self.ops.execute('import',**example['data']);self.assertEqual(len(r['results']),9)
        f=ROOT/'custom_components/rackcardstudio/frontend'
        js=(f/'rackcardstudio-icons.js').read_text();bundle=json.loads('{' + js.split('Object.freeze({',1)[1].split('\n});',1)[0] + '}')
        for p in (ROOT/'media').rglob('*.svg'):
            self.assertEqual(bundle['rackcardstudio:'+p.stem],p.read_text())
