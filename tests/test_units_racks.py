"""Unit/Rack geometry, relationships, portable sharing and SVG source checks."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
import yaml
from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.storage import RegistryStore
from custom_components.rackcardstudio.registry.validation import ValidationError
from custom_components.rackcardstudio.registry.unit_rules import bounds, cluster_dimensions, ear_type
from custom_components.rackcardstudio.registry.views import component_view

ROOT = Path(__file__).resolve().parents[1]
NS = '{http://www.w3.org/2000/svg}'


def item(category, kind=None, alias=None, **record):
    return {'category':category,'record':record, **({'type':kind} if kind else {}), **({'alias':alias} if alias else {})}


def unit(kind='equip', name='Example Unit', alias=None, **kwargs):
    return item('units',kind,alias,unit_name=name,**kwargs)


def rack(kind='bottom', name='Example Rack', alias=None, **kwargs):
    return item('racks',kind,alias,rack_name=name,**kwargs)


def cluster(name='Example Cluster', alias=None, **kwargs):
    return item('clusters','swi',alias,cluster_name=name,**kwargs)


def panel(kind='table', name='Example Panel', alias=None, **kwargs):
    comp={'x':0,'y':0,'width':30,'height':148}
    comp.update({'table':{'html':'<table><tr><td>Example</td></tr></table>'},'card':{'config':{'type':'markdown','content':'Example'}},'media':{'source':'/local/example.png'}}[kind])
    return item('panels',kind,alias,**{'panel_name':name,'components':[comp],**kwargs})


class UnitRackTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.file=Path(tmp.name)/'registry.json';self.ops=RegistryOperations(RegistryStore(self.file));self.i=0
    def op(self, op, *items):
        self.i+=1;return self.ops.execute(op,request_id=f'test-{self.i}',items=list(items))
    def get(self, identifier):
        return next(iter(self.ops.query(identifier=identifier)['components'].values()))[0]
    def edit(self, identifier, record, **kw):
        return self.op('update',{'id':identifier,'record':record,**kw})
    def rejects(self, fn):
        before=self.file.read_bytes() if self.file.exists() else None
        with self.assertRaises(ValidationError):fn()
        self.assertEqual(self.file.read_bytes() if self.file.exists() else None,before)
    def test_category_defaults_and_colors(self):
        self.op('create',unit(None),rack(None),cluster(),panel())
        u=self.get('unit_equip_1');r=self.get('rack_bottom_1')
        self.assertEqual(u['bg_color'],'#E7E8E3');self.assertEqual(u['face_color'],'#000000');self.assertEqual(u['ear_color'],'#000000')
        self.assertEqual(r['rack_size'],6);self.assertEqual(r['numbering_direction'],'top_to_bottom');self.assertEqual(r['frame_color'],'#70757A');self.assertEqual(r['steel_color'],'#BFC5CA');self.assertEqual(r['bg_color'],'#E7E8E3');self.assertEqual(r['screw_type'],'phillips');self.assertEqual(r['wall_bolt_type'],'washer')
        self.assertEqual(self.get('cid_swi_1')['background_color'],'#000000');self.assertEqual(self.get('panel_table_1')['background_color'],'#000000')
    def test_six_types(self):
        self.op('create',unit(),unit('shelf','Shelf example'),unit('blank','Blank example'),unit('cable','Cable example'),unit('kvm','KVM example'),unit('drawer','Drawer example'))
        self.rejects(lambda:self.op('create',unit('din','Unsupported type')))
    def test_kvm_mounting_and_colors(self):
        self.op('create',unit('kvm',handle_color='#abcdef',screw_pairs=[True,False]))
        record=self.get('unit_kvm_1')
        self.assertEqual((ear_type(record),bounds(record),record['handle_color'],record['eject_color']),('1u-2hole',(1632,168),'#ABCDEF','#5B5D61'))
        for kwargs in ({'unit_size':2},{'rack_ears':'none'},{'rack_ears':'1u-3hole'},{'screw_pairs':[True]*3},{'handle_color':'transparent'},{'padding_inside':0}):
            self.rejects(lambda:self.edit('unit_kvm_1',kwargs))
    def test_drawer_all_sizes(self):
        for u in range(1,5):
            self.op('create',unit('drawer',f'Drawer {u}',unit_size=u,lock_color='#123456'))
            rec=self.get(f'unit_drawer_{u}');self.assertEqual(bounds(rec),(1632,u*168));self.assertEqual(rec['screw_pairs'],[True]*(u*2))
        self.rejects(lambda:self.edit('unit_drawer_1',{'rack_ears':'none'}))
        self.edit('unit_drawer_1',{'rack_ears':'1u-3hole'});self.assertEqual(self.get('unit_drawer_1')['screw_pairs'],[True]*3)
    def test_dring_all_styles_and_restrictions(self):
        for i,style in enumerate(('dring_4','dring_4_solid','dring_5','dring_5_solid')):
            for u in (1,2):
                self.op('create',unit('cable',f'Ring {i} {u}',unit_size=u,cable_manager_style=style,strap_color='#abcdef'))
                rec=self.get(f'unit_cable_{i*2+u}');self.assertEqual(ear_type(rec),f'{u}u-{2*u}hole');self.assertEqual(rec['strap_color'],'#ABCDEF')
        for kwargs in ({'rack_ears':'1u-3hole'},{'rack_ears':'none'},{'unit_size':3},{'strap_color':'transparent'}):
            self.rejects(lambda:self.edit('unit_cable_1',kwargs))
    def test_new_types_portable_roundtrip(self):
        for i,(kind,fields) in enumerate((('kvm',{'handle_color':'#123456','eject_color':'#654321'}),('drawer',{'lock_color':'#123456','unit_size':4}),('cable',{'cable_manager_style':'dring_5','strap_color':'#123456'}))):
            self.op('create',unit(kind,f'Private example {i}',description='Private text',**fields))
            ident=f'unit_{kind}_{i*2+1}'; text=self.ops.export_unit(ident)['yaml'];self.assertNotIn('Private',text)
            result=self.op('import_unit',*yaml.safe_load(text)); rec=self.get(result['results'][-1]['id'])
            for key,value in fields.items():self.assertEqual(rec[key],value)
    def test_new_artwork_sizes(self):
        assets=[('kvm-panel.svg',1)]+[(f'storage-drawer-{u}u.svg',u) for u in range(1,5)]+[(f'd-ring-velcro{v}-{u}u.svg',u) for v in ('','-solid','-5ring','-5ring-solid') for u in (1,2)]
        for name,u in assets:
            root=ET.parse(next((ROOT/'media').rglob(name))).getroot();self.assertEqual((root.get('width'),root.get('height')),('1632',str(168*u)))
    def test_long_description_only_units_racks(self):
        text='a'*2048
        self.op('create',unit(description=text),rack(description=text))
        self.rejects(lambda:self.edit('unit_equip_1',{'description':text+'a'}));self.rejects(lambda:self.edit('rack_bottom_1',{'description':text+'a'}))
        self.rejects(lambda:self.op('create',cluster(ports={'R01C01':{'description':'a'*513}})))
    def test_all_u_sizes_and_ears(self):
        for u in range(1,5):
            self.op('create',unit(name=f'Equipment {u}',unit_size=u))
            record=self.get(f'unit_equip_{u}');self.assertEqual(bounds(record),(1622,168*u-10));self.assertEqual(len(record['screw_pairs']),2*u);self.assertTrue(all(record['screw_pairs']))
    def test_screw_pair_selection_and_none(self):
        self.op('create',unit(rack_ears='1u-3hole',screw_pairs=[True,False,True]))
        self.assertEqual(self.get('unit_equip_1')['screw_pairs'],[True,False,True]);self.rejects(lambda:self.edit('unit_equip_1',{'rack_ears':'none'}))
        self.edit('unit_equip_1',{'rack_ears':'none'},confirm_destructive=True);self.assertEqual(self.get('unit_equip_1')['screw_pairs'],[])
        self.rejects(lambda:self.edit('unit_equip_1',{'screw_pairs':[True]}))
    def test_invalid_ears_sizes_and_transparency(self):
        for kwargs in ({'unit_size':0},{'unit_size':5},{'unit_size':True},{'unit_size':2,'rack_ears':'1u-2hole'},{'screw_pairs':[True]},{'screw_pairs':[1,0]},{'bg_color':'transparent'},{'ear_color':'transparent'},{'face_color':'transparent'},{'padding_inside':4}):
            with self.subTest(kwargs=kwargs):self.rejects(lambda:self.op('create',unit(**kwargs)))
        self.rejects(lambda:self.op('create',rack(bg_color='transparent')))
    def test_shelf_geometry_and_no_perimeter(self):
        self.op('create',unit('shelf',shelf_thickness=20,unit_size=4));self.assertEqual(bounds(self.get('unit_shelf_1')),(1632,652))
        for changes in ({'shelf_thickness':2},{'shelf_thickness':21},{'padding_inside':0},{'show_border':False},{'face_color':'#000000'}):self.rejects(lambda:self.edit('unit_shelf_1',changes))
    def test_blank_and_cable_styles(self):
        for i,style in enumerate(('vented','small_vent','solid'),1):
            self.op('create',unit('blank',f'Blank {i}',unit_size=4,blank_style=style,ridge_thickness=4));self.assertEqual(bounds(self.get(f'unit_blank_{i}')),(1632,672))
        self.op('create',unit('blank','Default blank'));self.assertEqual(self.get('unit_blank_4')['blank_style'],'vented')
        for style in ('brush','slot_simple','slot_dense'):self.op('create',unit('cable',f'Cable {style}',cable_manager_style=style,unit_size=2))
        for kind,changes in (('blank',{'rack_ears':'none'}),('cable',{'rack_ears':'none'}),('cable',{'unit_size':3}),('blank',{'ridge_thickness':0}),('blank',{'ear_color':'#000000'}),('blank',{'clusters':[]})):
            self.rejects(lambda:self.op('create',unit(kind,'Invalid unit',**changes)))
    def test_link_derived_and_detached(self):
        self.op('import',cluster(alias='c'),unit(alias='u',clusters=[{'cluster_id':'@c','horizontal_offset':100,'vertical_offset':0}]))
        self.assertEqual(self.get('cid_swi_1')['parent_unit_id'],'unit_equip_1')
        self.rejects(lambda:self.edit('cid_swi_1',{'parent_unit_id':None}));self.rejects(lambda:self.edit('unit_equip_1',{'clusters':[]}))
        self.edit('unit_equip_1',{'clusters':[]},confirm_destructive=True);self.assertIsNone(self.get('cid_swi_1')['parent_unit_id'])
    def test_overlap_and_child_edit_rollback(self):
        self.op('import',cluster('First Cluster',alias='c1',columns=2),cluster('Second Cluster',alias='c2',columns=2),unit(clusters=[{'cluster_id':'@c1'},{'cluster_id':'@c2','horizontal_offset':116}]))
        self.rejects(lambda:self.edit('cid_swi_1',{'columns':3}));self.rejects(lambda:self.edit('unit_equip_1',{'clusters':[{'cluster_id':'cid_swi_1'},{'cluster_id':'cid_swi_2','horizontal_offset':115}]}))
        self.rejects(lambda:self.op('delete',{'id':'cid_swi_1'}))
    def test_geometry_and_wrong_category(self):
        self.op('create',cluster(columns=8,rows=2,show_port_numbers=True,show_description=True,horizontal_padding_between_ports=4),panel())
        self.assertEqual(cluster_dimensions(self.get('cid_swi_1')),(454,158))
        self.rejects(lambda:self.op('create',unit(clusters=[{'cluster_id':'cid_swi_1','vertical_offset':1}])));self.rejects(lambda:self.op('create',unit(clusters=[{'cluster_id':'panel_table_1'}])))
        self.op('create',unit(clusters=[{'cluster_id':'cid_swi_1','horizontal_offset':1168}]))
    def test_panel_same_u_zero_y_and_shelf_height(self):
        self.op('create',panel())
        for kind,kw in (('equip',{'unit_size':2}),('equip',{'panels':[{'panel_id':'panel_table_1','vertical_offset':1}]}),('shelf',{'shelf_thickness':11})):
            self.rejects(lambda:self.op('create',unit(kind,**{'panels':[{'panel_id':'panel_table_1'}],**kw})))
        self.op('import',item('clusters','custom','c',cluster_name='Display',panels=[{'panel_id':'panel_table_1'}]),unit(clusters=[{'cluster_id':'@c'}]))
    def test_one_owner_and_move(self):
        self.op('import',cluster(alias='c'),unit(alias='a',clusters=[{'cluster_id':'@c'}]),unit(name='Second Unit'))
        self.rejects(lambda:self.edit('unit_equip_2',{'clusters':[{'cluster_id':'cid_swi_1'}]}))
        self.op('update',{'id':'unit_equip_1','record':{'clusters':[]},'confirm_destructive':True},{'id':'unit_equip_2','record':{'clusters':[{'cluster_id':'cid_swi_1'}]}})
        self.assertEqual(self.get('cid_swi_1')['parent_unit_id'],'unit_equip_2')
    def test_vlan_view_and_constraints(self):
        self.op('import',cluster(alias='c'),unit(clusters=[{'cluster_id':'@c'}],vlans=[{'id':2,'color':'#ABCDEF'},{'id':1,'color':'#0000FF'}]))
        view=component_view(self.ops.store.read(),self.ops.schemas,'cid_swi_1',lambda _:True)
        self.assertEqual([v['id'] for v in view['unit']['vlans']],[1,2]);self.rejects(lambda:self.edit('unit_equip_1',{'vlans':[{'id':2}]}))
        self.rejects(lambda:self.edit('unit_equip_1',{'vlans':[{'id':1},{'id':2}]}))
    def test_rack_types_and_capacity(self):
        for i,kind in enumerate(('open','bottom','both','wall','wheels','feet'),1):
            self.op('create',rack(kind,f'Rack type {i}',rack_size=42));self.assertEqual(self.get(f'rack_{kind}_{i}')['rack_size'],42)
        for cap in (0,43,True):self.rejects(lambda:self.op('create',rack(name='Invalid rack',rack_size=cap)))
    def test_rack_slots_overlap_and_resize(self):
        self.op('import',unit(name='First unit',alias='a',unit_size=2),unit(name='Second unit',alias='b',unit_size=4),rack(units=[{'unit_id':'@a','start_u':1},{'unit_id':'@b','start_u':3}]))
        self.rejects(lambda:self.edit('rack_bottom_1',{'rack_size':5}));self.rejects(lambda:self.edit('unit_equip_1',{'unit_size':3}));self.rejects(lambda:self.edit('rack_bottom_1',{'units':[{'unit_id':'unit_equip_1','start_u':2},{'unit_id':'unit_equip_2','start_u':3}]}))
        self.rejects(lambda:self.op('delete',{'id':'unit_equip_1'}));self.rejects(lambda:self.op('create',rack(name='Other rack',units=[{'unit_id':'unit_equip_1','start_u':1}])))
    def test_invisible_ears_and_rack_placement(self):
        self.op('create',unit(name='Earless equipment',rack_ears='none'))
        self.rejects(lambda:self.op('create',rack(units=[{'unit_id':'unit_equip_1','start_u':1}])))
        self.edit('unit_equip_1',{'rack_ears':'invisible'})
        self.assertEqual(self.get('unit_equip_1')['screw_pairs'],[])
        self.op('create',rack(units=[{'unit_id':'unit_equip_1','start_u':1}]))
        self.rejects(lambda:self.edit('unit_equip_1',{'rack_ears':'none'}))
        self.rejects(lambda:self.edit('unit_equip_1',{'screw_pairs':[True]}))
        self.edit('unit_equip_1',{'rack_ears':'auto'})
        self.assertEqual(self.get('unit_equip_1')['screw_pairs'],[True,True])
        self.edit('unit_equip_1',{'rack_ears':'invisible'})
        self.assertEqual(self.get('unit_equip_1')['screw_pairs'],[])
        for kind in ('shelf','blank','cable','kvm','drawer'):
            self.rejects(lambda:self.op('create',unit(kind,name=f'Invisible {kind}',rack_ears='invisible')))
        self.op('create',unit('shelf',name='Earless shelf',rack_ears='none'))
        self.rejects(lambda:self.edit('rack_bottom_1',{'units':[{'unit_id':'unit_equip_1','start_u':1},{'unit_id':'unit_shelf_2','start_u':2}]}))
        # No physical support validation, including an empty position below the unit.
        self.edit('rack_bottom_1',{'units':[{'unit_id':'unit_equip_1','start_u':3}]})
        exported=self.ops.export_unit('unit_equip_1')['yaml']
        self.assertIn('rack_ears: invisible',exported)
        result=self.op('import_unit',*yaml.safe_load(exported))
        self.assertEqual(self.get(result['results'][-1]['id'])['rack_ears'],'invisible')

    def test_retype_updates_unit_and_rack_links(self):
        self.op('import',cluster(alias='c'),unit(alias='u',clusters=[{'cluster_id':'@c'}]),rack(units=[{'unit_id':'@u','start_u':1}]))
        self.edit('unit_equip_1',{},type='shelf',confirm_destructive=True)
        self.assertEqual(self.get('rack_bottom_1')['units'][0]['unit_id'],'unit_shelf_1');self.assertEqual(self.get('cid_swi_1')['parent_unit_id'],'unit_shelf_1')
        self.edit('rack_bottom_1',{'wall_bolt_type':'hex'},type='wall');self.assertEqual(self.get('rack_wall_1')['wall_bolt_type'],'hex')
    def test_private_export_all_dependency_types(self):
        secret='PRIVATE-abc-123';entity='sensor.private_test'
        items=[item('ethernet_ports','rj45','p',port_name='Private Port',entities={'status':entity},zone_overrides={'jack-bg':{'color':'#112233','color_entity':entity}},pill_labels={'top':{'text':'X','entity':entity}},fault_rules=[{'entity':entity,'values':[secret]}],status_maps={'status':{secret:'Secret'}}),
            cluster('Private Cluster','c',ports={'R01C01':{'port_id':'@p','description':secret}}),
            panel('table','Private Table','t',components=[{'width':30,'height':148,'html':f'<table><tr><td>{secret}</td></tr></table>','css':'td{color:red}','bindings':{'data':{'entity':entity}}}]),
            panel('card','Private Card','h',components=[{'width':30,'height':148,'config':{'type':'custom:secret','entity':entity,'token':secret}}]),
            panel('media','Private Media','m',components=[{'width':30,'height':148,'source':f'https://example.test/{secret}.mp4','media_type':'video','alt':secret}]),
            item('clusters','custom','display',cluster_name='Private Display',panels=[{'panel_id':'@t','x':0},{'panel_id':'@h','x':40},{'panel_id':'@m','x':80}]),
            unit(name='Private Unit',description=secret,clusters=[{'cluster_id':'@c'},{'cluster_id':'@display','horizontal_offset':100}],vlans=[{'id':1,'name':secret,'color':'#FF0000'}])]
        self.op('import',*items);original=self.file.read_bytes();text=self.ops.export_unit('unit_equip_1')['yaml']
        for value in (entity,'Private Unit','Private Port','Private Cluster','Private Table','Private Card','Private Media','epc_rj45_1','status_maps','fault_rules','vlans','color_entity','bindings','parent_unit_id'):
            self.assertNotIn(value,text)
        self.assertIn('#112233',text);self.assertIn('https://example.test/',text);self.assertTrue(self.ops.export_unit('unit_equip_1')['review_required']);self.assertEqual(self.file.read_bytes(),original)
        bundle=yaml.safe_load(text);first=self.op('import_unit',*bundle);second=self.op('import_unit',*bundle)
        self.assertNotEqual(first['results'][-1]['id'],second['results'][-1]['id']);self.assertEqual(self.get('unit_equip_2')['description'],'');self.assertEqual(self.get('epc_rj45_2')['entities'],{})
        self.assertEqual(self.get('cid_swi_3')['ports']['R01C01']['port_id'],'epc_rj45_2')
    def test_bundle_requires_closed_dependencies(self):
        self.op('create',cluster())
        good=[cluster(alias='c'),unit(alias='u',clusters=[{'cluster_id':'@c'}])]
        bad=deepcopy(good);bad[1]['record']['clusters'][0]['cluster_id']='cid_swi_1';self.rejects(lambda:self.op('import_unit',*bad))
        self.rejects(lambda:self.op('import_unit',*good,unit(name='Extra Unit',alias='extra')))
        self.rejects(lambda:self.op('import_unit',*good,cluster(name='Unused Cluster',alias='unused')))
    def test_examples_and_scoped_views(self):
        action=yaml.safe_load((ROOT/'examples/unit-rack-registry.yaml').read_text());self.ops.execute('import',**action['data'])
        view=component_view(self.ops.store.read(),self.ops.schemas,'rack_bottom_1',lambda _:False);self.assertEqual(len(view['units']),4)
        self.assertNotIn('components',view);self.assertEqual(view['rack']['rack_size'],6)
        self.op('import_unit',*yaml.safe_load((ROOT/'examples/portable-unit.yaml').read_text()))


class ArtworkTests(unittest.TestCase):
    def test_ear_and_post_alignment(self):
        for side,cx,origin in [('left',70,12),('right',26,0)]:
            post=ET.parse(next((ROOT/'media').rglob(f'rack-post-{side}-1u.svg'))).getroot()
            centers=[(float(x.get('x'))+18,float(x.get('y'))+18) for x in post.iter(NS+'rect') if 'var(--rack-hole-color' in x.get('fill','')]
            self.assertEqual(centers,[(cx,24),(cx,84),(cx,144)])
            for shape in ('1u-2hole','1u-3hole','2u-4hole','3u-6hole','4u-8hole'):
                ear=ET.parse(next((ROOT/'media').rglob(f'rack-ear-{side}-{shape}.svg'))).getroot();self.assertEqual(int(ear.get('width')),84);self.assertEqual(int(ear.get('height')),168*int(shape[0]))
                holes=[(float(c.get('cx'))+origin,float(c.get('cy'))) for c in ear.iter(NS+'circle') if 'var(--rack-hole-color' in c.get('fill','')]
                self.assertEqual(len(holes),int(shape.split('-')[1].replace('hole','')))
                self.assertTrue(all(x==cx and y%168 in (24,84,144) for x,y in holes))
    def test_vent_tiles_are_periodic_in_both_directions(self):
        for variant,radius,dy,rows in [('normal',3.5,12,14),('small',3,14,12)]:
            root=ET.parse(next((ROOT/'media').rglob(f'vented-panel-tile-{variant}-1u.svg'))).getroot();self.assertEqual((root.get('width'),root.get('height')),('96','168'))
            holes={(float(c.get('cx')),float(c.get('cy')),float(c.get('r'))) for c in root.iter(NS+'circle')}
            expected={(float(x),dy*(i+.5),radius) for i in range(rows) for x in (range(6,96,12) if i%2==0 else range(0,97,12))}
            self.assertEqual(holes,expected)
            # Last row is opposite phase from first and the seam has identical center spacing.
            self.assertEqual(168-max(y for x,y,r in holes)+min(y for x,y,r in holes),dy)
            self.assertEqual(rows%2,0)
