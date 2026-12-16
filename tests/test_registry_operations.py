"""Stage 2 tests use private illustrative schemas, never production port schemas."""
import asyncio
import concurrent.futures
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.schemas import ComponentSchemas
from custom_components.rackcardstudio.registry.storage import RegistryStore, StorageError
from custom_components.rackcardstudio.registry.validation import ValidationError, load_common_schema
from custom_components.rackcardstudio.registry.yaml_input import load_items

S = load_common_schema()

def fixture_schemas():
    port = {'properties': {'port_name': {'format':'name'}, 'port_type':{'enum':['rj45','sfp']},
                            'note':{'format':'description','default':''}, 'enabled':{'type':'boolean','default':True}},
            'required':['port_name','port_type']}
    cluster = {'properties': {'cluster_name':{'format':'name'}, 'ports':{'type':'array','items':{'type':'string'},'default':[]},
                             'note':{'format':'description','default':''}},'required':['cluster_name'],
               'references':[{'path':['ports','*'],'category':'ethernet_ports','types':['rj45','sfp'], 'allow_generic':True,'unique':True}]}
    return {'ethernet_ports':{'types':{'rj45':deepcopy(port),'sfp':deepcopy(port)}},
            'clusters':{'types':{'swi':deepcopy(cluster)}}}

def port(name, kind='rj45', alias=None, **fields):
    return {'category':'ethernet_ports','type':kind,'record':{'port_name':name,**fields},**({'alias':alias} if alias else {})}

def cluster(name, ports, **fields):
    return {'category':'clusters','type':'swi','record':{'cluster_name':name,'ports':ports,**fields}}

class Operations(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/'registry.json'
        self.store=RegistryStore(self.path)
        self.schemas=ComponentSchemas(S, fixture_schemas())
        self.ops=RegistryOperations(self.store,self.schemas)
    def apply(self, operation, key, *items, **kwargs):
        return self.ops.execute(operation,request_id=key,items=list(items),**kwargs)
    def create(self):
        return self.apply('create','first',port('First port'))
    def test_create_generic_and_query(self):
        self.assertEqual(self.ops.query(category='ethernet_ports',type_code='rj45')['components']['ethernet_ports'][0]['port_id'],'epc_rj45_0')
        result=self.create(); self.assertEqual(result['results'],[{'id':'epc_rj45_1'}]); self.assertEqual(result['revision'],1)
        result=self.ops.query(category='ethernet_ports',type_code='rj45',include_generic=False)
        self.assertEqual(result['components']['ethernet_ports'][0]['enabled'],True)
        self.assertEqual(self.ops.query(category='ethernet_ports',type_code='sfp',include_generic=False)['components']['ethernet_ports'],[])
        result['components']['ethernet_ports'][0]['port_name']='Mutated copy'
        self.assertEqual(self.ops.query(identifier='epc_rj45_1')['components']['ethernet_ports'][0]['port_name'],'First port')
    def test_retry_persists_after_restart(self):
        original=self.create()
        reopened=RegistryOperations(RegistryStore(self.path),self.schemas)
        result=reopened.execute('create',request_id='first',items=[port('First port')])
        self.assertTrue(result['replayed']); self.assertEqual(result['results'],original['results']); self.assertEqual(self.store.read()['revision'],1)
        with self.assertRaises(ValidationError): reopened.execute('create',request_id='first',items=[port('Different port')])
        with self.assertRaises(ValidationError): self.apply('create','second',port('FIRST PORT'))
    def test_atomic_batch_and_aliases(self):
        result=self.apply('import','batch',cluster('Example group',['@first','epc_rj45_0','epc_rj45_0']),port('First port',alias='first'))
        self.assertEqual(result['results'],[{'id':'cid_swi_1'},{'id':'epc_rj45_1','alias':'first'}]); self.assertEqual(result['revision'],1)
        rec=self.ops.query(identifier='cid_swi_1')['components']['clusters'][0]
        self.assertEqual(rec['ports'],['epc_rj45_1','epc_rj45_0','epc_rj45_0'])
    def test_rollback_duplicate_and_invalid(self):
        self.create(); before=self.path.read_bytes()
        for items in ([port('Another port'),port('FIRST PORT')], [port('Another port'),cluster('Example group',['epc_rj45_999'])], [cluster('Example group',['epc_rj45_1','epc_rj45_1'])], [port('Another port',enabled='true')], [port('Generic SFP')], [port('Another port',port_id='epc_rj45_9')]):
            with self.subTest(items=items), self.assertRaises(ValidationError): self.apply('import','failed',*items)
            self.assertEqual(self.path.read_bytes(),before)
        self.assertEqual(self.apply('create','second',port('Another port'))['results'][0]['id'],'epc_rj45_2')
    def test_update_replace(self):
        self.apply('create','create',port('First port',note='Existing note',enabled=False))
        self.apply('update','update',{'id':'epc_rj45_1','record':{'port_name':'Renamed port'}})
        self.assertEqual(self.ops.query(identifier='epc_rj45_1')['components']['ethernet_ports'][0]['note'],'Existing note')
        self.apply('replace','replace',{'id':'epc_rj45_1','record':{'port_name':'Renamed port'}})
        record=self.ops.query(identifier='epc_rj45_1')['components']['ethernet_ports'][0]
        self.assertEqual(record['note'],''); self.assertTrue(record['enabled'])
    def test_retype_references_and_plain_text(self):
        self.apply('import','batch',port('First port',alias='first'),cluster('Example group',['@first'],note='epc_rj45_1'))
        result=self.apply('update','retype',{'id':'epc_rj45_1','type':'sfp','record':{}})
        self.assertEqual(result['results'],[{'id':'epc_sfp_1','previous_id':'epc_rj45_1'}])
        rec=self.ops.query(identifier='cid_swi_1')['components']['clusters'][0]
        self.assertEqual(rec['ports'],['epc_sfp_1']); self.assertEqual(rec['note'],'epc_rj45_1')
        self.assertEqual(self.store.read()['counters']['ethernet_ports'],1)
    def test_incompatible_retype(self):
        defs=fixture_schemas(); defs['clusters']['types']['swi']['references'][0]['types']=['rj45']
        self.ops=RegistryOperations(self.store,ComponentSchemas(S,defs))
        self.apply('import','batch',port('First port',alias='first'),cluster('Example group',['@first']))
        before=self.path.read_bytes()
        with self.assertRaises(ValidationError): self.apply('update','bad',{'id':'epc_rj45_1','type':'sfp','record':{}})
        self.assertEqual(self.path.read_bytes(),before)
    def test_delete_and_no_reuse(self):
        self.apply('import','batch',port('First port',alias='first'),cluster('Example group',['@first']))
        with self.assertRaises(ValidationError): self.apply('delete','blocked',{'id':'epc_rj45_1'})
        self.apply('delete','both',{'id':'epc_rj45_1'},{'id':'cid_swi_1'})
        self.assertEqual(self.apply('create','new',port('Second port'))['results'][0]['id'],'epc_rj45_2')
        with self.assertRaises(ValidationError): self.apply('delete','generic',{'id':'epc_rj45_0'})
    def test_revision_and_replay(self):
        self.apply('create','first',port('First port'),expected_revision=0)
        with self.assertRaises(ValidationError): self.apply('create','second',port('Second port'),expected_revision=0)
        self.assertTrue(self.apply('create','first',port('First port'),expected_revision=0)['replayed'])
    def test_concurrent_duplicate_request(self):
        def submit(_): return RegistryOperations(RegistryStore(self.path),self.schemas).execute('create',request_id='same',items=[port('Same port')])
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool: results=list(pool.map(submit,range(32)))
        self.assertEqual(sum(not r['replayed'] for r in results),1); self.assertEqual(self.store.read()['counters']['ethernet_ports'],1)
    def test_export_and_filters(self):
        import yaml
        self.create(); data=yaml.safe_load(self.ops.export(category='ethernet_ports')['yaml'])
        self.assertEqual(len(data['components']['ethernet_ports']),1); self.assertEqual(data['components']['ethernet_ports'][0]['port_id'],'epc_rj45_1')
        for args in ({'type_code':'rj45'},{'category':'bogus'},{'category':'ethernet_ports','type_code':'sfp','identifier':'epc_rj45_1'},{'identifier':'epc_rj45_0','include_generic':False}):
            with self.assertRaises(ValidationError): self.ops.query(**args)
    def test_missing_schema_rejects_creation(self):
        ops=RegistryOperations(self.store,ComponentSchemas(S,{}))
        with self.assertRaises(ValidationError): ops.execute('create',request_id='no_schema',items=[port('First port')])
        self.assertFalse(self.path.exists())
    def test_raw_yaml(self):
        self.assertEqual(load_items('- id: epc_rj45_1\n'),[{'id':'epc_rj45_1'}])
        for value in ('- id: a\n  id: b','- &a [*a]','- !!python/object:os.system {}','- {1: a}','- {x: .nan}','- {x: 2026-12-07}','{}'):
            with self.subTest(value=value),self.assertRaises(ValidationError): load_items(value)
    def test_bad_alias(self):
        for items in ([port('First port',alias='p'),port('Second port',alias='p')],[cluster('Example group',['@missing'])]):
            with self.assertRaises(ValidationError): self.apply('create','alias',*items)
        self.assertFalse(self.path.exists())

class Adapter(unittest.IsolatedAsyncioTestCase):
    async def test_registration_and_query_dispatch(self):
        # Test the adapter contract with mock HA interfaces. No live HA runtime.
        from custom_components.rackcardstudio import async_setup, async_setup_entry, async_unload_entry
        registrations={}; events=[]; websocket_commands=[]
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        async def executor(fn): return fn()
        def register(hass,domain,name,handler,**kw): registrations[name]=(handler,kw)
        class Error(Exception):
            def __init__(self,*args,**kwargs):
                super().__init__(*args); self.translation=kwargs
        modules={
            'probatio':types.SimpleNamespace(Schema=lambda *a,**k:object(),ALLOW_EXTRA=object(),Required=lambda x:x),
            'homeassistant.components':types.SimpleNamespace(websocket_api=types.SimpleNamespace(websocket_command=lambda schema:lambda f:f,async_response=lambda f:f,async_register_command=lambda hass,fn:websocket_commands.append(fn))),
            'homeassistant.auth.permissions.const':types.SimpleNamespace(POLICY_READ='read'),
            'homeassistant.core':types.SimpleNamespace(SupportsResponse=types.SimpleNamespace(ONLY='only',OPTIONAL='optional'),callback=lambda f:f),
            'homeassistant.exceptions':types.SimpleNamespace(HomeAssistantError=Error,ServiceValidationError=Error,ConfigEntryNotReady=Error),
            'homeassistant.components.http':types.SimpleNamespace(StaticPathConfig=lambda *args: args),
            'homeassistant.components.lovelace':types.SimpleNamespace(LOVELACE_DATA='lovelace',MODE_STORAGE='storage'),
            'homeassistant.helpers.service':types.SimpleNamespace(async_register_admin_service=register),
        }
        hass=types.SimpleNamespace(config=types.SimpleNamespace(path=lambda filename: str(Path(tmp.name)/filename)),data={},async_add_executor_job=executor,bus=types.SimpleNamespace(async_fire=lambda *a,**kw:events.append(a)))
        async def static(paths): self.assertEqual(len(paths),4)
        hass.http=types.SimpleNamespace(async_register_static_paths=static)
        hass.services=types.SimpleNamespace(async_remove=lambda domain,name: registrations.pop(name,None))
        entry=types.SimpleNamespace()
        with patch.dict(sys.modules,modules):
            self.assertTrue(await async_setup(hass,{}))
            self.assertEqual(registrations,{})
            self.assertTrue(await async_setup_entry(hass,entry))
        self.assertEqual(set(registrations),{'create','import','update','replace','delete','query','export','export_unit','import_unit','backup','restore_backup','export_component','import_component'})
        handler,kw=registrations['query']; self.assertEqual(kw['supports_response'],'only')
        result=await handler(types.SimpleNamespace(data={'category':'ethernet_ports','type':'sfp'},return_response=True,context=None))
        self.assertEqual(result['components']['ethernet_ports'][0]['port_id'],'epc_sfp_0')
        with self.assertRaises(Error): await handler(types.SimpleNamespace(data={'unknown':1},return_response=True,context=None))
        self.assertEqual(events,[])
        create, _ = registrations['create']
        await create(types.SimpleNamespace(data={'request_id':'lifecycle-test','items':[port('Lifecycle example')]},return_response=True,context=None))
        before = (Path(tmp.name)/'rackcardstudio_registry.json').read_bytes()
        self.assertEqual([f.__name__ for f in websocket_commands],['ws_view','ws_subscribe'])
        self.assertTrue(await async_unload_entry(hass,entry)); self.assertEqual(registrations,{})
        self.assertIsNone(hass.data['rackcardstudio']['registry'])
        with patch.dict(sys.modules,modules): self.assertTrue(await async_setup_entry(hass,entry))
        self.assertEqual(len(registrations),13)
        self.assertEqual(len(websocket_commands),2)
        self.assertEqual((Path(tmp.name)/'rackcardstudio_registry.json').read_bytes(),before)
