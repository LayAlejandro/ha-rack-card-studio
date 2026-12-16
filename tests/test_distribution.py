"""Distribution and lifecycle contract tests; HA interfaces are mocked here."""
import asyncio
import json
from pathlib import Path
import re
import sys
import types
import unittest
from unittest.mock import patch
from custom_components.rackcardstudio.frontend_resources import (
    FRONTEND, LOADER_URL, release_version, resource_url, owned_resource,
    ensure_resource, remove_resource, register_static,
)

ROOT = Path(__file__).resolve().parents[1]

class Resources:
    def __init__(self):
        self.loaded = False
        self.items = []
        self.initial = [{'id':'other', 'url':'/local/unrelated.js', 'type':'module'},
                        {'id':'old','url':'/rackcardstudio/0.8.0/rackcardstudio.js','type':'module'},
                        {'id':'duplicate','url':LOADER_URL,'type':'module'}]
        self.loads = 0
    async def async_load(self):
        self.loads += 1
        self.items = list(self.initial)
        self.loaded = True
    def async_items(self):
        assert self.loaded
        return self.items[:]
    async def async_create_item(self, data):
        assert self.loaded
        self.items.append({'id':'new', 'url':data['url'], 'type':data['res_type']})
        return self.items[-1]
    async def async_update_item(self, item_id, data):
        item = next(i for i in self.items if i['id']==item_id)
        item.update(url=data['url'],type=data['res_type'])
        return item
    async def async_delete_item(self,item_id):
        self.items[:] = [i for i in self.items if i['id'] != item_id]

class Distribution(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.collection=Resources()
        self.data=types.SimpleNamespace(resource_mode='storage',resources=self.collection)
        self.hass=types.SimpleNamespace(data={'lovelace':self.data})
        self.modules={'homeassistant.components.lovelace':types.SimpleNamespace(LOVELACE_DATA='lovelace',MODE_STORAGE='storage')}
    async def test_upgrade_duplicate_removal_and_unrelated_resource(self):
        with patch.dict(sys.modules,self.modules):
            await ensure_resource(self.hass, '0.9.0')
            await ensure_resource(self.hass, '0.9.0')
            self.assertEqual(self.collection.loads,1)
            self.assertEqual(self.collection.items,[{'id':'other','url':'/local/unrelated.js','type':'module'},{'id':'old','url':resource_url('0.9.0'),'type':'module'}])
            await ensure_resource(self.hass,'0.9.1')
            self.assertEqual(self.collection.items[1]['url'],resource_url('0.9.1'))
            await remove_resource(self.hass)
            self.assertEqual(self.collection.items,[{'id':'other','url':'/local/unrelated.js','type':'module'}])
    async def test_first_install(self):
        self.collection.initial=self.collection.initial[:1]
        with patch.dict(sys.modules,self.modules):
            await ensure_resource(self.hass,'0.9.0')
            self.assertEqual(self.collection.items[-1],{'id':'new','url':resource_url('0.9.0'),'type':'module'})
    async def test_yaml_mode_never_changes_resources(self):
        self.data.resource_mode='yaml'
        with patch.dict(sys.modules,self.modules):
            await ensure_resource(self.hass,'0.9.0')
            await remove_resource(self.hass)
            self.assertFalse(self.collection.loaded)
    async def test_static_paths_only_shipped_files(self):
        calls=[]
        async def register(paths): calls.extend(paths)
        self.hass.http=types.SimpleNamespace(async_register_static_paths=register)
        with patch.dict(sys.modules,{'homeassistant.components.http':types.SimpleNamespace(StaticPathConfig=lambda *a:a)}):
            await register_static(self.hass,'0.9.0')
        self.assertEqual(len(calls),4)
        for url, path, cache in calls:
            self.assertTrue(Path(path).resolve().is_relative_to(FRONTEND.resolve()))
            self.assertFalse(cache)
            self.assertTrue(Path(path).exists())
    def test_resource_ownership_exact(self):
        for url in [LOADER_URL,resource_url('0.9.0'),resource_url('0.9.1'), '/rackcardstudio/0.9.1/rackcardstudio.js']:self.assertTrue(owned_resource(url))
        for url in ['/local/ethernet-port.js','https://example.com/rackcardstudio/loader.js','/rackcardstudio/other.js',None]:self.assertFalse(owned_resource(url))
    def test_manifest_and_entrypoint(self):
        version=release_version(); self.assertRegex(version,r'^\d+\.\d+\.\d+$')
        self.assertEqual(resource_url(version),f'/rackcardstudio/{version}/rackcardstudio.js?v={version}')
        self.assertIn(resource_url(version),(FRONTEND/'loader.js').read_text())
        self.assertIn("import './rackcardstudio-rack.js'",(FRONTEND/'rackcardstudio.js').read_text())
        manifest=json.loads((FRONTEND.parent/'manifest.json').read_text())
        self.assertTrue(manifest['config_flow'] and manifest['single_config_entry'])
        self.assertEqual(manifest['iot_class'],'calculated')
        self.assertEqual(json.loads((ROOT/'hacs.json').read_text())['homeassistant'],'2026.12.0')
        self.assertFalse((ROOT/'www').exists())
        for path in FRONTEND.glob('*.js'):
            if path.name != 'loader.js':
                self.assertNotRegex(path.read_text(),r'\.js\?v=\d')
            for dep in re.findall(r'(?:from\s+|import\s+)[\"\']\./([^\"\']+\.js)[\"\']',path.read_text()):
                self.assertTrue((FRONTEND/dep).is_file(),dep)
    def test_native_canonical_names(self):
        for tag in ['es-MX','es-ES','pt-BR','zh-Hans','es-419']:
            self.assertTrue((FRONTEND.parent/'translations'/f'{tag}.json').exists())
    async def test_config_flow_confirmation(self):
        """Exercise the native-flow contract without requiring a Core installation."""
        import importlib
        from unittest.mock import Mock
        class Flow:
            def __init_subclass__(cls, domain=None, **kwargs):
                super().__init_subclass__(**kwargs)
                cls.domain=domain
            def async_show_form(self, **kwargs): return {'type':'form',**kwargs}
            def async_create_entry(self, **kwargs): return {'type':'create_entry',**kwargs}
            def async_abort(self, **kwargs): return {'type':'abort',**kwargs}
        for catalog in (FRONTEND.parent/'translations').glob('*.json'):
            config=json.loads(catalog.read_text())['config']
            for text in (config['step']['user']['description'], config['abort']['already_configured'], config['create_entry']['default']):
                self.assertTrue(text.strip(),catalog.name)
        mock=types.SimpleNamespace(config_entries=types.SimpleNamespace(ConfigFlow=Flow))
        name='custom_components.rackcardstudio.config_flow'
        with patch.dict(sys.modules,{'homeassistant':mock}):
            module=importlib.import_module(name)
            try:
                flow=module.RackCardStudioConfigFlow()
                entries=Mock(); entries.async_entries.return_value=[]
                flow.hass=types.SimpleNamespace(config_entries=entries)
                self.assertEqual(flow.domain,'rackcardstudio')
                self.assertEqual(await flow.async_step_user(),{'type':'form','step_id':'user'})
                self.assertEqual(await flow.async_step_user({}),{'type':'create_entry','title':'RackCardStudio','data':{},'description':'default'})
                entries.async_entries.assert_called_with('rackcardstudio')
                entries.async_update_entry.assert_not_called()
                entry=object(); result={'result':entry}
                self.assertIs(await flow.async_on_create_entry(result),result)
                entries.async_update_entry.assert_called_once_with(entry,pref_disable_polling=True)
                entries.async_entries.return_value=[entry]
                for data in (None,{}):
                    self.assertEqual(await flow.async_step_user(data),{'type':'abort','reason':'already_configured'})
                entries.async_update_entry.assert_called_once()
            finally:
                sys.modules.pop(name,None)

    def test_branding_png_sizes_and_license(self):
        import struct
        brand=FRONTEND.parent/'brand'
        for prefix in ('','dark_'):
            for filename,size in [('icon.png',(256,256)),('icon@2x.png',(512,512)),('logo.png',(1024,256)),('logo@2x.png',(2048,512))]:
                data=(brand/(prefix+filename)).read_bytes()
                self.assertEqual(data[:8],b'\x89PNG\r\n\x1a\n')
                self.assertEqual(struct.unpack('>II',data[16:24]),size)
                self.assertIn(data[25],(4,6)) # PNG color type includes alpha
        self.assertEqual((FRONTEND/'GRAPHICS-LICENSE.md').read_bytes(),(ROOT/'media/LICENSE.md').read_bytes())
        self.assertEqual((FRONTEND.parent/'LICENSE').read_bytes(),(ROOT/'LICENSE').read_bytes())
