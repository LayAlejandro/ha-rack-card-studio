"""Exercise the integration adapter with mocked Home Assistant boundaries."""
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace as NS
import unittest
from unittest.mock import AsyncMock, Mock, patch

from custom_components import rackcardstudio as rcs


class ValidationFailure(Exception):
    def __init__(self, *args, **kwargs):
        super().__init__(*args)
        self.details = kwargs


class LifecycleTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.actions = {}
        self.commands = {}
        self.listeners = []
        self.events = []
        self.static = AsyncMock()
        self.ensure = AsyncMock()
        self.remove = AsyncMock()
        self.entry = NS(pref_disable_polling=False)

        def register_admin(hass, domain, name, handler, **kwargs):
            self.actions[name] = (handler, kwargs)
        def command(schema):
            def decorate(handler):
                handler.command = next(value for value in schema.values() if isinstance(value, str))
                return handler
            return decorate
        def fire(name, data, **kwargs):
            self.events.append((name, data))
            for event_name, listener in self.listeners[:]:
                if event_name == name: listener(NS(data=data))
        def listen(name, listener):
            pair = (name, listener)
            self.listeners.append(pair)
            return lambda: self.listeners.remove(pair)
        async def executor(fn, *args):
            return fn(*args)

        ws = NS(websocket_command=command, async_response=lambda fn: fn,
                async_register_command=lambda hass, fn: self.commands.update({fn.command: fn}))
        modules = {
            'probatio': NS(Schema=lambda *a, **kw: (a,kw), ALLOW_EXTRA=1, Required=lambda name:name),
            'homeassistant': NS(),
            'homeassistant.core': NS(SupportsResponse=NS(ONLY='only', OPTIONAL='optional'), callback=lambda fn:fn),
            'homeassistant.components': NS(websocket_api=ws),
            'homeassistant.auth.permissions.const': NS(POLICY_READ='read'),
            'homeassistant.exceptions': NS(HomeAssistantError=ValidationFailure, ServiceValidationError=ValidationFailure, ConfigEntryNotReady=ValidationFailure),
            'homeassistant.helpers.service': NS(async_register_admin_service=register_admin),
        }
        self.hass = NS(data={}, config=NS(path=lambda name:str(Path(self.directory.name)/name)),
                       async_add_executor_job=executor,
                       services=NS(async_remove=lambda domain,name:self.actions.pop(name,None)),
                       bus=NS(async_fire=fire, async_listen=listen))
        for patcher in [patch.dict(sys.modules,modules), patch.object(rcs,'register_static',self.static),
                        patch.object(rcs,'ensure_resource',self.ensure), patch.object(rcs,'remove_resource',self.remove)]:
            patcher.start(); self.addCleanup(patcher.stop)
        self.assertTrue(await rcs.async_setup(self.hass, {}))

    async def activate(self):
        self.assertTrue(await rcs.async_setup_entry(self.hass,self.entry))

    async def call(self,name,data, response=True):
        return await self.actions[name][0](NS(data=data,return_response=response,context=None))

    async def test_registration_lifecycle_and_persistence(self):
        self.assertEqual(set(self.commands),{'rackcardstudio/view','rackcardstudio/subscribe'})
        self.assertTrue(await rcs.async_setup(self.hass,{})); self.static.assert_awaited_once()
        await self.activate()
        self.assertEqual(set(self.actions),set(rcs.OPERATIONS))
        for action, (_, meta) in self.actions.items():
            self.assertEqual(meta['supports_response'], 'only' if action in ('query','export','export_unit','export_component','backup') else 'optional')
        result=await self.call('create',{'request_id':'create1','items':[{'category':'clusters','type':'pp','record':{'cluster_name':'Test cluster','rows':1,'columns':2}}]})
        component_id=result['results'][0]['id']
        path=Path(self.hass.config.path('rackcardstudio_registry.json'))
        before=path.read_bytes()
        self.assertTrue(await rcs.async_unload_entry(self.hass,self.entry))
        self.assertFalse(self.actions)
        await self.activate()
        self.assertEqual(path.read_bytes(),before)
        self.assertFalse(self.entry.pref_disable_polling)
        self.assertEqual((await self.call('query',{'id':component_id}))['components']['clusters'][0]['cluster_name'],'Test cluster')
        self.assertTrue(await rcs.async_unload_entry(self.hass,self.entry))
        await rcs.async_remove_entry(self.hass,self.entry)
        self.remove.assert_awaited_once_with(self.hass)
        self.assertEqual(path.read_bytes(),before)

    async def test_invalid_input_and_replay_events(self):
        await self.activate()
        payload={'request_id':'create1','items':[{'category':'clusters','type':'pp','record':{'cluster_name':'Test cluster','rows':1,'columns':2}}]}
        result=await self.call('create',payload)
        self.assertEqual(len(self.events),1)
        replay=await self.call('create',payload)
        self.assertTrue(replay['replayed']); self.assertEqual(len(self.events),1)
        self.assertEqual(replay['revision'],result['revision'])
        for bad in ({'request_id':'bad'}, {'request_id':'bad','items':[],'yaml':'[]'}, {'unknown':1}):
            with self.assertRaises(ValidationFailure): await self.call('create',bad)
        self.assertEqual(len(self.events),1)
        self.assertIsNone(await self.call('query',{},response=False))

    async def test_failed_activation_cleans_up(self):
        self.ensure.side_effect=RuntimeError('resource unavailable')
        with self.assertRaises(ValidationFailure): await self.activate()
        self.assertIsNone(self.hass.data[rcs.DOMAIN]['registry']); self.assertFalse(self.actions)
        self.ensure.side_effect=None
        await self.activate(); self.assertEqual(set(self.actions),set(rcs.OPERATIONS))

    async def test_websocket_subscription_and_unload(self):
        conn=NS(send_result=Mock(),send_error=Mock(),send_event=Mock(),subscriptions={})
        subscribe=self.commands['rackcardstudio/subscribe']
        subscribe(self.hass,conn,{'id':1})
        conn.send_error.assert_called_once(); self.assertFalse(conn.subscriptions)
        await self.activate(); subscribe(self.hass,conn,{'id':2})
        conn.send_result.assert_called_once_with(2)
        self.hass.bus.async_fire('rackcardstudio_registry_changed',{'revision':5})
        conn.send_event.assert_called_once_with(2,{'revision':5})
        await rcs.async_unload_entry(self.hass,self.entry)
        self.hass.bus.async_fire('rackcardstudio_registry_changed',{'revision':6})
        conn.send_event.assert_called_once()
        await self.commands['rackcardstudio/view'](self.hass,conn,{'id':3,'component_id':'cid_pp_1'})
        self.assertEqual(conn.send_error.call_args.args[1],'not_loaded')
        conn.subscriptions[2](); self.assertFalse(self.listeners)
