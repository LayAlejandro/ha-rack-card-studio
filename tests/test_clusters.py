"""Cluster schema and transactional data ownership tests."""
import sys, tempfile, unittest, yaml
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'custom_components'))
from rackcardstudio.registry.storage import RegistryStore
from rackcardstudio.registry.operations import RegistryOperations
from rackcardstudio.registry.validation import ValidationError
from rackcardstudio.registry.cluster_rules import numbers

def cluster(name,kind='swi',**kw):
    return {'category':'clusters','type':kind,'record':{'cluster_name':name,**kw}}

def port(name,kind='rj45',alias=None):
    return {'category':'ethernet_ports','type':kind,'record':{'port_name':name},**({'alias':alias} if alias else {})}

class ClusterTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'registry.json';self.ops=RegistryOperations(RegistryStore(self.path));self.n=0
    def runop(self,op,*items):
        self.n+=1;return self.ops.execute(op,request_id=f'test-{self.n}',items=list(items))
    def get(self,id):return self.ops.query(identifier=id)['components']['clusters'][0]
    def update(self,id,record,**kw):return self.runop('update',{'id':id,'record':record,**kw})
    def test_defaults_generic(self):
        self.runop('create',cluster('Left RJ45 cluster',rows=2,columns=6));c=self.get('cid_swi_1')
        self.assertEqual(len(c['ports']),12);self.assertEqual(set(p['port_id'] for p in c['ports'].values()),{'epc_rj45_0'});self.assertIsNone(c['parent_unit_id']);self.assertEqual(numbers(c)['R02C01'],2)
    def test_cross_cluster_feature(self):
        p=port('Reusable physical port',alias='port');a=cluster('First physical cluster',ports={'R01C01':{'port_id':'@port'}});b=cluster('Second physical cluster',ports={'R01C01':{'port_id':'@port'}})
        self.runop('import',a,p,b)
        self.assertEqual(self.get('cid_swi_1')['ports']['R01C01']['port_id'],self.get('cid_swi_2')['ports']['R01C01']['port_id'])
        with self.assertRaises(ValidationError):self.update('cid_swi_1',{'columns':2,'ports':{'R01C01':{'port_id':'epc_rj45_1'},'R01C02':{'port_id':'epc_rj45_1'}}})
    def test_resize_removes_data(self):
        self.runop('create',cluster('Passive example','pp',rows=2,columns=6,ports={'R02C06':{'description':'Delete this','information':'No retention','outline':'#ABCDEF'},'R01C01':{'description':'Retained'}}))
        before=self.path.read_bytes()
        with self.assertRaises(ValidationError):self.update('cid_pp_1',{'columns':5})
        self.assertEqual(self.path.read_bytes(),before)
        self.update('cid_pp_1',{'columns':5},confirm_destructive=True)
        self.assertNotIn('R02C06',self.get('cid_pp_1')['ports']);self.assertEqual(self.get('cid_pp_1')['ports']['R01C01']['description'],'Retained')
        self.update('cid_pp_1',{'columns':6});self.assertEqual(self.get('cid_pp_1')['ports']['R02C06']['information'],'')
    def test_type_change_clears_incompatible_fields(self):
        self.runop('create',port('Active physical port'),cluster('Active cluster',ports={'R01C01':{'port_id':'epc_rj45_1','description':'Retained description'}}))
        with self.assertRaises(ValidationError):self.update('cid_swi_1',{},type='pp')
        result=self.update('cid_swi_1',{},type='pp',confirm_destructive=True)
        self.assertEqual(result['results'][0]['id'],'cid_pp_1');c=self.get('cid_pp_1');self.assertNotIn('port_id',c['ports']['R01C01']);self.assertEqual(c['ports']['R01C01']['description'],'Retained description')
        self.update('cid_pp_1',{'ports':{'R01C01':{'outline':'#ff0000','information':'Delete on active conversion'}}})
        self.update('cid_pp_1',{'port_type':'sfp'},type='swi',confirm_destructive=True);p=self.get('cid_swi_1')['ports']['R01C01'];self.assertEqual(p['port_id'],'epc_sfp_0');self.assertNotIn('outline',p);self.assertNotIn('information',p)
    def test_switch_medium_change(self):
        self.runop('create',port('Configured RJ45'),cluster('Active cluster',ports={'R01C01':{'port_id':'epc_rj45_1','description':'Label'}}))
        with self.assertRaises(ValidationError):self.update('cid_swi_1',{'port_type':'sfp'})
        self.update('cid_swi_1',{'port_type':'sfp'},confirm_destructive=True);p=self.get('cid_swi_1')['ports']['R01C01'];self.assertEqual(p,{'port_id':'epc_sfp_0','description':'Label'})
    def test_stagger_and_empty_delete(self):
        self.runop('create',cluster('Staggered panel','pp',rows=2,columns=4,ports={'R01C02':{'description':'Delete this'}}),cluster('Console sample','con',rows=2,columns=2,ports={'R02C02':{'information':'Delete this','connector':'usb-c'}}))
        with self.assertRaises(ValidationError):self.update('cid_pp_1',{'staggering':'staggered_use'})
        self.update('cid_pp_1',{'staggering':'staggered_use'},confirm_destructive=True);self.assertNotIn('R01C02',self.get('cid_pp_1')['ports'])
        with self.assertRaises(ValidationError):self.update('cid_con_2',{'empty_positions':['R02C02']})
        self.update('cid_con_2',{'empty_positions':['R02C02']},confirm_destructive=True);self.assertNotIn('R02C02',self.get('cid_con_2')['ports'])
        self.update('cid_con_2',{'empty_positions':[]});self.assertEqual(self.get('cid_con_2')['ports']['R02C02']['information'],'')
    def test_limits_and_invalid_data(self):
        cases=[('swi',{'port_type':'sfp','columns':9}),('swi',{'columns':17}),('pp',{'columns':33}),('con',{'columns':3}),('con',{'staggering':'staggered_use'}),('swi',{'rows':2,'step':2}),('pp',{'port_type':'sfp'}),('pp',{'ports':{'R01C01':{'port_id':'epc_rj45_0'}}}),('swi',{'ports':{'R01C01':{'port_id':'epc_sfp_0'}}}),('swi',{'ports':{'R02C01':{}}}),('swi',{'ports':{'R01C01':{'port_id':'epc_rj45_99'}}}),('con',{'empty_positions':['R01C01']}),('swi',{'start_port':999,'columns':2}),('pp',{'ports':{'R01C01':{'information':'  leading'}}}),('swi',{'top_row_order':['description','graphic','number']})]
        for kind,kw in cases:
            with self.subTest(kind=kind,kw=kw),self.assertRaises(ValidationError):self.runop('create',cluster('Invalid example',kind,**kw))
        self.assertEqual(self.ops.query(category='clusters')['components']['clusters'],[])
    def test_patch_panel_24_columns(self):
        self.runop('create',cluster('Maximum patch panel','pp',rows=2,columns=24))
        self.assertEqual(len(self.get('cid_pp_1')['ports']),48)
        for columns in (25,32):
            with self.assertRaises(ValidationError):
                self.update('cid_pp_1',{'columns':columns})
    def test_update_preserves_compatible_port_alternates(self):
        alt='alternate_state_demo_mode_alert_outline'
        bg='alternate_state_demo_mode_alert_bg'
        self.runop('create',cluster('Passive cluster','pp',columns=2,ports={'R01C01':{alt:'#FF0000',bg:'#123456'},'R01C02':{alt:'#ABCDEF'}}))
        self.update('cid_pp_1',{'cluster_name':'Renamed cluster'})
        self.assertEqual(self.get('cid_pp_1')['ports']['R01C01'][alt],'#FF0000')
        self.update('cid_pp_1',{'columns':3})
        self.assertEqual(self.get('cid_pp_1')['ports']['R01C02'][alt],'#ABCDEF')
        self.update('cid_pp_1',{'columns':1},confirm_destructive=True)
        self.assertEqual(self.get('cid_pp_1')['ports']['R01C01'][bg],'#123456')
        self.assertNotIn('R01C02',self.get('cid_pp_1')['ports'])
        self.update('cid_pp_1',{},type='con',confirm_destructive=True)
        self.assertEqual(self.get('cid_con_1')['ports']['R01C01'][alt],'#FF0000')
        self.update('cid_con_1',{},type='swi',confirm_destructive=True)
        self.assertNotIn(alt,self.get('cid_swi_1')['ports']['R01C01'])
        self.assertNotIn(bg,self.get('cid_swi_1')['ports']['R01C01'])
    def test_explicit_ports_mapping_replaces_alternates(self):
        alt='alternate_state_demo_mode_alert_outline'
        self.runop('create',cluster('Passive cluster','pp',ports={'R01C01':{alt:'#FF0000'}}))
        self.update('cid_pp_1',{'ports':{'R01C01':{'outline':'#123456'}}})
        self.assertNotIn(alt,self.get('cid_pp_1')['ports']['R01C01'])
    def test_hidden_values_and_line_breaks(self):
        self.runop('create',cluster('Hidden settings','pp',show_border=False,border_color='#aabbcc',border_width=2,padding_inside=1,show_description=False,ports={'R01C01':{'description':'One\r\nTwo','information':'# & <test>'}}))
        c=self.get('cid_pp_1');self.assertEqual(c['border_color'],'#AABBCC');self.assertEqual(c['ports']['R01C01']['description'],'One\nTwo');self.assertEqual(c['ports']['R01C01']['information'],'# & <test>')
        self.update('cid_pp_1',{'show_border':True,'show_description':True});self.assertEqual(self.get('cid_pp_1')['border_width'],2)
    def test_dimensional_budget(self):
        self.runop('create',cluster('Dimensional test',rows=2,columns=8,show_port_numbers=True,show_description=True,horizontal_padding_between_ports=4))
        c=self.get('cid_swi_1');self.assertEqual(sum(c[k] for k in ('border_width','padding_inside','padding_outside')),5)
        for change in ({'padding_inside':3},{'padding_outside':0},{'border_width':3},{'border_radius':5},{'horizontal_padding_between_ports':5},{'description_max_length':8}):
            with self.subTest(change=change),self.assertRaises(ValidationError):self.update('cid_swi_1',change)
        self.update('cid_swi_1',{'show_border':False,'border_width':2,'padding_inside':1})
        c=self.get('cid_swi_1');self.assertEqual(sum(c[k] for k in ('border_width','padding_inside','padding_outside')),5)
        self.update('cid_swi_1',{'show_border':True});self.assertEqual(self.get('cid_swi_1')['border_width'],2)
    def test_referenced_port_delete_and_retype_rejected(self):
        self.runop('create',port('Referenced port'),cluster('Assigned cluster',ports={'R01C01':{'port_id':'epc_rj45_1'}}));before=self.path.read_bytes()
        with self.assertRaises(ValidationError):self.runop('delete',{'id':'epc_rj45_1'})
        with self.assertRaises(ValidationError):self.runop('update',{'id':'epc_rj45_1','type':'sfp','record':{}})
        self.assertEqual(self.path.read_bytes(),before)
    def test_replace_requires_confirmation(self):
        self.runop('create',cluster('Replace example',rows=2,columns=3));item={'id':'cid_swi_1','record':{'cluster_name':'Replace example'}}
        with self.assertRaises(ValidationError):self.runop('replace',item)
        self.runop('replace',{**item,'confirm_destructive':True});self.assertEqual(len(self.get('cid_swi_1')['ports']),1)
    def test_examples(self):
        action=yaml.safe_load((ROOT/'examples/cluster-registry.yaml').read_text());result=self.ops.execute('import',request_id=action['data']['request_id'],items=action['data']['items']);self.assertEqual(len(result['results']),4)
        self.assertEqual([len(self.get(x['id'])['ports']) for x in result['results']],[16,6,10,2]);self.assertEqual(numbers(self.get('cid_swi_2'))['R01C06'],11)
    def test_scoped_dashboard_view_and_permissions(self):
        from rackcardstudio.registry.views import component_view
        self.runop('create',{'category':'ethernet_ports','type':'rj45','record':{'port_name':'Protected example','entities':{'status':'sensor.allowed','speed':'sensor.denied:reading'},'zone_overrides':{'jack-bg':{'color_entity':'sensor.denied','color':'#123456'}},'pill_labels':{'top':{'entity':'sensor.denied','text':'A'}},'fault_rules':[{'entity':'sensor.denied','values':['bad']}] }},port('Unassigned port'),cluster('Visible cluster',ports={'R01C01':{'port_id':'epc_rj45_1'}}))
        state=self.ops.store.read();view=component_view(state,self.ops.schemas,'cid_swi_1',lambda entity:entity=='sensor.allowed')
        self.assertEqual(len(view['definitions']),1);record=view['definitions'][0]
        self.assertEqual(record['entities'],{'status':'sensor.allowed'});self.assertNotIn('color_entity',record['zone_overrides']['jack-bg']);self.assertEqual(record['pill_labels']['top'],{'text':'A'});self.assertEqual(record['fault_rules'],[])
        self.assertIn('speed',state['components']['ethernet_ports']['epc_rj45_1']['entities'])
        with self.assertRaises(ValidationError):component_view(state,self.ops.schemas,'epc_rj45_1',lambda _:True)
